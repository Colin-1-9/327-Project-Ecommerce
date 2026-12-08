"""Bully-election demonstration used by the local Milestone 5 simulator.

This models ELECTION/OK/COORDINATOR messages in one process. It is not a
socket-based implementation between independent machines.
"""

class BullyElection:
    def __init__(self, node_id, all_nodes):
        self.node_id = int(node_id)
        self.all_nodes = sorted({int(n) for n in all_nodes})
        self.active_nodes = set(self.all_nodes)
        self.is_primary = False
        self.primary_id = None
        self.last_messages = []

    def start_election(self, active_nodes=None):
        if active_nodes is not None:
            self.active_nodes = set(active_nodes)
        self.active_nodes.add(self.node_id)
        if self.node_id not in self.active_nodes:
            raise RuntimeError("An offline node cannot start an election")

        messages = [f"Node {self.node_id} -> ELECTION to higher-ID nodes"]
        higher = sorted(n for n in self.active_nodes if n > self.node_id)
        if higher:
            for node in higher:
                messages.append(f"Node {node} -> OK (alive)")
        winner = max(self.active_nodes)
        messages.append(f"Node {winner} -> COORDINATOR (new primary)")
        self.primary_id = winner
        self.is_primary = (winner == self.node_id)
        self.last_messages = messages
        return winner

    def mark_node_failed(self, node_id):
        self.active_nodes.discard(int(node_id))
        if self.primary_id == int(node_id):
            self.primary_id = None
        self.is_primary = (self.primary_id == self.node_id)

    def mark_node_recovered(self, node_id):
        self.active_nodes.add(int(node_id))

    def get_primary(self):
        if not self.active_nodes:
            return None
        return max(self.active_nodes)
