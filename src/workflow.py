"""Synthetic approval-gated workflow with an explicit runtime execution gate.

Standard library only. This is a local research demonstrator, not production
security software. All execution effects are synthetic.
"""
from __future__ import annotations

import copy
import hashlib
import json
import threading
import time
import uuid
from dataclasses import dataclass, asdict
from typing import Any, Callable


class WorkflowError(Exception):
    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.status = status


def canonical_json(value: Any) -> str:
    """Canonical JSON; reject non-JSON numeric values such as NaN/Infinity."""
    try:
        return json.dumps(value, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False, allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise WorkflowError(f"Action must contain JSON-compatible values: {exc}")


def clone_json(value: Any) -> Any:
    """Create a detached JSON-only copy so caller mutation cannot alter stored state."""
    return json.loads(canonical_json(value))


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
    approved_action_digest: str | None = None
    execution_id: str | None = None
    execution_result: dict[str, Any] | None = None


class PolicyEngine:
    """Deterministic allowlist policy for the synthetic research environment."""
    def __init__(self, allowed_targets: set[str] | None = None,
                 allowed_operations: set[str] | None = None):
        # Distinguish an omitted policy (use safe demo defaults) from an
        # explicitly empty allowlist (deny all).
        self.allowed_targets = (
            {"mock-change-system"}
            if allowed_targets is None
            else set(allowed_targets)
        )
        self.allowed_operations = (
            {"create", "update", "close"}
            if allowed_operations is None
            else set(allowed_operations)
        )

    def validate(self, action: dict[str, Any]) -> None:
        if not isinstance(action, dict):
            raise WorkflowError("Action must be a JSON object")
        for field in ("summary", "target", "operation"):
            if not isinstance(action.get(field), str) or not action[field].strip():
                raise WorkflowError(f"Action requires non-empty string field: {field}")
        if action["target"] not in self.allowed_targets:
            raise WorkflowError("Policy denied action: target is not allowlisted", 403)
        if action["operation"] not in self.allowed_operations:
            raise WorkflowError("Policy denied action: operation is not allowlisted", 403)
        # Validate the entire payload before it is stored or hashed.
        canonical_json(action)


class SyntheticExecutor:
    """Illustrative adapter. It never contacts an external system."""
    def execute(self, action: dict[str, Any], execution_id: str) -> dict[str, Any]:
        return {
            "status": "SIMULATED_SUCCESS",
            "target": action["target"],
            "operation": action["operation"],
            "message": "Synthetic adapter accepted the approved action; no external system was contacted.",
            "execution_id": execution_id,
        }


class WorkflowStore:
    """In-memory state store; lock serialises transitions within one process.

    The `execute` method is the sole execution gate: it revalidates policy,
    checks the exact approved action digest, claims execution atomically, and
    only then invokes the configured executor.
    """
    def __init__(self, ttl_seconds: int = 600,
                 policy: PolicyEngine | None = None,
                 executor: SyntheticExecutor | None = None):
        self.ttl_seconds = ttl_seconds
        self.policy = policy or PolicyEngine()
        self.executor = executor or SyntheticExecutor()
        self._lock = threading.RLock()
        self.approvals: dict[str, Approval] = {}
        self.events: list[dict[str, Any]] = []
        self._last_event_hash = "0" * 64

    def _snapshot(self, approval: Approval) -> Approval:
        return copy.deepcopy(approval)

    def _event(self, event_type: str, approval: Approval | None, details: dict[str, Any]):
        event = {
            "event_id": str(uuid.uuid4()),
            "timestamp": time.time(),
            "event_type": event_type,
            "approval_id": approval.approval_id if approval else None,
            "details": clone_json(details),
            "previous_hash": self._last_event_hash,
        }
        event["event_hash"] = hashlib.sha256(canonical_json(event).encode()).hexdigest()
        self._last_event_hash = event["event_hash"]
        self.events.append(event)

    def create(self, action: dict[str, Any]) -> Approval:
        self.policy.validate(action)
        stored_action = clone_json(action)
        with self._lock:
            now = time.time()
            approval = Approval(
                approval_id="APR-" + uuid.uuid4().hex[:12].upper(),
                action=stored_action,
                action_digest=digest_action(stored_action),
                status="PENDING",
                created_at=now,
                expires_at=now + self.ttl_seconds,
            )
            self.approvals[approval.approval_id] = approval
            self._event("ACTION_PROPOSED", approval, {
                "action_digest": approval.action_digest,
                "policy": "ALLOWLISTED_REQUIRES_HUMAN_APPROVAL",
            })
            return self._snapshot(approval)

    def get(self, approval_id: str) -> Approval:
        with self._lock:
            approval = self.approvals.get(approval_id)
            if not approval:
                raise WorkflowError("Approval not found", 404)
            self._expire_if_needed(approval)
            return self._snapshot(approval)

    def _expire_if_needed(self, approval: Approval):
        # Approval is time-bound even after a reviewer has approved it.
        # An expired approval must never reach the execution gate.
        if (
            approval.status in {"PENDING", "APPROVED"}
            and time.time() >= approval.expires_at
        ):
            approval.status = "EXPIRED"
            approval.decision = "EXPIRED"
            approval.decided_at = time.time()
            self._event(
                "APPROVAL_EXPIRED",
                approval,
                {"reason": "Approval expired before execution"},
            )

    def decide(self, approval_id: str, decision: str, reviewer: str,
               role: str, comment: str = "") -> Approval:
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
            # Revalidate the stored proposal immediately before recording consent.
            self.policy.validate(approval.action)
            current_digest = digest_action(approval.action)
            if current_digest != approval.action_digest:
                self._event("ACTION_INTEGRITY_FAILURE", approval, {"phase": "decision"})
                raise WorkflowError("Proposed action no longer matches its original digest", 409)
            approval.status = "APPROVED" if decision == "APPROVE" else "REJECTED"
            approval.decision = decision
            approval.reviewer = reviewer
            approval.reviewer_role = role
            approval.comment = comment[:1000]
            approval.decided_at = time.time()
            approval.approved_action_digest = current_digest if decision == "APPROVE" else None
            self._event("HUMAN_DECISION", approval, {
                "decision": decision, "reviewer": reviewer,
                "reviewer_role": role, "action_digest": current_digest,
            })
            return self._snapshot(approval)

    def execute(self, approval_id: str) -> Approval:
        """Enforce approval and action integrity before the only executor call."""
        with self._lock:
            approval = self.approvals.get(approval_id)
            if not approval:
                raise WorkflowError("Approval not found", 404)
            self._expire_if_needed(approval)
            if approval.status != "APPROVED":
                raise WorkflowError(f"Execution blocked: approval status is {approval.status}", 409)

            # Re-run deterministic policy at the point of execution.
            self.policy.validate(approval.action)
            current_digest = digest_action(approval.action)
            if (current_digest != approval.action_digest or
                    approval.approved_action_digest != approval.action_digest):
                self._event("ACTION_INTEGRITY_FAILURE", approval, {"phase": "execution"})
                raise WorkflowError("Execution blocked: action differs from the approved action", 409)

            if approval.execution_id or approval.status in {"EXECUTING", "EXECUTED"}:
                raise WorkflowError("Action has already been claimed or executed", 409)

            # Claim before invoking the adapter. The lock makes this claim
            # mutually exclusive in this single-process demonstrator.
            approval.status = "EXECUTING"
            approval.execution_id = "EXEC-" + uuid.uuid4().hex[:12].upper()
            self._event("EXECUTION_CLAIMED", approval, {
                "execution_id": approval.execution_id,
                "action_digest": approval.action_digest,
            })
            try:
                result = self.executor.execute(clone_json(approval.action), approval.execution_id)
                approval.execution_result = clone_json(result)
                approval.status = "EXECUTED"
                self._event("ACTION_EXECUTED", approval, {
                    "execution_id": approval.execution_id,
                    "action_digest": approval.action_digest,
                    "result_status": result.get("status", "UNKNOWN"),
                })
            except Exception as exc:
                approval.status = "FAILED"
                approval.execution_result = {"status": "FAILED", "message": str(exc)[:500]}
                self._event("ACTION_EXECUTION_FAILED", approval, {
                    "execution_id": approval.execution_id,
                    "error_type": type(exc).__name__,
                })
                raise WorkflowError("Synthetic execution failed; action is not automatically retried", 502)
            return self._snapshot(approval)

    def audit(self) -> list[dict[str, Any]]:
        with self._lock:
            return copy.deepcopy(self.events)

    def verify_audit_chain(self) -> bool:
        with self._lock:
            previous = "0" * 64
            for event in self.events:
                check = dict(event)
                event_hash = check.pop("event_hash", None)
                if check.get("previous_hash") != previous:
                    return False
                expected = hashlib.sha256(canonical_json(check).encode()).hexdigest()
                if expected != event_hash:
                    return False
                previous = event_hash
            return True


def public_approval(a: Approval) -> dict[str, Any]:
    return asdict(a)
