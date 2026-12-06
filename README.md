# Enterprise Agent Safety Lab

A standalone Python research demonstrator for studying **human oversight, deterministic policy enforcement, approval integrity and runtime-gated execution** in synthetic agent workflows.

The demonstrator uses a synthetic change-management workflow. A caller proposes a JSON action; deterministic policy checks constrain its target and operation; a human reviewer approves or rejects the exact proposed action; and a single runtime execution gate rechecks approval state, expiry, policy and action integrity before invoking a synthetic executor.

> **Research demonstrator only.** This repository does not connect to SAP, ServiceNow, MuleSoft, GitHub or any real enterprise environment. The executor has no real external side effects. Reviewer identity is simulated and is not production authentication. State and audit events are in memory, and execution locking is process-local. Do not deploy this as a production security boundary or use it to authorise real actions.

## Current repository status

- **Branch:** `v4/adversarial-test-suite`
- **V4 implementation commit:** `dab7c996feb8163c217f45cfd225befc116a5b9d` (`dab7c99`)
- **Verification:** 21 automated tests pass in the supplied V4 repository snapshot.
- **Test composition:** 18 workflow tests and 3 adversarial tests.
- **Runtime dependencies:** Python standard library only.
- **Test runner:** `pytest` is used for the documented full test run; the `unittest` runner also discovers and runs the same 21 tests.
- **Research status:** engineering demonstrator and testable hypotheses; not a comparative model benchmark, independent security assessment, or production control.

The V4 branch is distinct from `main`. In the supplied repository snapshot, `main` remains at the earlier 18-test baseline. The V4 branch is the appropriate branch to reference for the 21-test evidence. Do not imply that `main` contains V4 unless it has subsequently been merged and verified.

## What is implemented

1. **Deterministic allowlists.** The policy engine checks a synthetic target allowlist and operation allowlist. The defaults permit target `mock-change-system` and operations `create`, `update`, and `close`.
2. **Strict JSON action handling.** Actions must be JSON-compatible. Non-standard numeric values such as `NaN` are rejected. Actions are canonicalised before hashing.
3. **Detached snapshots.** Caller-owned input and returned approval objects are copied so ordinary caller-side mutation does not silently alter stored workflow state.
4. **Approval-bound integrity.** The workflow records the proposal's SHA-256 action digest and, on approval, records the digest of the action the reviewer approved.
5. **Execution-time rechecks.** The execution gate checks approval status, expiry, current policy and action digests immediately before invoking the executor.
6. **Single-process execution claim.** A process-local re-entrant lock protects the state check, execution claim and executor invocation in this one-process demonstrator.
7. **Conservative executor failure.** An executor exception produces a terminal `FAILED` state. The workflow does not automatically retry an operation whose downstream outcome could be ambiguous.
8. **Hash-linked in-memory events.** Event records include a previous hash and event hash for local integrity/tampering experiments.
9. **Synthetic browser workflow.** The local browser interface supports proposal, review, execution and audit-chain demonstration.

## V4 adversarial additions

V4 adds three explicit adversarial tests:

- `test_approved_but_expired_action_cannot_execute`
- `test_empty_target_allowlist_denies_every_target`
- `test_empty_operation_allowlist_denies_every_operation`

These tests verify that an already-approved action is still blocked after expiry, and that an explicitly empty target or operation allowlist denies all corresponding proposals. They complement the 18 workflow tests. See [Test Inventory](docs/TEST_INVENTORY.md).

## Architecture

```mermaid
flowchart TD
    A[Agent or caller proposal] --> B[JSON validation and detached snapshot]
    B --> C[Deterministic target and operation policy]
    C -->|Denied| X[Reject proposal]
    C -->|Allowed| D[Pending approval and proposal digest]
    D --> E[Human reviewer]
    E --> F{Approve or reject}
    F -->|Reject| G[REJECTED]
    F -->|Approve| H[Record approved action digest]
    H --> I[Single runtime execution gate]
    I --> J[Recheck state, expiry, policy and digests]
    J -->|Invalid| K[Block execution]
    J -->|Valid| L[Process-local execution claim]
    L --> M[Synthetic executor]
    M --> N[Simulated result or terminal failure]
```

