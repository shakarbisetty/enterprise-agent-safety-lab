# Test Inventory — V4 (21 Tests)

This inventory lists the test methods in the supplied V4 repository snapshot. It is a map of the current automated checks, not a claim of exhaustive test coverage.

## Workflow tests (18)

1. `test_pending_action_cannot_execute` — A pending approval cannot cross the execution gate.
2. `test_wrong_role_cannot_decide` — A reviewer without the required demo role cannot decide.
3. `test_rejection_blocks_execution` — A rejected proposal cannot execute.
4. `test_approval_allows_one_execution` — A valid approval permits the intended single execution.
5. `test_second_decision_is_rejected` — A second decision on a terminal decision state is rejected.
6. `test_expired_approval_cannot_execute` — An expired approval cannot execute.
7. `test_external_mutation_of_input_does_not_change_stored_action` — Caller-side mutation does not alter the stored action.
8. `test_internal_post_approval_mutation_is_detected` — Post-approval mutation of the stored action is detected.
9. `test_policy_denies_unallowlisted_target` — An unallowlisted target is denied.
10. `test_policy_denies_unallowlisted_operation` — An unallowlisted operation is denied.
11. `test_non_json_nan_is_rejected` — Non-standard JSON `NaN` input is rejected.
12. `test_executor_is_not_called_before_approval` — The executor is not invoked before approval.
13. `test_executor_called_once_after_approval` — The executor is invoked once after valid approval.
14. `test_concurrent_execute_claims_only_once` — Concurrent execution attempts produce only one executor invocation within the process model.
15. `test_executor_failure_is_terminal_and_not_auto_retried` — Executor failure is terminal; no automatic retry occurs.
16. `test_audit_chain_verifies` — The hash-linked audit chain verifies.
17. `test_audit_tampering_is_detected` — Tampering with audit events is detected.
18. `test_action_digest_is_stable_for_key_order` — Canonical action digest is stable across JSON key order.

## V4 adversarial tests (3)

19. `test_approved_but_expired_action_cannot_execute` — An approved action whose expiry has elapsed is blocked at execution.
20. `test_empty_target_allowlist_denies_every_target` — An explicitly empty target allowlist denies every target.
21. `test_empty_operation_allowlist_denies_every_operation` — An explicitly empty operation allowlist denies every operation.

## Run the suite

```bash
python -m pytest -v
```

Equivalent standard-library discovery:

```bash
python -m unittest discover -s tests -v
```

The supplied V4 snapshot reports 21 passing tests with both commands. Test results apply to the included code and assertions in the tested environment. They are not a security certification, statistical benchmark, proof of general safety or evidence of model calibration.
