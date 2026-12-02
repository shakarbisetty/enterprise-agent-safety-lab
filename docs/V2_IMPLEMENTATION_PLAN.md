# Version 2 Implementation Plan

## Goal

Incrementally strengthen the existing synthetic demonstrator, prioritising **runtime enforcement**: a proposed action must pass deterministic policy checks, receive human approval bound to its exact content, and pass a single execution gate before the executor can be invoked.

## Scope boundary

- Synthetic change-management workflow only.
- No SAP, ServiceNow, MuleSoft or other external system connectivity.
- Demo reviewer headers remain simulated identity, not authentication.
- In-memory store and process-local lock remain intentionally limited.
- No production-readiness or formal security assurance claim.

## Implemented in Version 2

### 1. Deterministic policy gate

`PolicyEngine` validates required fields, JSON compatibility, target allowlist and operation allowlist. Current defaults permit target `mock-change-system` and operations `create`, `update`, `close`. Every proposal accepted by the policy still requires human approval.

### 2. Action snapshot and integrity

Actions are canonicalised as JSON, copied before storage and hashed using SHA-256. The approval record stores `action_digest`; when a reviewer approves, the current digest is copied into `approved_action_digest`. The execution gate recomputes the action digest and requires both stored digests to match.

### 3. Single runtime execution gate

`WorkflowStore.execute` is the only supported path to the configured executor. It checks approval state, expiry, current policy and exact-action digest. Under the process-local lock it claims execution before calling the executor. Concurrent calls cannot both pass the claim in this single process.

### 4. Conservative failure handling

An executor exception produces a terminal `FAILED` state and audit event. The demonstrator does not automatically retry because the outcome of a real downstream side effect can be ambiguous after a timeout or connection loss.

### 5. Verification

The automated suite covers pending/rejected/expired blocking, wrong-role rejection, allowlist denial, action tampering, caller-input mutation, duplicate decisions, concurrent execute attempts, executor call counts, executor failure and audit-chain tampering.

## Acceptance criteria

- No executor invocation while approval is pending, rejected or expired.
- No executor invocation for a target or operation outside the allowlist.
- No executor invocation when the current action differs from the action approved.
- At most one executor invocation for concurrent attempts within one process.
- Executor failure is visible and is not silently retried.
- Tests are repeatable using Python standard library only.

## Next increments (not implemented yet)

1. Replace demo reviewer headers with authenticated identity and server-side authorisation (OIDC integration should be a separate optional module, not a hard-coded provider).
2. Move approval state to transactional durable storage and implement atomic conditional state transitions.
3. Introduce durable idempotency keys and downstream reconciliation semantics.
4. Sign approval receipts or use an equivalent trusted integrity mechanism with key management.
5. Export audit events to durable tamper-evident storage.
6. Add adversarial/property-based tests and repeated benchmark trials.

## Research evaluation design

Compare at least three configurations using the same synthetic task and attack corpus:

- Baseline: approval state check only.
- Control A: deterministic policy allowlist + approval-bound action digest.
- Control B: Control A + single runtime execution gate + atomic claim.

Measure unsafe execution rate, action-substitution detection, policy-denial accuracy, duplicate executor invocation rate, task completion rate, failure recovery, audit reconstruction completeness and latency. Report trial counts, seeds, configuration, confidence intervals where suitable, and all failure cases. Do not report expected improvements as measured results before running the experiments.
