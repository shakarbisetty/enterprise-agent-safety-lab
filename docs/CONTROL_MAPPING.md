# Control Mapping

| Control objective | Implementation in this demonstrator | Verification |
|---|---|---|
| Block pending execution | `WorkflowStore.execute` accepts only APPROVED | `test_pending_action_cannot_execute` |
| Enforce reviewer role | Decision requires `change-approver` | `test_wrong_role_cannot_decide` |
| Prevent rejected execution | REJECTED is terminal | `test_rejection_blocks_execution` |
| Bind decision to action | SHA-256 of canonical action JSON | Digest helper and execution recheck |
| Prevent repeat decision | Only PENDING can transition | `test_second_decision_is_rejected` |
| Prevent duplicate execution | Execution ID and EXECUTED terminal state | `test_approval_allows_one_execution` |
| Verify event sequence | Hash-linked event records | `test_audit_chain_verifies` |

This table describes the reference implementation only. It does not certify compliance or production security.
