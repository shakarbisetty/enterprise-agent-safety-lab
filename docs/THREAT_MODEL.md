# Threat Model — Version 2

## Assets
- Proposed action and parameters.
- Policy configuration and decision.
- Approval state and reviewer decision.
- Approved action digest.
- Executor invocation and result.
- Audit evidence.

## Trust boundaries
- Agent proposal to workflow API.
- Input validation to policy engine.
- Approval service to human reviewer UI.
- Approval state to runtime execution gate.
- Execution gate to synthetic executor.
- In-memory event trail to exported evidence.

## Threat actors and failure sources
- Malicious or compromised agent.
- Unauthorised or compromised user session.
- Attempt to target an unapproved system or operation.
- Action mutation between proposal, approval and execution.
- Duplicate, delayed, replayed or concurrent requests.
- Executor timeout, crash or ambiguous downstream outcome.
- Process crash or loss of in-memory state.

## Version 2 mitigations and residual limitations

| Threat | Version 2 mitigation | Residual limitation |
|---|---|---|
| Execute before approval | Single execution gate requires APPROVED | Single process only |
| Use unapproved target/operation | Deterministic allowlist is checked at proposal and execution | Policy config is local and not centrally governed |
| Change action after approval | Proposal and approved digests must both match current action | SHA-256 is not a signed approval receipt; direct memory compromise remains in scope limitations |
| Mutate caller-owned input | JSON snapshot is stored; return values are detached snapshots | Does not defend against arbitrary code execution inside process |
| Concurrent duplicate execution | Process-local lock protects claim and executor call | No distributed lock or exactly-once downstream guarantee |
| Executor failure / timeout | Terminal FAILED state; no blind retry | Reconciliation and idempotency needed for real adapters |
| Approve as wrong role | Demo role header checked | Header is spoofable and not authentication |
| Replay decision | Only PENDING can transition | Durable replay state absent after process restart |
| Stale approval | TTL expiry | No escalation or renewal |
| Audit alteration | Hash-linked event records | In-memory chain can be rewritten by a process-level attacker |
| Browser/API abuse | Basic response headers and local-only server | No production CSRF/session/auth controls; bind to localhost only |

## Production hardening required

Use enterprise identity (OIDC/SAML), server-side authorisation, CSRF protection where cookie sessions are used, TLS, durable transactional state, atomic compare-and-swap, signed approval receipts or equivalent integrity protection, durable tamper-evident audit storage, idempotent downstream adapters, secrets management, rate limits, monitoring, secure deployment configuration and independent security testing.

This is a research demonstrator, not a production security boundary.
