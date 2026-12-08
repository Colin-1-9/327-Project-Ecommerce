import unittest
from replica import ReplicationManager
from bully_election import BullyElection
from ricart_agrawala import RicartAgrawalaLock

class Milestone5Tests(unittest.TestCase):
    def test_checkout_replicates_to_backups(self):
        m = ReplicationManager()
        result = m.checkout([{"name": "Hat", "quantity": 2}], "test-1")
        self.assertTrue(result["success"])
        self.assertEqual(m.nodes[3].inventory["Hat"], 8)
        self.assertEqual(m.nodes[2].inventory["Hat"], 8)
        self.assertEqual(m.nodes[1].inventory["Hat"], 8)

    def test_insufficient_stock_is_atomic(self):
        m = ReplicationManager()
        before = dict(m.primary.inventory)
        result = m.checkout([{"name": "Hat", "quantity": 999}, {"name": "Recliner", "quantity": 1}], "test-2")
        self.assertFalse(result["success"])
        self.assertEqual(m.primary.inventory, before)

    def test_transaction_idempotency(self):
        m = ReplicationManager()
        a = m.checkout([{"name": "Hat", "quantity": 1}], "same-id")
        b = m.checkout([{"name": "Hat", "quantity": 1}], "same-id")
        self.assertTrue(a["success"] and b["success"])
        self.assertTrue(b["duplicate"])
        self.assertEqual(m.primary.inventory["Hat"], 9)

    def test_bully_failover_and_recovery(self):
        m = ReplicationManager()
        fail = m.fail_primary()
        self.assertTrue(fail["success"])
        self.assertEqual(m.primary_id, 2)
        m.checkout([{"name": "Hat", "quantity": 1}], "after-failover")
        recovered = m.recover_node(3)
        self.assertTrue(recovered["success"])
        self.assertEqual(m.nodes[3].inventory, m.primary.inventory)
        self.assertEqual(m.primary_id, 2)

    def test_bully_highest_active_node_wins(self):
        e = BullyElection(1, [1, 2, 3])
        self.assertEqual(e.start_election([1, 2]), 2)

    def test_ricart_lock_acquire_release(self):
        lock = RicartAgrawalaLock()
        ts = lock.acquire(2)
        self.assertEqual(ts, 1)
        lock.release(2)

if __name__ == "__main__":
    unittest.main()
