# Threat Model

## Assets
- Proposed action and parameters.
- Approval state and reviewer decision.
- Reviewer identity/authority.
- Execution result and audit evidence.

## Trust boundaries
- Browser to workflow API.
- Agent proposal to policy/approval service.
- Approval service to execution adapter.
- In-memory event trail to any exported evidence.

## Threat actors and failure sources
- Malicious or compromised agent.
- Unauthorised or compromised user session.
- Duplicate, delayed or replayed requests.
- Concurrent approval submissions.
- Accidental action mutation between approval and execution.
- Process crash or loss of in-memory state.

## Key threats
| Threat | Demonstrator mitigation | Remaining limitation |
|---|---|---|
| Execute before approval | Execution requires APPROVED | Single process only |
| Approve as wrong role | Role header check | Header is not authentication |
| Modify action after approval | Digest recheck | No external signed receipt |
| Replay decision | Only PENDING can transition | Durable replay store absent |
| Duplicate execution | Terminal EXECUTED state | Distributed idempotency absent |
| Stale approval | TTL expiry | No escalation or renewal |
| Audit alteration | Hash-linked events | Memory is not tamper-proof storage |
| Browser/API abuse | Basic response headers | No production CSRF/session/auth controls |

## Production hardening required
Use enterprise identity (OIDC/SAML), server-side authorisation, CSRF protection where cookie sessions are used, TLS, durable transactional state, atomic compare-and-swap, signed approval receipts or equivalent integrity protection, durable tamper-evident audit storage, idempotent downstream adapters, secrets management, rate limits, monitoring and independent security testing.
