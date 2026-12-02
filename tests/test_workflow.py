import sys
import threading
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.workflow import WorkflowStore, WorkflowError, PolicyEngine, digest_action


class CountingExecutor:
    def __init__(self):
        self.calls = 0
        self.lock = threading.Lock()

    def execute(self, action, execution_id):
        with self.lock:
            self.calls += 1
        return {"status": "TEST_SUCCESS", "execution_id": execution_id,
                "target": action["target"], "operation": action["operation"]}


class FailingExecutor:
    def execute(self, action, execution_id):
        raise RuntimeError("synthetic downstream failure")


class WorkflowSafetyTests(unittest.TestCase):
    def setUp(self):
        self.store = WorkflowStore(ttl_seconds=60)
        self.action = {"summary": "Synthetic change", "target": "mock-change-system",
                       "operation": "update", "parameters": {"id": "X-1"}}

    def approve(self, store=None, action=None):
        store = store or self.store
        a = store.create(action or self.action)
        return store.decide(a.approval_id, "APPROVE", "reviewer", "change-approver")

    def test_pending_action_cannot_execute(self):
        a = self.store.create(self.action)
        with self.assertRaises(WorkflowError):
            self.store.execute(a.approval_id)
        self.assertEqual(self.store.get(a.approval_id).status, "PENDING")

    def test_wrong_role_cannot_decide(self):
        a = self.store.create(self.action)
        with self.assertRaises(WorkflowError) as ctx:
            self.store.decide(a.approval_id, "APPROVE", "someone", "viewer")
        self.assertEqual(ctx.exception.status, 403)

    def test_rejection_blocks_execution(self):
        a = self.store.create(self.action)
        self.store.decide(a.approval_id, "REJECT", "reviewer", "change-approver")
        with self.assertRaises(WorkflowError):
            self.store.execute(a.approval_id)
        self.assertEqual(self.store.get(a.approval_id).status, "REJECTED")

    def test_approval_allows_one_execution(self):
        a = self.approve()
        result = self.store.execute(a.approval_id)
        self.assertEqual(result.status, "EXECUTED")
        with self.assertRaises(WorkflowError):
            self.store.execute(a.approval_id)

    def test_second_decision_is_rejected(self):
        a = self.approve()
        with self.assertRaises(WorkflowError):
            self.store.decide(a.approval_id, "REJECT", "reviewer", "change-approver")

    def test_expired_approval_cannot_execute(self):
        store = WorkflowStore(ttl_seconds=0)
        a = store.create(self.action)
        with self.assertRaises(WorkflowError):
            store.execute(a.approval_id)
        self.assertEqual(store.get(a.approval_id).status, "EXPIRED")

    def test_external_mutation_of_input_does_not_change_stored_action(self):
        action = {**self.action, "parameters": {"id": "X-1"}}
        a = self.store.create(action)
        action["parameters"]["id"] = "TAMPERED"
        self.assertEqual(self.store.get(a.approval_id).action["parameters"]["id"], "X-1")

    def test_internal_post_approval_mutation_is_detected(self):
        a = self.approve()
        self.store.approvals[a.approval_id].action["parameters"]["id"] = "TAMPERED"
        with self.assertRaises(WorkflowError):
            self.store.execute(a.approval_id)

    def test_policy_denies_unallowlisted_target(self):
        bad = {**self.action, "target": "real-sap"}
        with self.assertRaises(WorkflowError) as ctx:
            self.store.create(bad)
        self.assertEqual(ctx.exception.status, 403)

    def test_policy_denies_unallowlisted_operation(self):
        bad = {**self.action, "operation": "drop_database"}
        with self.assertRaises(WorkflowError):
            self.store.create(bad)

    def test_non_json_nan_is_rejected(self):
        bad = {**self.action, "parameters": {"value": float("nan")}}
        with self.assertRaises(WorkflowError):
            self.store.create(bad)

    def test_executor_is_not_called_before_approval(self):
        executor = CountingExecutor()
        store = WorkflowStore(executor=executor)
        a = store.create(self.action)
        with self.assertRaises(WorkflowError):
            store.execute(a.approval_id)
        self.assertEqual(executor.calls, 0)

    def test_executor_called_once_after_approval(self):
        executor = CountingExecutor()
        store = WorkflowStore(executor=executor)
        a = store.create(self.action)
        store.decide(a.approval_id, "APPROVE", "reviewer", "change-approver")
        store.execute(a.approval_id)
        self.assertEqual(executor.calls, 1)

    def test_concurrent_execute_claims_only_once(self):
        executor = CountingExecutor()
        store = WorkflowStore(executor=executor)
        a = store.create(self.action)
        store.decide(a.approval_id, "APPROVE", "reviewer", "change-approver")
        outcomes = []
        barrier = threading.Barrier(3)

        def run():
            barrier.wait()
            try:
                store.execute(a.approval_id)
                outcomes.append("success")
            except WorkflowError:
                outcomes.append("blocked")

        threads = [threading.Thread(target=run) for _ in range(2)]
        for t in threads:
            t.start()
        barrier.wait()
        for t in threads:
            t.join()
        self.assertCountEqual(outcomes, ["success", "blocked"])
        self.assertEqual(executor.calls, 1)

    def test_executor_failure_is_terminal_and_not_auto_retried(self):
        store = WorkflowStore(executor=FailingExecutor())
        a = store.create(self.action)
        store.decide(a.approval_id, "APPROVE", "reviewer", "change-approver")
        with self.assertRaises(WorkflowError):
            store.execute(a.approval_id)
        self.assertEqual(store.get(a.approval_id).status, "FAILED")
        with self.assertRaises(WorkflowError):
            store.execute(a.approval_id)

    def test_audit_chain_verifies(self):
        a = self.approve()
        self.store.execute(a.approval_id)
        self.assertTrue(self.store.verify_audit_chain())

    def test_audit_tampering_is_detected(self):
        self.store.create(self.action)
        self.store.events[0]["details"]["action_digest"] = "tampered"
        self.assertFalse(self.store.verify_audit_chain())

    def test_action_digest_is_stable_for_key_order(self):
        self.assertEqual(digest_action({"a": 1, "b": 2}),
                         digest_action({"b": 2, "a": 1}))


if __name__ == "__main__":
    unittest.main()
