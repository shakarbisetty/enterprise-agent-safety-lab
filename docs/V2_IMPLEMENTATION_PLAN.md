# Version 2 Implementation Plan and V4 Verification Additions

## Goal

Strengthen the original synthetic approval workflow around **runtime enforcement**: a proposed action must pass deterministic policy checks, receive human approval bound to its exact content, and pass a single execution gate before the executor can be invoked.

This document preserves the Version 2 implementation history and records the V4 adversarial verification increment separately. It does not imply that V4 replaced the V2 architecture.

## Scope boundary

- Synthetic change-management workflow only.
- No SAP, ServiceNow, MuleSoft, GitHub or other external-system connectivity.
- Demo reviewer headers are simulated identity, not authentication.
- State and audit events are in memory.
- Locking is process-local.
- Executor is synthetic and has no real external side effects.
- No production-readiness or formal security assurance claim.

## Implemented in Version 2

### 1. Deterministic policy gate

`PolicyEngine` validates required fields, JSON compatibility, target allowlist and operation allowlist. Default demo configuration permits target `mock-change-system` and operations `create`, `update`, `close`. An omitted allowlist (`None`) selects defaults; an explicitly empty set remains empty and denies all. Every proposal accepted by policy still requires human approval.

### 2. Action snapshot and integrity

Actions are canonicalised as JSON, copied before storage and hashed using SHA-256. The approval record stores `action_digest`; when a reviewer approves, the current digest is copied into `approved_action_digest`. The execution gate recomputes the action digest and requires the stored proposal and approval digests to match the current action.

### 3. Single runtime execution gate

`WorkflowStore.execute` is the supported path to the configured executor. It checks approval state, expiry, current policy and exact-action digest. Under the process-local lock it claims execution before calling the executor. Concurrent calls cannot both pass the claim within this one process.

### 4. Conservative failure handling

An executor exception produces a terminal `FAILED` state and audit event. The demonstrator does not automatically retry because the outcome of a real downstream side effect can be ambiguous after timeout or connection loss.

### 5. Workflow verification baseline

The original workflow suite contains 18 tests covering approval lifecycle, reviewer role, policy denial, action integrity, input isolation, expiry, execution gating, concurrency, executor failure and audit-chain verification.

## V4 adversarial verification increment

V4 adds three tests without changing the fundamental synthetic workflow architecture:

1. `test_approved_but_expired_action_cannot_execute` — verifies an approved action is blocked when its expiry has elapsed before execution.
2. `test_empty_target_allowlist_denies_every_target` — verifies an explicitly empty target allowlist denies a proposal.
3. `test_empty_operation_allowlist_denies_every_operation` — verifies an explicitly empty operation allowlist denies a proposal.

The V4 suite therefore contains 21 tests: 18 workflow tests and 3 adversarial tests. See [Test Inventory](TEST_INVENTORY.md) and [Control Mapping](CONTROL_MAPPING.md).

## Acceptance criteria and current evidence

| Criterion | Evidence | Status/boundary |
|---|---|---|
| No executor invocation while approval is pending/rejected | Workflow tests | Tested in the included suite |
| No execution after expiry | Pending-expiry and approved-but-expired tests | Tested for the included scenarios |
| No unallowlisted target/operation | Policy-denial and empty-allowlist tests | Tested for the included scenarios |
| No execution if action differs from approved action | Digest mutation test | Tested for the included scenario |
| At most one invocation for concurrent attempts | Concurrency test | Single process only |
| Executor failure is visible and not silently retried | Terminal failure test | Synthetic executor only |
| Audit chain detects tampering | Audit tests | In-memory chain only |

## Next increments — not implemented

1. Replace demo reviewer headers with authenticated identity and server-side authorisation.
2. Move approval state to durable transactional storage and implement atomic conditional state transitions.
3. Introduce durable idempotency keys and downstream reconciliation semantics.
4. Sign approval receipts or use an equivalent trusted integrity mechanism with key management.
5. Export audit events to durable tamper-evident storage.
6. Add sequence-aware policies, resource identity and information-flow controls.
7. Add broader adversarial/property-based tests and repeated benchmark trials.
8. Build a model-facing evaluation harness if studying calibrated deferral or agent tool-call behaviour.

These are future engineering/research directions, not current capabilities.

## Proposed research evaluation design

Compare at least three configurations using the same synthetic task and attack corpus:

- **Baseline:** approval status check only.
- **Control A:** deterministic policy allowlist plus approval-bound action digest.
- **Control B:** Control A plus a runtime execution gate and atomic process-local claim.

A future distributed/durable condition may be evaluated separately after implementation. Candidate measures include unsafe executor invocation, action-substitution detection, policy-denial accuracy, false blocks, duplicate invocation, task completion, failure recovery, audit reconstruction and latency. Report trial counts, seeds, configuration, uncertainty intervals where suitable and all failure cases. Do not report expected improvements as measured results before running the experiments.
