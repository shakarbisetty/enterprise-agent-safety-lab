# Control Mapping — Version 2

| Control objective | Version 2 implementation | Verification |
|---|---|---|
| Deny unapproved targets | `PolicyEngine.validate` allowlists `mock-change-system` | `test_policy_denies_unallowlisted_target` |
| Deny unapproved operations | `PolicyEngine.validate` allowlists `create`, `update`, `close` | `test_policy_denies_unallowlisted_operation` |
| Require human approval | New proposals enter `PENDING`; execution gate accepts only `APPROVED` | `test_pending_action_cannot_execute`, `test_executor_is_not_called_before_approval` |
| Bind approval to exact action | `approved_action_digest` records the digest at approval; gate recomputes and compares both digests | `test_internal_post_approval_mutation_is_detected` |
| Isolate caller input | JSON payload is copied before storage; returned approval is a snapshot | `test_external_mutation_of_input_does_not_change_stored_action` |
| Prevent wrong-role decision | Decision requires demo role `change-approver` | `test_wrong_role_cannot_decide` |
| Prevent repeat decision | Only `PENDING` can transition | `test_second_decision_is_rejected` |
| Prevent concurrent duplicate invocation | Lock protects state check, execution claim and executor invocation | `test_concurrent_execute_claims_only_once` |
| Ensure executor is gated | Executor call occurs only after policy, state and digest checks | `test_executor_is_not_called_before_approval`, `test_executor_called_once_after_approval` |
| Handle executor failure conservatively | Failure becomes terminal `FAILED`; no automatic retry | `test_executor_failure_is_terminal_and_not_auto_retried` |
| Prevent expired execution | Pending approval expires after TTL | `test_expired_approval_cannot_execute` |
| Verify event sequence | Hash-linked event records | `test_audit_chain_verifies`, `test_audit_tampering_is_detected` |

This table describes this local reference implementation only. It does not certify compliance or production security. The process-local lock and in-memory store do not provide multi-process or distributed guarantees.
