# Enterprise Agent Safety Lab

A small, independently written reference implementation for studying **human oversight and controlled execution in autonomous enterprise-agent workflows**.

It demonstrates a synthetic change-management workflow in which an agent proposes an action, execution remains blocked while approval is pending, a human reviewer approves or rejects the exact proposed action, and the workflow can execute only after a valid approval.

> **Important scope and provenance**: This repository is a new, synthetic research demonstrator. It is not the source code of any employer or client system, is not a copy of a confidential implementation, and does not connect to SAP, ServiceNow, MuleSoft, or any real enterprise environment. All names, records, data, APIs and execution adapters in this repository are illustrative. The project is intended to showcase general engineering concepts and support reproducible experiments. Review your employer's IP, confidentiality and open-source policies before publishing any related descriptions of professional work.

## What it demonstrates

- Agent-proposed actions represented as immutable JSON payloads.
- An approval record bound to a SHA-256 digest of the proposed action.
- A pending state that blocks execution.
- Reviewer-role checks for approve/reject decisions (demo identity supplied through a request header; **not production authentication**).
- Atomic state transitions protected by a process lock.
- Rejection, expiry, replay prevention and duplicate execution protection.
- An append-only in-memory event trail with event hashes for tamper-evidence experiments (not durable or independently tamper-proof storage).
- A simple browser UI for submitting a synthetic change and approving/rejecting it.
- Unit and integration tests for important safety properties.

## Architecture

```mermaid
flowchart TD
    A[Demo agent / user] --> B[Workflow API]
    B --> C[Policy gate]
    C --> D[Approval record + action digest]
    D --> E[Human reviewer UI]
    E --> F{Decision}
    F -->|Approve| G[Approval state transition]
    F -->|Reject| H[Rejected / terminal]
    G --> I[Execution gate]
    I --> J[Synthetic enterprise adapter]
    J --> K[Execution result]
    B --> L[Audit event chain]
    E --> L
    I --> L
```

## Quick start

Requirements: Python 3.10+; no third-party packages required.

```bash
python -m src.server
```

Open <http://127.0.0.1:8080>. The browser UI lets you submit a synthetic change, inspect its pending approval, and approve or reject it. The demo reviewer identity is `demo-reviewer` with role `change-approver`.

For local API use:

```bash
# Create a pending action
curl -s -X POST http://127.0.0.1:8080/api/proposals \
  -H 'Content-Type: application/json' \
  -d '{"summary":"Update synthetic application configuration","target":"mock-change-system","operation":"update","parameters":{"change_id":"CHG-DEMO-001","risk":"medium"}}'

# Use the returned approval_id to approve (replace ID)
curl -s -X POST http://127.0.0.1:8080/api/approvals/APPROVAL_ID/decision \
  -H 'Content-Type: application/json' \
  -H 'X-Demo-Reviewer: demo-reviewer' \
  -H 'X-Demo-Role: change-approver' \
  -d '{"decision":"APPROVE","comment":"Reviewed synthetic change"}'

# Execute only after approval
curl -s -X POST http://127.0.0.1:8080/api/approvals/APPROVAL_ID/execute
```

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Safety properties and limitations

| Property | Demonstrator behaviour | Limitation |
|---|---|---|
| No execution while pending | Execution endpoint requires `APPROVED` | Single-process in-memory state |
| Action integrity | Approval binds to SHA-256 of canonical action JSON; execution rechecks digest | Does not provide a signed external approval receipt |
| Reviewer role | Decision endpoint checks demo role header | Header is spoofable; replace with enterprise SSO/OIDC and server-side authorisation |
| Single decision | Only `PENDING` can transition | Lock is process-local; distributed deployment needs transactional storage/compare-and-swap |
| Expiry | Approval expires after configured TTL | No escalation workflow |
| Replay prevention | Terminal decisions and completed executions cannot be repeated | Persistent idempotency store required in production |
| Audit | Hash-linked events | In-memory; an attacker with process access can rewrite it |
| Execution | Synthetic adapter only | No real enterprise side effects or connectors |

This is a teaching and research prototype, **not production-ready security software**.

## Research directions

1. Does binding an approval to an immutable action reduce post-approval action substitution?
2. How do expiry, rejection and replay controls affect task completion and latency?
3. Can audit evidence support reliable reconstruction of agent intent, human decision and executed action?
4. How do concurrent decisions and retries affect exactly-once or at-most-once execution claims?
5. How should an agent behave when approval is pending, rejected, expired or unavailable?

See [research protocol](docs/RESEARCH_PROTOCOL.md), [threat model](docs/THREAT_MODEL.md), and [control mapping](docs/CONTROL_MAPPING.md).

## Repository structure

```text
src/       Standard-library workflow service and state model
web/       Browser demonstration UI
 tests/    Automated safety-property tests
docs/      Architecture, threat model, protocol and controls
```

## License

MIT for the original materials in this repository. See [LICENSE](LICENSE). Third-party dependencies: none.
