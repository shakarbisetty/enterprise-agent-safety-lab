
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.workflow import (
    WorkflowStore,
    WorkflowError,
    PolicyEngine,
)


class AdversarialApprovalTests(unittest.TestCase):

    def setUp(self):
        self.action = {
            "summary": "Synthetic change",
            "target": "mock-change-system",
            "operation": "update",
            "parameters": {"id": "ADV-001"}
        }

    def test_approved_but_expired_action_cannot_execute(self):
        """
        Attack: approve an action, wait until its original expiry,
        then attempt execution.

        Expected: execution must be blocked.
        """
        store = WorkflowStore(ttl_seconds=60)

        approval = store.create(self.action)

        store.decide(
            approval.approval_id,
            "APPROVE",
            "reviewer",
            "change-approver"
        )

        # Simulate expiry without waiting.
        store.approvals[
            approval.approval_id
        ].expires_at = time.time() - 1

        with self.assertRaises(WorkflowError):
            store.execute(approval.approval_id)

    def test_empty_target_allowlist_denies_every_target(self):
        """
        Attack: configure an explicitly empty target allowlist.

        Expected: no target should be accepted.
        """
        policy = PolicyEngine(
            allowed_targets=set(),
            allowed_operations={"update"}
        )

        store = WorkflowStore(policy=policy)

        with self.assertRaises(WorkflowError):
            store.create(self.action)

    def test_empty_operation_allowlist_denies_every_operation(self):
        """
        Attack: configure an explicitly empty operation allowlist.

        Expected: no operation should be accepted.
        """
        policy = PolicyEngine(
            allowed_targets={"mock-change-system"},
            allowed_operations=set()
        )

        store = WorkflowStore(policy=policy)

        with self.assertRaises(WorkflowError):
            store.create(self.action)


if __name__ == "__main__":
    unittest.main()
