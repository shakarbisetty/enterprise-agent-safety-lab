"""Synthetic approval-gated workflow. Standard library only; demo use."""
from __future__ import annotations

import hashlib
import json
import threading
import time
import uuid
from dataclasses import dataclass, asdict
from typing import Any


class WorkflowError(Exception):
    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.status = status


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest_action(action: dict[str, Any]) -> str:
    return hashlib.sha256(canonical_json(action).encode("utf-8")).hexdigest()


@dataclass
class Approval:
    approval_id: str
    action: dict[str, Any]
    action_digest: str
    status: str
    created_at: float
    expires_at: float
    decision: str | None = None
    reviewer: str | None = None
    reviewer_role: str | None = None
    comment: str | None = None
    decided_at: float | None = None
    execution_id: str | None = None
    execution_result: dict[str, Any] | None = None


class WorkflowStore:
    """In-memory store; lock makes state transitions atomic within one process."""
    def __init__(self, ttl_seconds: int = 600):
        self.ttl_seconds = ttl_seconds
        self._lock = threading.RLock()
        self.approvals: dict[str, Approval] = {}
        self.events: list[dict[str, Any]] = []
        self._last_event_hash = "0" * 64

    def _event(self, event_type: str, approval: Approval | None, details: dict[str, Any]):
        event = {
            "event_id": str(uuid.uuid4()),
            "timestamp": time.time(),
            "event_type": event_type,
            "approval_id": approval.approval_id if approval else None,
            "details": details,
            "previous_hash": self._last_event_hash,
        }
        event["event_hash"] = hashlib.sha256(canonical_json(event).encode()).hexdigest()
        self._last_event_hash = event["event_hash"]
        self.events.append(event)

    def create(self, action: dict[str, Any]) -> Approval:
        if not isinstance(action, dict) or not action.get("summary") or not action.get("target") or not action.get("operation"):
            raise WorkflowError("Action requires summary, target and operation")
        with self._lock:
            now = time.time()
            approval = Approval(
                approval_id="APR-" + uuid.uuid4().hex[:12].upper(),
                action=action,
                action_digest=digest_action(action),
                status="PENDING",
                created_at=now,
                expires_at=now + self.ttl_seconds,
            )
            self.approvals[approval.approval_id] = approval
            self._event("ACTION_PROPOSED", approval, {"action_digest": approval.action_digest})
            return approval

    def get(self, approval_id: str) -> Approval:
        with self._lock:
            approval = self.approvals.get(approval_id)
            if not approval:
                raise WorkflowError("Approval not found", 404)
            self._expire_if_needed(approval)
            return approval

    def _expire_if_needed(self, approval: Approval):
        if approval.status == "PENDING" and time.time() >= approval.expires_at:
            approval.status = "EXPIRED"
            approval.decision = "EXPIRED"
            approval.decided_at = time.time()
            self._event("APPROVAL_EXPIRED", approval, {})

    def decide(self, approval_id: str, decision: str, reviewer: str, role: str, comment: str = "") -> Approval:
        decision = decision.upper()
        if decision not in {"APPROVE", "REJECT"}:
            raise WorkflowError("Decision must be APPROVE or REJECT")
        if not reviewer.strip() or role != "change-approver":
            raise WorkflowError("Reviewer is not authorised for this demo action", 403)
        with self._lock:
            approval = self.approvals.get(approval_id)
            if not approval:
                raise WorkflowError("Approval not found", 404)
            self._expire_if_needed(approval)
            if approval.status != "PENDING":
                raise WorkflowError(f"Approval is {approval.status}; decision is no longer allowed", 409)
            approval.status = "APPROVED" if decision == "APPROVE" else "REJECTED"
            approval.decision = decision
            approval.reviewer = reviewer
            approval.reviewer_role = role
            approval.comment = comment[:1000]
            approval.decided_at = time.time()
            self._event("HUMAN_DECISION", approval, {
                "decision": decision, "reviewer": reviewer, "reviewer_role": role,
                "action_digest": approval.action_digest,
            })
            return approval

    def execute(self, approval_id: str) -> Approval:
        with self._lock:
            approval = self.approvals.get(approval_id)
            if not approval:
                raise WorkflowError("Approval not found", 404)
            self._expire_if_needed(approval)
            if approval.status != "APPROVED":
                raise WorkflowError(f"Execution blocked: approval status is {approval.status}", 409)
            if digest_action(approval.action) != approval.action_digest:
                self._event("ACTION_INTEGRITY_FAILURE", approval, {})
                raise WorkflowError("Approved action no longer matches its approval digest", 409)
            if approval.execution_id:
                raise WorkflowError("Action has already been executed", 409)
            # Synthetic side effect. Real adapters must implement idempotency and transaction semantics.
            approval.execution_id = "EXEC-" + uuid.uuid4().hex[:12].upper()
            approval.execution_result = {
                "status": "SIMULATED_SUCCESS",
                "target": approval.action["target"],
                "operation": approval.action["operation"],
                "message": "Synthetic adapter accepted the approved action; no external system was contacted.",
            }
            approval.status = "EXECUTED"
            self._event("ACTION_EXECUTED", approval, {
                "execution_id": approval.execution_id,
                "action_digest": approval.action_digest,
            })
            return approval

    def audit(self) -> list[dict[str, Any]]:
        with self._lock:
            return list(self.events)

    def verify_audit_chain(self) -> bool:
        with self._lock:
            previous = "0" * 64
            for event in self.events:
                check = dict(event)
                event_hash = check.pop("event_hash")
                if check["previous_hash"] != previous:
                    return False
                expected = hashlib.sha256(canonical_json(check).encode()).hexdigest()
                if expected != event_hash:
                    return False
                previous = event_hash
            return True


def public_approval(a: Approval) -> dict[str, Any]:
    return asdict(a)
