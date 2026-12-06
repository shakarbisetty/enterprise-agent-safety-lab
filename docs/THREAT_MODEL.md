# Threat Model — V4 Demonstrator

## Purpose and scope

This threat model describes the synthetic, single-process approval workflow in this repository. It is intended to make assumptions and residual risks explicit. It is not a formal security assessment and does not establish production readiness.

## Assets

- Proposed action and parameters.
- Target and operation allowlist configuration.
- Approval state, expiry and reviewer decision.
- Proposal action digest and approved action digest.
- Execution claim, executor invocation and result.
- In-memory audit event sequence.

## Trust boundaries

- Caller/agent proposal to workflow API.
- Input validation and snapshotting to policy engine.
- Pending proposal to human reviewer interface.
- Reviewer decision to approval state.
- Approval state and action integrity to runtime execution gate.
- Execution gate to synthetic executor.
- In-memory event trail to any exported evidence.

## Threat actors and failure sources

- Malicious, compromised or unreliable agent/caller.
- Unauthorised or compromised reviewer session.
- Attempt to use an unapproved target or operation.
- Action mutation between proposal, approval and execution.
- Expired approval used after a delay.
- Empty or misconfigured allowlist.
- Duplicate, delayed, replayed or concurrent requests.
- Executor timeout, crash or ambiguous downstream outcome.
- Process crash, memory compromise or loss of in-memory state.
- Attempts to infer guarantees beyond the demonstrator's single-process model.

## Implemented mitigations and residual limitations

| Threat | Implemented mitigation | Residual limitation |
|---|---|---|
| Execute before approval | Execution gate requires `APPROVED` state | In-memory state; no durable transactional store |
| Use unapproved target/operation | Deterministic allowlist checked on proposal and again at execution | Local configuration, not centrally governed |
| Empty target/operation policy accidentally behaves as defaults | `None` selects defaults; explicitly empty sets remain empty and deny all | Configuration integrity/administration is not hardened |
| Change action after approval | Proposal and approved digests are compared with current action digest | SHA-256 is not a signed approval receipt; process memory compromise remains possible |
| Mutate caller-owned input | JSON snapshot is stored; returned approval objects are detached copies | Does not defend against arbitrary code execution inside the process |
| Execute an approved action after expiry | Expiry check transitions both `PENDING` and `APPROVED` approvals to `EXPIRED` | Unit test covers a controlled case; no distributed clock or persistence model |
| Concurrent duplicate execution | Process-local lock protects state check, claim and executor invocation | No distributed lock or exactly-once downstream guarantee |
| Executor failure/timeout | Terminal `FAILED` state; no automatic retry | No durable reconciliation, idempotency key or downstream outcome query |
| Wrong-role approval | Demo role check requires `change-approver` | Header is caller-supplied and spoofable; not authentication |
| Replay/second decision | Only `PENDING` can transition | No durable replay protection after process restart |
| Audit alteration | Hash-linked event records and chain verification | In-memory chain can be rewritten by a process-level attacker |
| Browser/API abuse | Local demonstration server and basic response headers | No production CSRF/session/auth controls; bind to localhost only |
| Multi-step information-flow abuse | Not implemented | No sequence-aware policy, resource classification or private-to-public transfer prevention |

## V4 adversarial verification

V4 adds tests for:

1. An action that was approved but has expired before execution.
2. An explicitly empty target allowlist.
3. An explicitly empty operation allowlist.

These tests cover specific code paths; they do not constitute a comprehensive adversarial assessment.

## Production hardening required

Before adapting this pattern to real systems, a separate production design would need, at minimum:

- Enterprise identity (OIDC/SAML or equivalent) and server-side authorisation.
- Secure session management, CSRF protections where applicable, TLS and deployment hardening.
- Durable transactional state and atomic conditional transitions.
- Distributed coordination and explicit idempotency/reconciliation semantics for downstream actions.
- Signed approval receipts or an equivalent trusted integrity mechanism with key management.
- Durable tamper-evident audit storage and monitored retention.
- Secrets management, rate limits, observability and incident response.
- Resource identity, data classification and sequence-aware policy where information-flow boundaries matter.
- Independent security review, threat-led testing and operational validation.

This list is a hardening direction, not a claim that these capabilities exist in this repository.

## Safe operating rule

Run locally for demonstration and research only. Do not expose the service to a public network, connect it to production credentials or use it to approve or execute real enterprise actions.
