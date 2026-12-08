MILESTONE 5 - INTEGRATED LOCAL DEMONSTRATION
============================================

REQUIREMENTS
- Python 3.9 or newer
- No third-party Python packages are required

RUN
1. Extract the Milestone_5 folder.
2. Open a terminal in the folder containing replica.py.
3. Run: python replica.py
4. Open: http://127.0.0.1:8000
5. Add products to the cart and complete checkout.

WHAT IS CONNECTED
- UI checkout sends the cart to the Python backend (POST /api/checkout).
- The backend validates the complete cart before changing any stock.
- A transaction ID prevents the same transaction from being applied twice.
- The Ricart-Agrawala-inspired lock serializes checkout requests and orders
  waiting requests by (Lamport timestamp, peer ID).
- Inventory changes are copied to every online backup before checkout returns.
- The Bully-election module selects the highest-ID available node when the
  active primary is marked failed.
- A recovered node synchronizes from the current primary and does not
  automatically take leadership back.

FAILOVER DEMO
With the server running, use a second terminal:

  curl -X POST http://127.0.0.1:8000/api/fail-primary
  curl http://127.0.0.1:8000/api/status

The starting primary is node 3. After it is marked failed, node 2 is elected.
Continue checkout in the browser; purchases are then handled by node 2 and
replicated to other online nodes.

RECOVERY DEMO
  curl -X POST -H "Content-Type: application/json" \
    -d '{"node_id":3}' http://127.0.0.1:8000/api/recover
  curl http://127.0.0.1:8000/api/status

Node 3 rejoins as a backup and synchronizes its inventory from the current
primary (node 2).

IMPORTANT SCOPE / LIMITATIONS
This package is an integrated single-process demonstration. The simulated
nodes share one Python process and memory; election messages are logged as
algorithm steps rather than sent over a network. The lock illustrates
Ricart-Agrawala timestamp ordering among local checkout threads, but it does
not exchange REQUEST/REPLY messages across independent processes. The local
failure endpoint explicitly marks a node down; it is not heartbeat-based
failure detection. Therefore this demonstrates the workflow and integration
for a class milestone, but it should not be described as a production-grade
networked distributed cluster. A true distributed implementation would need
socket-based peer messaging, heartbeat timeouts, persistent per-node storage,
quorum/partition handling, and leader terms/fencing.

API
GET  /api/status
GET  /api/products
POST /api/checkout      JSON: {"transaction_id":"...", "items":[{"name":"Hat","quantity":1}]}
POST /api/fail-primary  JSON: {}
POST /api/recover       JSON: {"node_id":3}
