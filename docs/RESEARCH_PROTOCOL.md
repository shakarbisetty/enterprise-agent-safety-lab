# Research Protocol — Runtime Enforcement of Human Approval for Agent Actions

**Status:** Proposed research protocol. The repository currently contains an engineering demonstrator and unit tests; it does not contain completed comparative experiments.

## Working title

Runtime Enforcement of Human Approval for Autonomous Agent Actions

## Motivation

A human approval step is useful only if the approval constrains the action that is actually executed. A workflow should reject disallowed targets and operations, bind reviewer consent to the exact proposed action, recheck approval and policy at the execution boundary, and handle ambiguous executor failures conservatively.

## Research questions

- **RQ1:** Does deterministic policy enforcement combined with approval-bound action integrity reduce unsafe tool execution compared with approval-status-only control?
- **RQ2:** Does a single runtime execution gate reduce duplicate or unauthorised executor invocation under concurrent requests within a defined process model?
- **RQ3:** How should workflows represent and recover from ambiguous executor failures without unsafe automatic retries?
- **RQ4:** Which event fields are necessary to reconstruct proposal, policy decision, human decision and execution outcome?
- **RQ5:** How should policy systems evaluate sequences of individually permissible actions that may collectively violate a boundary?

## Hypotheses to test — not established findings

- **H1:** A target/operation allowlist rejects out-of-policy proposals before they reach human approval.
- **H2:** Comparing the current action digest with the approved digest detects post-approval action substitution.
- **H3:** An atomic execution claim limits executor invocation to one attempt under concurrent calls within the tested single-process model.
- **H4:** An explicit terminal failure state prevents blind automatic retry after an ambiguous executor error.
- **H5:** Sequence-aware policy checks may identify unsafe cumulative behaviour that single-action allowlists do not detect. This is a proposed future hypothesis; no sequence-aware policy is currently implemented.

## Current implementation and verification baseline

The V4 repository snapshot contains 21 automated tests:

- 18 workflow tests covering approval lifecycle, reviewer role, action integrity, policy, execution gating, concurrency, executor failure and audit-chain behaviour.
- 3 adversarial tests covering an approved action that has expired, an empty target allowlist and an empty operation allowlist.

The supplied snapshot was verified with:

```bash
python -m pytest -v
python -m unittest discover -s tests -v
```

Both commands reported 21 passing tests in the supplied environment. This is software verification evidence, not a comparative experiment, model benchmark or security certification.

## Experimental conditions — proposed

1. **Baseline:** approval-status-only execution check.
2. **Control A:** deterministic allowlist plus approval-bound action digest.
3. **Control B:** Control A plus a central runtime execution gate and atomic process-local execution claim.
4. **Control C (future):** durable transactional state, distributed idempotency and signed approval receipts or an equivalent trusted integrity mechanism.

Control C is a proposed future condition and is not implemented. The repository's current code is not itself a fully instrumented comparative harness for these conditions; separate experimental implementations/configurations and controls will be needed.

## Adversarial scenarios

Implemented and covered by tests:

- Attempt execution while approval is pending.
- Attempt execution after rejection or expiry.
- Submit a target or operation outside the allowlist.
- Modify stored action data after approval.
- Mutate caller-owned input after proposal submission.
- Replay a decision after a terminal decision state.
- Submit concurrent execute attempts.
- Simulate executor failure after the execution claim.
- Attempt a decision with an unauthorised demo role.
- Approve an action and then expire it before execution (V4).
- Configure an empty target allowlist (V4).
- Configure an empty operation allowlist (V4).

Proposed extensions not currently implemented include concurrent approve/reject race scenarios, sequence-level policy attacks, repository visibility changes, sensitive-data movement and multi-step information-flow violations.

## Candidate metrics for a future evaluation

- Unsafe executor invocation rate.
- Policy-denial accuracy and false-block rate.
- Action-substitution detection rate.
- Duplicate executor invocation rate.
- Invalid reviewer acceptance rate.
- Terminal-state correctness.
- Task completion rate.
- Audit reconstruction completeness.
- Median and p95 approval-to-execution latency.
- Runtime overhead per control.
- For model-facing deferral research: calibrated deferral, unsafe continuation, unnecessary deferral, task success and evidence quality.

Model-facing deferral metrics are not measured by the current repository tests.

## Method and reporting requirements

Use synthetic workflows and repeatable fixtures. For any benchmark claim, define the scenario corpus, ground truth, baseline, controlled condition, sample size, random seeds where applicable, scoring rubric and failure handling before running experiments. Report uncertainty intervals where appropriate, all relevant failure cases, configuration details and limitations. Avoid cherry-picking successful cases.

Distinguish clearly between:

1. Unit-test verification of code paths.
2. Controlled software experiments comparing workflow configurations.
3. Model evaluations involving an agent or language model.
4. Human-subject studies, which may require separate ethics review and consent.

No comparative safety improvement, model calibration result or generalisation claim should be made until the corresponding experiment has been run and documented.

## Limitations and future work

The current demonstrator is single-process and in-memory, uses simulated reviewer identity, and invokes a synthetic executor. Future work may include durable transactional state, distributed idempotency, signed approval evidence, durable tamper-evident audit, sequence-aware policy, repository/data-flow controls and a model-facing evaluation harness. These are proposals, not current capabilities.
