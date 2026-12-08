"""Integrated Milestone 5 local demo: checkout, replication, election, recovery.

Run with: python replica.py
Then open http://127.0.0.1:8000 in a browser.
This is a single-process teaching/demo implementation, not a networked cluster.
"""
from __future__ import annotations
import json
import threading
import uuid
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from bully_election import BullyElection
from ricart_lock import RicartAgrawalaLock

BASE_DIR = Path(__file__).resolve().parent
UI_DIR = BASE_DIR / "UI"
PORT = 8000

PRODUCTS = {
    "Stickers": {"price": 1.00, "stock": 20},
    "Sticker": {"price": 1.00, "stock": 20},  # accepts the earlier backend name too
    "Hat": {"price": 5.00, "stock": 10},
    "Dining Chairs": {"price": 45.50, "stock": 8},
    "Recliner": {"price": 53.97, "stock": 5},
}

class InventoryNode:
    def __init__(self, node_id, name, inventory, online=True):
        self.node_id = int(node_id)
        self.name = name
        self.inventory = dict(inventory)
        self.online = online

    def synchronize(self, inventory):
        if not self.online:
            raise RuntimeError(f"{self.name} is offline")
        self.inventory = dict(inventory)

class ReplicationManager:
    def __init__(self):
        initial = {name: item["stock"] for name, item in PRODUCTS.items() if name != "Sticker"}
        # Node 3 starts as primary; node 2 and node 1 are backups.
        self.nodes = {
            3: InventoryNode(3, "Primary", initial),
            2: InventoryNode(2, "Replica 1", initial),
            1: InventoryNode(1, "Replica 2", initial),
        }
        self.primary_id = 3
        self.election = BullyElection(3, self.nodes)
        self.election.primary_id = 3
        self.election.is_primary = True
        self.lock = RicartAgrawalaLock()
        self.orders = {}
        self.mutex = threading.RLock()

    @property
    def primary(self):
        return self.nodes[self.primary_id]

    def _canonical_name(self, name):
        return "Stickers" if name == "Sticker" else name

    def _replicate(self):
        inventory = self.primary.inventory
        synced = []
        for node_id, node in self.nodes.items():
            if node_id != self.primary_id and node.online:
                node.synchronize(inventory)
                synced.append(node.name)
        return synced

    def checkout(self, items, transaction_id=None):
        transaction_id = transaction_id or str(uuid.uuid4())
        with self.mutex:
            if transaction_id in self.orders:
                return {"success": True, "duplicate": True, **self.orders[transaction_id]}
            if not isinstance(items, list) or not items:
                return {"success": False, "error": "Your cart is empty."}

            lock_timestamp = self.lock.acquire(self.primary_id)
            try:
                normalized = []
                for item in items:
                    name = self._canonical_name(str(item.get("name", "")))
                    quantity = item.get("quantity", 1)
                    if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity < 1:
                        return {"success": False, "error": f"Invalid quantity for {name}."}
                    if name not in self.primary.inventory or name not in PRODUCTS:
                        return {"success": False, "error": f"Unknown product: {name}."}
                    normalized.append((name, quantity))

                # Validate the entire cart before changing any stock (atomic check).
                requested = {}
                for name, quantity in normalized:
                    requested[name] = requested.get(name, 0) + quantity
                for name, quantity in requested.items():
                    available = self.primary.inventory[name]
                    if available < quantity:
                        return {"success": False, "error": f"Not enough stock for {name}. Available: {available}."}

                for name, quantity in requested.items():
                    self.primary.inventory[name] -= quantity

                synced = self._replicate()
                order_items = [
                    {"name": name, "quantity": qty, "price": PRODUCTS[name]["price"],
                     "line_total": round(PRODUCTS[name]["price"] * qty, 2)}
                    for name, qty in requested.items()
                ]
                total = round(sum(i["line_total"] for i in order_items), 2)
                result = {
                    "transaction_id": transaction_id,
                    "items": order_items,
                    "total": total,
                    "primary": self.primary.name,
                    "lock_timestamp": lock_timestamp,
                    "replicas_synchronized": synced,
                    "inventory": dict(self.primary.inventory),
                }
                self.orders[transaction_id] = result
                return {"success": True, **result}
            finally:
                self.lock.release(self.primary_id)

    def fail_primary(self):
        with self.mutex:
            failed_id = self.primary_id
            self.nodes[failed_id].online = False
            self.election.mark_node_failed(failed_id)
            active = [i for i, n in self.nodes.items() if n.online]
            if not active:
                return {"success": False, "error": "No active inventory nodes remain."}
            # Start the election from the highest-priority active node.
            candidate = max(active)
            self.election.node_id = candidate
            winner = self.election.start_election(active)
            self.primary_id = winner
            return {"success": True, "failed_node": failed_id, "primary_id": winner,
                    "primary": self.primary.name, "messages": self.election.last_messages}

    def recover_node(self, node_id):
        with self.mutex:
            node_id = int(node_id)
            if node_id not in self.nodes:
                return {"success": False, "error": "Unknown node ID."}
            node = self.nodes[node_id]
            node.online = True
            node.synchronize(self.primary.inventory)
            self.election.mark_node_recovered(node_id)
            # Recovery does not automatically preempt the current coordinator.
            return {"success": True, "node": node.name, "synced_from": self.primary.name,
                    "inventory": dict(node.inventory), "primary": self.primary.name}

    def status(self):
        with self.mutex:
            return {
                "primary_id": self.primary_id,
                "primary": self.primary.name,
                "nodes": [
                    {"node_id": n.node_id, "name": n.name,
                     "online": n.online, "role": "PRIMARY" if i == self.primary_id else "BACKUP",
                     "inventory": dict(n.inventory)}
                    for i, n in sorted(self.nodes.items(), reverse=True)
                ],
                "order_count": len(self.orders),
            }

manager = ReplicationManager()

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(UI_DIR), **kwargs)

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204); self.end_headers()

    def _json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/status":
            return self._json(200, manager.status())
        if path == "/api/products":
            return self._json(200, {"products": [
                {"name": n, "price": d["price"], "stock": manager.primary.inventory.get(n, 0)}
                for n, d in PRODUCTS.items() if n != "Sticker"
            ]})
        if path == "/":
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            length = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(length) or b"{}")
        except (ValueError, json.JSONDecodeError):
            return self._json(400, {"success": False, "error": "Invalid JSON request."})
        if path == "/api/checkout":
            try:
                result = manager.checkout(
                    data.get("items"),
                    data.get("transaction_id")
                )
                return self._json(
                    200 if result.get("success") else 409,
                    result
                )
            except Exception as e:
                print("CHECKOUT ERROR:", repr(e))
                return self._json(500, {
                    "success": False,
                    "error": str(e)
                })
        if path == "/api/fail-primary":
            result = manager.fail_primary()
            return self._json(200 if result.get("success") else 503, result)
        if path == "/api/recover":
            result = manager.recover_node(data.get("node_id", 3))
            return self._json(200 if result.get("success") else 400, result)
        return self._json(404, {"success": False, "error": "Unknown endpoint."})


def main():
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Milestone 5 demo running at http://127.0.0.1:{PORT}")
    print("API: GET /api/status | POST /api/fail-primary | POST /api/recover | POST /api/checkout")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        server.server_close()

if __name__ == "__main__":
    main()
