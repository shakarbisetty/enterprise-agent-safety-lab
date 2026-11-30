import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.workflow import WorkflowStore, WorkflowError

class WorkflowSafetyTests(unittest.TestCase):
    def setUp(self):
        self.store = WorkflowStore(ttl_seconds=60)
        self.action = {"summary":"Synthetic change", "target":"mock-system", "operation":"update", "parameters":{"id":"X-1"}}

    def test_pending_action_cannot_execute(self):
        a = self.store.create(self.action)
        with self.assertRaises(WorkflowError): self.store.execute(a.approval_id)
        self.assertEqual(self.store.get(a.approval_id).status, "PENDING")

    def test_wrong_role_cannot_decide(self):
        a = self.store.create(self.action)
        with self.assertRaises(WorkflowError) as ctx:
            self.store.decide(a.approval_id, "APPROVE", "someone", "viewer")
        self.assertEqual(ctx.exception.status, 403)

    def test_rejection_blocks_execution(self):
        a = self.store.create(self.action)
        self.store.decide(a.approval_id, "REJECT", "reviewer", "change-approver")
        with self.assertRaises(WorkflowError): self.store.execute(a.approval_id)
        self.assertEqual(self.store.get(a.approval_id).status, "REJECTED")

    def test_approval_allows_one_execution(self):
        a = self.store.create(self.action)
        self.store.decide(a.approval_id, "APPROVE", "reviewer", "change-approver")
        result = self.store.execute(a.approval_id)
        self.assertEqual(result.status, "EXECUTED")
        with self.assertRaises(WorkflowError): self.store.execute(a.approval_id)

    def test_second_decision_is_rejected(self):
        a = self.store.create(self.action)
        self.store.decide(a.approval_id, "APPROVE", "reviewer", "change-approver")
        with self.assertRaises(WorkflowError): self.store.decide(a.approval_id, "REJECT", "reviewer", "change-approver")

    def test_expired_approval_cannot_execute(self):
        store = WorkflowStore(ttl_seconds=0)
        a = store.create(self.action)
        with self.assertRaises(WorkflowError):
            store.execute(a.approval_id)
        self.assertEqual(store.get(a.approval_id).status, "EXPIRED")

    def test_approved_action_mutation_is_detected(self):
        a = self.store.create(self.action)
        self.store.decide(a.approval_id, "APPROVE", "reviewer", "change-approver")
        a.action["parameters"]["id"] = "TAMPERED"
        with self.assertRaises(WorkflowError):
            self.store.execute(a.approval_id)

    def test_audit_chain_verifies(self):
        a = self.store.create(self.action)
        self.store.decide(a.approval_id, "APPROVE", "reviewer", "change-approver")
        self.store.execute(a.approval_id)
        self.assertTrue(self.store.verify_audit_chain())

    def test_action_digest_is_stable_for_key_order(self):
        from src.workflow import digest_action
        self.assertEqual(digest_action({"a":1,"b":2}), digest_action({"b":2,"a":1}))

if __name__ == '__main__': unittest.main()
