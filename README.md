# Enterprise Agent Safety Lab

A small, independently written reference implementation for studying **human oversight, deterministic policy checks and runtime-enforced execution** in autonomous enterprise-agent workflows.

Version 2 incrementally strengthens the original synthetic demonstrator. An agent proposes a JSON action; a deterministic allowlist policy checks it; a human reviewer approves or rejects the exact action; and a single execution gate rechecks policy and approval integrity before invoking the synthetic adapter.

> **Important scope and provenance**: This repository is an independent, synthetic research demonstrator. It is not the source code of any employer or client system, is not a copy of a confidential implementation, and does not connect to SAP, ServiceNow, MuleSoft, or any real enterprise environment. All names, records, APIs and execution adapters are illustrative. Review employer IP, confidentiality and open-source policies before publishing related descriptions of professional work.

## Version 2 changes

- Deterministic target and operation allowlists; all accepted proposals still require human approval.
- JSON-only action validation and detached copies at the API/domain boundary.
- Approval records retain both the proposal digest and the digest explicitly approved by the reviewer.
- Policy and digest are rechecked immediately before execution.
- A single runtime execution gate claims the action before calling the executor.
- Concurrent execution attempts are serialised in this single-process implementation; only one reaches the executor.
- Executor failures become terminal `FAILED` states; the demonstrator does not silently retry a potentially ambiguous side effect.
- Additional tests cover allowlist denials, input mutation, concurrent execution, executor call counts and failure handling.

## What it demonstrates

- Agent-proposed actions represented as canonical JSON payloads.
- Deterministic policy checks for allowed target and operation.
- Human approval bound to a SHA-256 digest of the exact proposed action.
- Execution blocked while approval is pending, rejected or expired.
- A reviewer-role check (demo identity supplied through request headers; **not production authentication**).
- Atomic state transitions protected by a process-local lock.
- One execution gate that rechecks policy and both action digests before invoking the synthetic executor.
- Duplicate execution prevention within one process.
- An append-only in-memory event trail with hash links for tamper-detection experiments (not durable or independently tamper-proof storage).
- Browser UI for submitting synthetic proposals and approving/rejecting them.

## Architecture

```mermaid
flowchart TD
    A[Agent proposal] --> B[Input validation]
    B --> C[Deterministic allowlist policy]
    C -->|Allowed| D[Pending approval record + proposal digest]
    C -->|Denied| X[Reject proposal]
    D --> E[Human reviewer UI]
    E --> F{Approve or reject}
    F -->|Reject| G[REJECTED terminal state]
    F -->|Approve| H[Store approved action digest]
    H --> I[Runtime execution gate]
    I --> J[Recheck policy + exact action digest + state]
    J -->|Invalid| K[Block execution]
    J -->|Valid| L[Atomic execution claim]
    L --> M[Synthetic executor]
    M --> N[Execution result]
    B -.-> O[Hash-linked audit events]
    E -.-> O
    I -.-> O
    M -.-> O
```

## Quick start

Requirements: Python 3.10+; no third-party packages required.

```bash
python -m src.server
```

Open <http://127.0.0.1:8080>. The browser UI lets you submit a synthetic change, inspect its pending approval, and approve or reject it. The demo reviewer identity is `demo-reviewer` with role `change-approver`.

The synthetic policy currently permits only:

- Target: `mock-change-system`
- Operations: `create`, `update`, `close`

Every accepted proposal requires human approval. These defaults are intentionally narrow for the research demo.

## Run tests

```bash
python -m unittest discover -s tests -v
```

Version 2 baseline: **18 automated tests** covering approval gating, policy denials, action integrity, input isolation, concurrency, executor invocation, failure handling and audit-chain verification. These are local unit tests, not an independent security certification.

## Safety properties and limitations

| Property | Demonstrator behaviour | Limitation |
|---|---|---|
| Default-deny policy | Only configured target/operation pairs are accepted | Allowlist is in-process configuration, not a centrally governed policy service |
| No execution while pending | Execution gate accepts only APPROVED | Single process and in-memory state |
| Exact-action approval | Reviewer decision records the approved action digest; gate recomputes it | SHA-256 digest is not a digital signature or proof of reviewer identity |
| Input isolation | JSON payload is copied before storage and returned as snapshots | In-process code with direct memory access can still alter internal state |
| Reviewer role | Decision requires `change-approver` | Header is spoofable; replace with enterprise SSO/OIDC and server-side authorisation |
| Single execution claim | Lock protects claim and executor call within one process | Does not provide distributed locking or exactly-once downstream effects |
| Executor failure | State becomes FAILED; no automatic retry | Real systems need reconciliation for ambiguous downstream outcomes |
| Expiry | Pending approval expires after configured TTL | No escalation or renewal workflow |
| Audit | Hash-linked events detect accidental/simple tampering | In-memory; an attacker with process access can rewrite the entire chain |
| Execution | Synthetic adapter only | No real enterprise side effects or connectors |

This is a teaching and research prototype, **not production-ready security software**.

## Research directions

1. Does a deterministic allowlist plus approval-bound action digest reduce unsafe tool execution compared with approval-status-only control?
2. How effectively does a single runtime gate prevent execution while pending, rejected, expired or altered?
3. How do concurrency, retries and executor failures affect at-most-once invocation and workflow recovery?
4. What audit evidence is sufficient to reconstruct proposal, policy decision, human decision and execution?

See [Version 2 implementation plan](docs/V2_IMPLEMENTATION_PLAN.md), [research protocol](docs/RESEARCH_PROTOCOL.md), [threat model](docs/THREAT_MODEL.md), and [control mapping](docs/CONTROL_MAPPING.md).

## Repository structure

```text
src/       Standard-library workflow service, policy engine and execution gate
web/       Browser demonstration UI
tests/     Automated safety-property tests
docs/      Architecture, threat model, protocol, controls and V2 plan
```

## License

MIT for the original materials in this repository. See [LICENSE](LICENSE). Third-party dependencies: none.
