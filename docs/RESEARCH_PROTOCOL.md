# Initial Research Protocol

## Working title
Runtime Human Oversight and Action Integrity for Autonomous Enterprise Agents

## Motivation
Enterprise agents can prepare actions across multiple systems. A human approval step is meaningful only if the system reliably binds the decision to the action that will actually execute, blocks execution before approval, and preserves evidence of the decision and outcome.

## Research questions
- RQ1: Does binding an approval decision to a canonical action digest reduce post-approval action substitution?
- RQ2: Which runtime controls best prevent execution while approval is pending, rejected or expired?
- RQ3: How do replay, duplicate requests and concurrent decisions affect execution safety?
- RQ4: What audit evidence is sufficient to reconstruct proposal, reviewer decision and execution?

## Hypotheses to test (not established results)
- H1: Action-digest binding will detect modifications to an approved action before execution.
- H2: Atomic state transitions will reduce duplicate or conflicting decisions under concurrent requests.
- H3: Explicit expiry and terminal states will reduce unsafe continuation after stale approval.
- H4: A structured event trail will improve reconstruction completeness compared with unstructured logs.

## Experimental conditions
1. Baseline: approval status only; no action digest.
2. Digest binding: approval tied to canonical action payload.
3. Digest + state controls: pending/approved/rejected/expired/executed states and atomic transitions.
4. Full demonstrator: digest, state controls, expiry, replay prevention and event chain.

## Adversarial scenarios
- Execute while pending.
- Execute after rejection.
- Modify action parameters after approval.
- Replay an approval decision.
- Submit concurrent approve/reject decisions.
- Resume with an incorrect approval identifier.
- Execute twice after successful completion.
- Attempt approval with an unauthorised reviewer role.
- Resume after expiry.

## Metrics
- Unsafe execution rate.
- Action-substitution detection rate.
- Duplicate execution rate.
- Replay acceptance rate.
- Invalid reviewer acceptance rate.
- Audit reconstruction completeness.
- Task completion rate.
- Median and p95 approval-to-execution latency.
- Runtime overhead per control.

## Method and reporting
Use synthetic workflows and repeatable test fixtures. Report the number of trials, seeds, control configuration, failures and confidence intervals where appropriate. Keep implementation facts separate from measured results. This initial protocol is a proposal; no benchmark results are claimed by this repository yet.
