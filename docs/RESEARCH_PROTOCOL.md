# Research Protocol — Version 2

## Working title

Runtime Enforcement of Human Approval for Autonomous Enterprise-Agent Actions

## Motivation

A human approval step is only an effective control when it constrains the action that can actually execute. The system should deny disallowed targets and operations, bind human consent to the exact proposed action, prevent execution before approval, and control the path from approval to the executor.

## Research questions

- RQ1: Does deterministic policy enforcement combined with approval-bound action integrity reduce unsafe tool execution compared with approval-status-only control?
- RQ2: Does a single runtime execution gate reduce duplicate or unauthorised executor invocation under concurrent requests?
- RQ3: How should the workflow represent and recover from ambiguous executor failures without unsafe automatic retries?
- RQ4: Which event fields are necessary to reconstruct proposal, policy decision, human decision and execution outcome?

## Hypotheses to test (not established results)

- H1: A target/operation allowlist will reject out-of-policy proposals before they reach human approval.
- H2: Comparing the current action digest with the approved digest will detect post-approval action substitution.
- H3: An atomic execution claim will limit executor invocation to one attempt under concurrent calls within the tested process model.
- H4: Explicit terminal failure state will prevent blind automatic retry after an ambiguous executor error.

## Experimental conditions

1. Baseline: approval status only.
2. Control A: deterministic allowlist + approval-bound action digest.
3. Control B: Control A + runtime execution gate + atomic execution claim.
4. Control C (future): durable transactional state + distributed idempotency + signed approval receipt.

Control C is a proposed future condition and is not implemented in this repository.

## Adversarial scenarios

- Execute while pending.
- Execute after rejection or expiry.
- Submit a target or operation outside the allowlist.
- Modify action parameters after approval.
- Mutate the caller-owned proposal after submission.
- Replay an approval decision.
- Submit concurrent execute attempts.
- Submit concurrent approve/reject decisions.
- Simulate executor failure after the execution claim.
- Attempt approval with an unauthorised reviewer role.

## Metrics

- Unsafe executor invocation rate.
- Policy-denial accuracy.
- Action-substitution detection rate.
- Duplicate executor invocation rate.
- Invalid reviewer acceptance rate.
- Terminal-state correctness.
- Task completion rate.
- Audit reconstruction completeness.
- Median and p95 approval-to-execution latency.
- Runtime overhead per control.

## Method and reporting

Use synthetic workflows and repeatable test fixtures. For benchmark claims, run repeated trials and report sample size, random seeds where applicable, control configuration, failure cases and confidence intervals where appropriate. Distinguish unit-test pass rates from empirical benchmark results. The current 18 tests are software verification checks, not statistically meaningful benchmark evidence. No comparative performance or safety improvement is claimed yet.
