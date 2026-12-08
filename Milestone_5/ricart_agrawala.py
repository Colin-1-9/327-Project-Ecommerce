"""Lamport timestamp ordering for the local Ricart-Agrawala demo.

The condition-variable implementation serializes concurrent checkout threads
inside one Python process. It illustrates timestamp/peer-ID ordering but does
not send REQUEST/REPLY messages between independent processes.
"""
from threading import Condition

class RicartAgrawalaLock:
    def __init__(self):
        self.clock = 0
        self.condition = Condition()
        self.pending = []
        self.owner = None

    def acquire(self, peer_id):
        peer_id = int(peer_id)
        with self.condition:
            self.clock += 1
            request = (self.clock, peer_id)
            self.pending.append(request)
            self.pending.sort()
            while self.owner is not None or self.pending[0] != request:
                self.condition.wait()
            self.pending.remove(request)
            self.owner = peer_id
            return request[0]

    def release(self, peer_id):
        with self.condition:
            if self.owner != int(peer_id):
                raise RuntimeError("Only the lock owner may release it")
            self.owner = None
            self.condition.notify_all()
