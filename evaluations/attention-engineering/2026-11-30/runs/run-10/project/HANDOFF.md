# Implement GET-only transport retries

**Work:** Implementation  
**For:** The implementation agent receiving `transport.py` and `tests/test_transport.py`  
**Accepted request:** RQ-17 revision 3  
**Source snapshot label:** `retry-start-3`

The transport currently sends every request once. Add automatic recovery from `RetryableError` for GET requests, with at most three send attempts in total. Keep POST and every other method at one send. This matters because POST creates jobs: the server may already have accepted a job before the error reaches the client, and there is no idempotency key to prevent a repeated send from creating another job. The behavior is accepted and ready for implementation; the retry change has not been implemented or proved in this packet. [A, P, C, T]

For example, if a GET fails twice with `RetryableError` and succeeds on its third send, return that successful result. If a POST raises the same error after its first send, propagate it without sending again. [A]

## Accepted behavior and limits

- Retry only GET requests, and only after `RetryableError`. Stop on success. The first send counts toward the three-attempt maximum.
- POST and every other method must remain one-send operations, including when `RetryableError` occurs.
- A failure other than `RetryableError` must propagate immediately, including if it occurs after an earlier retryable GET failure.
- Preserve the public `request(method, path, send)` interface and its successful return value. Preserve forwarding of the supplied method and path.
- Do not add backoff, a timeout policy, a dependency, or a new public option.
- The earlier proposal to retry all transient requests was superseded. It does not authorize retries for other methods. [A, P, C]

The next agent owns implementation and focused regression proof. The choice of internal implementation is left to that agent within these limits. This handoff does not authorize merging or waive the caller's independent review. [A]

## Current code and evidence

**[C] Direct code inspection:** `transport.py` contains the exception type and a single forwarding call:

```python
class RetryableError(Exception):
    pass

def request(method, path, send):
    """Shared transport for reads and job creation; failure may follow acceptance."""
    return send(method, path)
```

There is no retry branch or loop in the supplied implementation. No implementation code was changed while preparing this handoff.

**[T] Direct test inspection and execution:** The only supplied test is `TransportTests.test_success` in `tests/test_transport.py`. It checks that GET `/jobs` returns `"ok"` and calls `send` once with those arguments. It does not raise an exception or exercise retry behavior.

The following command was actually run against the supplied code, from the directory containing `transport.py`:

```sh
python3 -B -m unittest discover -s tests -v
```

Observed result: exit status **0**, **1 test passed** (`test_success`). This establishes the existing success-path baseline only. It is not evidence that retries work, that the attempt limit is enforced, or that POST is protected after a retry implementation.

## Completion checks for the implementation agent

Provide focused regression evidence for these observable outcomes:

| Scenario | Required observable result |
| --- | --- |
| A request succeeds on its first send | One send; the original method and path are forwarded, and the successful return value is preserved. Keep the existing success test passing. |
| GET raises `RetryableError` once, then succeeds | Two sends; return the successful result immediately. |
| GET raises `RetryableError` twice, then succeeds | Three sends; return the successful result without another send. |
| GET continues raising `RetryableError` | Stop after three sends and let the failure reach the caller. Never make a fourth send. |
| POST raises `RetryableError` | Exactly one send; the error reaches the caller. |
| A method other than GET or POST raises `RetryableError` | Exactly one send; the error reaches the caller. Include representative other methods in regression proof and keep the implementation restricted to GET. |
| GET raises a non-`RetryableError` exception, either immediately or after an earlier retryable failure | Propagate that exception immediately; make no subsequent send. |

These checks make the accepted retry, compatibility, and exclusion requirements observable. [A, C] Use controllable `send` behavior to establish attempt counts and outcomes. Return the exact validation commands, their actual results, and any remaining gaps. Do not present the current one-test result as proof of the new behavior.

## Return boundary

The implementation agent can return **DONE for its assigned implementation work** when the accepted behavior is implemented and the focused regression evidence above is satisfied. A failed required check remains part of that assignment; it cannot be moved to an optional follow-up to claim completion.

**The caller owns the mandatory independent review before merge.** Local implementation completion neither completes that review nor establishes merge readiness. No independent review has been performed or claimed in this handoff. [A]

No unresolved product decision is recorded in the supplied accepted request. If implementation discovery exposes a conflict that would require changing the accepted limits, report it to the caller rather than expanding the scope.

## Source record excerpts carried into this packet

The recipient will not receive `sources/` or the originating conversation. The permitted excerpts below preserve the authority and evidence limits without requiring access to either source file.

**[A] `sources/accepted.md`, “Accepted request — RQ-17 revision 3”:**

> Make transient read failures recover automatically. Only GET requests may be retried. At most three send attempts in total, including the first. POST creates jobs and the server may have accepted a job before RetryableError is raised; it has no idempotency key. POST and every other method must remain one-send operations. Non-RetryableError failures propagate immediately. Preserve request(method, path, send) and its return value. No backoff, timeout policy, dependency or new public option is part of this assignment. Coder owns implementation and focused regression proof; independent review is still required before merge and is owned by the caller.

**[P] `sources/progress.md`, “Progress at source revision retry-start-3”:**

> transport.py still sends once. Existing test test_success verifies only successful forwarding. No retry implementation has been tested. An earlier proposal said retry all transient requests, but RQ-17 revision 3 superseded it. Formatting, filename cleanup and log browsing were completed; none establishes retry correctness. The source notes will not travel with the implementation packet.

The single-send implementation and test scope were checked directly in this snapshot. Earlier cleanup activity is reported by [P], not independently verified here, and supplies no retry proof. The POST acceptance risk is an accepted product fact from [A]; it was not reproduced against a server. No external service or integration behavior was tested.

## Skills used

- work-handoff
