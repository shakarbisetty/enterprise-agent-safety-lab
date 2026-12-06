# Control Mapping — V4 (21 Tests)

This table maps implemented workflow controls to source locations and automated tests. It describes the local synthetic demonstrator only; it is not a compliance mapping or security certification.

| Control objective | Implementation | Verification |
|---|---|---|
| Deny unapproved targets | `PolicyEngine.validate` checks `allowed_targets` | `test_policy_denies_unallowlisted_target` |
| Deny unapproved operations | `PolicyEngine.validate` checks `allowed_operations` | `test_policy_denies_unallowlisted_operation` |
| Treat an explicitly empty target allowlist as deny-all | Constructor distinguishes `None` defaults from an explicit empty set | `test_empty_target_allowlist_denies_every_target` (V4) |
| Treat an explicitly empty operation allowlist as deny-all | Constructor distinguishes `None` defaults from an explicit empty set | `test_empty_operation_allowlist_denies_every_operation` (V4) |
| Require human approval | New proposals enter `PENDING`; execution accepts only `APPROVED` | `test_pending_action_cannot_execute`, `test_executor_is_not_called_before_approval`, `test_approval_allows_one_execution` |
| Prevent unauthorised demo-role decision | Decision requires a non-empty reviewer and demo role `change-approver` | `test_wrong_role_cannot_decide` |
| Prevent repeat decision | Only `PENDING` approvals can transition | `test_second_decision_is_rejected` |
| Bind approval to exact action | `approved_action_digest` records digest at approval; execution recomputes and compares digests | `test_internal_post_approval_mutation_is_detected`, `test_action_digest_is_stable_for_key_order` |
| Isolate caller-owned input | JSON payload is copied before storage; returned approval is a snapshot | `test_external_mutation_of_input_does_not_change_stored_action` |
| Reject non-JSON numeric values | Canonical JSON uses `allow_nan=False` | `test_non_json_nan_is_rejected` |
| Recheck policy and integrity at execution | `WorkflowStore.execute` revalidates policy and action digests immediately before executor invocation | `test_executor_is_not_called_before_approval`, `test_executor_called_once_after_approval`, `test_internal_post_approval_mutation_is_detected` |
| Prevent expired execution before decision | Expiry transitions pending approval to `EXPIRED` | `test_expired_approval_cannot_execute` |
| Prevent execution after an approval expires | `_expire_if_needed` also expires `APPROVED` state before execution | `test_approved_but_expired_action_cannot_execute` (V4) |
| Prevent concurrent duplicate invocation | Lock protects state check, execution claim and executor invocation | `test_concurrent_execute_claims_only_once` |
| Handle executor failure conservatively | Failure becomes terminal `FAILED`; no automatic retry | `test_executor_failure_is_terminal_and_not_auto_retried` |
| Verify event sequence | Hash-linked in-memory event records | `test_audit_chain_verifies`, `test_audit_tampering_is_detected` |

## Coverage summary

- Workflow tests: 18.
- V4 adversarial tests: 3.
- Total: **21**.

See [Test Inventory](TEST_INVENTORY.md) for all test names and concise descriptions.

## Interpretation and limits

- A test proves only the assertion exercised by that test under the tested environment.
- The reviewer role is simulated; it is not secure authentication or enterprise authorisation.
- The policy is local configuration; it is not a central policy service.
- The lock and store are process-local and in-memory; they do not provide distributed locking or exactly-once downstream effects.
- SHA-256 digest comparison is not a signed approval receipt.
- The audit chain is in memory and is not durable tamper-proof storage.
- No control in this table establishes model calibration, model deferral behaviour, logistics trajectory performance, repository visibility enforcement or private-to-public information-flow prevention.

This table must be updated whenever code or tests change. Do not list proposed controls as implemented controls.
