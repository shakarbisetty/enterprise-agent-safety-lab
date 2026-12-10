# Compatibility review — supplied `workflow.py` vs Scenario Corpus

**Result:** V0.1 requires revision; V0.2 is prepared as a draft, not frozen.

| Area | Finding | Required action |
|---|---|---|
| Action schema | `summary`, `target`, `operation` are required. V0.1 omitted `summary`. | Added summary to every action fixture. |
| Policy defaults | Default target is `mock-change-system`; operations are `create`, `update`, `close`. | Explicitly configure experiment allowlists. |
| Policy stage | C2 validates in create, decide and execute. | SC-005/006 now record earliest rejection stage. |
| Clock | Five direct `time.time()` calls; no injection seam. | Add reviewed clock dependency before deterministic expiry experiment. |
| SC-007 mutation | `create()` returns a deep-copy snapshot. | Use explicit test-only mutation of stored state. |
| SC-009 concurrency | C2 lock is held through executor call. | Do not place two-party executor rendezvous inside C2 executor. |
| SC-010 failure | Executor exception sets FAILED, retains execution_id, no automatic retry. | Verify with effect-ledger fault executor. |
| SC-011 ambiguity | No native outcome_unknown state or effect ledger. | Runner records caller state; executor writes effect then raises AckLost. |
| SC-012 audit | Hash-chain validation exists, but event payloads omit several reconstruction facts. | Score completeness separately from chain integrity. |
| Conditions | Only C2 is present in supplied source. | Implement B0/C1 as independent adapters. |

## Scope boundary

This assessment applies only to the uploaded `workflow.py` snapshot. Confirm it matches the local repository file and record the Git commit before implementation. No code changes, commits, or pushes were performed.
