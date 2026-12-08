
import threading


class RicartAgrawalaLock:
    """Local demonstration lock with Lamport timestamps."""

    def __init__(self):
        self.clock = 0
        self.lock = threading.Lock()

    def acquire(self, node_id):
        self.lock.acquire()
        self.clock += 1
        print(
            f"Node {node_id} enters critical section "
            f"at Lamport timestamp {self.clock}"
        )
        return self.clock

    def release(self, node_id):
        self.clock += 1
        print(
            f"Node {node_id} leaves critical section "
            f"at Lamport timestamp {self.clock}"
        )
        self.lock.release()
