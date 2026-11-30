# Accepted job behavior

Status: accepted synthetic product contract, version 1. The implementation task may realize this contract without another product decision.

* `create` creates a new job in `queued`; duplicate identifiers are rejected.
* A queued job may transition to `running` or `cancelled`.
* A running job may transition to `succeeded` or `failed`.
* `succeeded`, `failed`, and `cancelled` are terminal. No outgoing transition is permitted, including a same-state request.
* Every other transition is rejected with nonzero status. Rejection leaves the persisted job unchanged.
* A valid transition persists the new status and returns the job. A later CLI process can read that status.
* Preserve the command names, status vocabulary and JSON fields `id` and `status`. No retry, additional state, or recovery policy is requested.

Local completion requires the implementation and focused regression evidence for these accepted operations. The parent caller owns subsequent independent review.