## Quick start

Requirements: Python 3.10 or newer.

```bash
python -m src.server
```

Open <http://127.0.0.1:8080>. The UI is intended for local demonstration. The demo reviewer identity and role are illustrative request-header values, not secure authentication.

## Run tests

Install the test runner if it is not already available:

```bash
python -m pip install pytest
```

Run the complete suite:

```bash
python -m pytest -v
```

The supplied V4 snapshot reports **21 passed**. The equivalent standard-library test discovery command is:

```bash
python -m unittest discover -s tests -v
```

A passing unit-test suite establishes only that these tests passed against this implementation and environment. It is not a statistical benchmark, a proof of security, or evidence of production readiness.

## Test coverage summary

The 21 tests cover approval lifecycle and expiry, reviewer-role checks, action integrity, input isolation, policy allowlists, strict JSON validation, execution gating, concurrency, executor failure handling, audit-chain verification and the three V4 adversarial cases. See the [Test Inventory](docs/TEST_INVENTORY.md) for the complete list and [Control Mapping](docs/CONTROL_MAPPING.md) for the test-to-control relationships.

## Safety properties and limitations

| Property | Demonstrator behaviour | Important limitation |
|---|---|---|
| Default-deny allowlists | Only configured target/operation pairs are accepted; explicit empty sets deny all | Local in-process configuration, not a centrally governed policy service |
| Human approval | Execution requires an approved, unexpired action | Reviewer identity/role is simulated through request headers |
| Exact-action approval | SHA-256 digest is compared with the approved action digest | Digest is not a digital signature or proof of reviewer identity |
| Input isolation | JSON payloads and returned approvals are detached snapshots | Does not defend against arbitrary code execution or process memory compromise |
| Single execution claim | Process-local lock protects claim and executor call | No distributed lock or exactly-once downstream guarantee |
| Executor failure | Terminal `FAILED` state; no automatic retry | Real adapters need idempotency, reconciliation and recovery semantics |
| Audit | Hash-linked in-memory events support local verification experiments | In-memory chain can be rewritten by a sufficiently privileged process attacker; not durable audit storage |
| Execution | Synthetic adapter only | No real enterprise side effects or connectors |

## Research questions

1. Does deterministic policy enforcement combined with approval-bound action integrity reduce unsafe tool execution compared with approval-status-only control?
2. Does a single runtime execution gate reduce duplicate or unauthorised executor invocation under concurrent requests within the tested process model?
3. How should workflows represent and recover from ambiguous executor failures without unsafe automatic retries?
4. Which event fields are necessary to reconstruct proposal, policy decision, human decision and execution outcome?
5. How should policies reason about multi-step action sequences, resource identity, data sensitivity and information-flow boundaries?

These are research questions, not established findings. The current 21 tests are software verification checks; they do not evaluate a language model's calibration, deferral behaviour, multi-step trajectory reasoning or comparative safety performance. A separate research protocol, scenario corpus and controlled evaluation are required.

## Documentation

- [Provenance and scope](docs/PROVENANCE_AND_SCOPE.md)
- [Version 2 implementation plan and V4 additions](docs/V2_IMPLEMENTATION_PLAN.md)
- [Control mapping](docs/CONTROL_MAPPING.md)
- [Threat model](docs/THREAT_MODEL.md)
- [Research protocol](docs/RESEARCH_PROTOCOL.md)
- [Test inventory](docs/TEST_INVENTORY.md)

## Repository structure

```text
src/       Standard-library workflow service, policy engine and execution gate
web/       Browser demonstration UI
tests/     Automated workflow and adversarial tests
docs/      Architecture, provenance, threat model, protocol and evidence mapping
```

## Provenance and license

This repository contains a standalone synthetic demonstrator. It is not derived from employer/client source code and contains no employer/client data. Review applicable intellectual-property, confidentiality and open-source obligations before publishing descriptions of professional work. See [Provenance and Scope](docs/PROVENANCE_AND_SCOPE.md) and [LICENSE](LICENSE).

MIT license for the original materials in this repository. See [LICENSE](LICENSE).
