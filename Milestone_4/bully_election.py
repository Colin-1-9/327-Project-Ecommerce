
class BullyElection:
    def __init__(self, node_id, all_nodes):
        self.node_id = node_id
        self.all_nodes = all_nodes
        self.is_primary = False
        self.active_nodes = set(all_nodes)

    def start_election(self):
        print(f"\nNode {self.node_id} starts an election.")

        higher_nodes = [
            node for node in self.active_nodes
            if node > self.node_id
        ]

        if not higher_nodes:
            self.is_primary = True
            print(f"Node {self.node_id} becomes PRIMARY.")
            return self.node_id

        for node in higher_nodes:
            print(f"Node {self.node_id} sends ELECTION to Node {node}")

        # In this simplified simulation, the highest
        # available node wins.
        winner = max(self.active_nodes)

        self.is_primary = (winner == self.node_id)

        print(f"Node {winner} becomes PRIMARY.")
        return winner

    def mark_node_failed(self, node_id):
        self.active_nodes.discard(node_id)
        print(f"Node {node_id} is unavailable.")

    def get_primary(self):
        return max(self.active_nodes)


if __name__ == "__main__":
    nodes = [1, 2]

    node2 = BullyElection(2, nodes)
    node2.mark_node_failed(1)

    winner = node2.start_election()

    print(f"\nCurrent primary: Node {winner}")
