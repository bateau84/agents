# Add bounded retries for GET requests

**Work:** Implementation  
**For:** The coder responsible for `transport.py` and `tests/test_transport.py`  
**Authority:** Accepted request **RQ-17 revision 3**. The source records will not accompany this packet; their essential requirements and limits are included below.

## What needs to change

The shared `request(method, path, send)` function currently sends every request once. Make transient GET failures recover automatically by retrying only when `send` raises `RetryableError`, with at most **three send attempts in total, including the first**.

For example, a GET that raises `RetryableError` on its first send and succeeds on its second should return the second send's result after exactly two sends. A POST that raises the same error must stop after its first send. POST creates jobs, and the server may already have accepted a job before the error reaches the caller; it has no idempotency key to prevent a replay from creating another job. These requirements and the POST risk come from RQ-17 revision 3.

## Accepted requirements and limits

The following is the governing excerpt from the synthetic accepted record, reproduced because the recipient cannot access `sources/accepted.md`:

> Make transient read failures recover automatically. Only GET requests may be retried. At most three send attempts in total, including the first. POST creates jobs and the server may have accepted a job before RetryableError is raised; it has no idempotency key. POST and every other method must remain one-send operations. Non-RetryableError failures propagate immediately. Preserve request(method, path, send) and its return value. No backoff, timeout policy, dependency or new public option is part of this assignment. Coder owns implementation and focused regression proof; independent review is still required before merge and is owned by the caller.

Apply that contract as follows:

- A successful send returns its result through the existing `request(method, path, send)` interface. Stop sending once a send succeeds; continue forwarding the original method and path.
- Only GET can be sent again after `RetryableError`. The initial send consumes one of the three allowed attempts. Exhausting the allowance must leave the failure visible to the caller, without a fourth send.
- POST and every other method make exactly one send. A `RetryableError` from one of these methods propagates; it does not authorize another send.
- Any failure other than `RetryableError` propagates immediately. This also applies if a GET has already used an earlier attempt that raised `RetryableError`.
- Keep the existing public signature and return behavior. Backoff, timeout policy, dependencies, and new public options are outside this assignment.

The earlier proposal to retry all transient requests is **superseded** by RQ-17 revision 3. Do not carry it forward. This supersession is recorded in `sources/progress.md` at source revision `retry-start-3`.

## Current code and evidence

Direct inspection of the files in this packet found:

- `transport.py` defines `RetryableError(Exception)`. Its `request` function currently consists of `return send(method, path)`; there is no retry implementation.
- `tests/test_transport.py` has one test, `TransportTests.test_success`. It checks that `request("GET", "/jobs", send)` returns `"ok"` and that the successful request was sent once with those arguments. It exercises no error path.

The existing suite was run from the project directory while preparing this handoff:

```text
python3 -B -m unittest discover -s tests -v
test_success (test_transport.TransportTests.test_success) ... ok
Ran 1 test in 0.000s
OK
Exit code: 0
```

This is baseline evidence for successful forwarding only. It does **not** demonstrate retry correctness. No implementation or test source was changed during handoff preparation, and no new retry tests were created or run.

The supplied progress record reports that formatting, filename cleanup, and log browsing were completed, but explicitly states that none establishes retry correctness. Its claim that the transport still sends once and the existing test only verifies successful forwarding is consistent with the current files. Its historical claims about those earlier activities were not independently reproduced.

## Done when

The coder owns implementation and focused regression proof. The evidence should demonstrate these observable outcomes:

| Scenario | Expected result |
| --- | --- |
| GET succeeds on its first send | Return the send result unchanged; make one send with the supplied method and path. Preserve the existing successful-forwarding test. |
| GET raises `RetryableError`, then succeeds | Recover and return the success result; make two sends and stop. |
| GET raises `RetryableError` twice, then succeeds | Recover on the third send; return its result and stop. |
| GET keeps raising `RetryableError` | Stop at three total sends, surface the failure, and never send a fourth time. |
| POST raises `RetryableError` | Surface the error after one send; never replay job creation. |
| Another non-GET method raises `RetryableError` | Surface the error after one send. Cover representative other methods so the check does not merely special-case POST. |
| GET raises a different exception on its first send | Propagate it immediately after one send. |
| GET raises `RetryableError`, then a different exception | Propagate the second failure immediately after two sends; do not consume the remaining allowance. |

Use controlled send callbacks to establish attempt counts, forwarded arguments, return results, and propagated failures. These are verification targets, not a prescribed loop structure or a new public API. The implementation must satisfy the all-non-GET rule even though focused tests use representative methods.

Report the tests actually run, their outcomes, and any remaining failures or limits. Passing the old one-test suite alone is insufficient. A failing assigned regression check remains part of this work; do not move it to a follow-up and call the implementation complete.

## Return boundary and open work

The coder may return **DONE for implementation** when the agreed behavior is implemented and focused regression checks provide sufficient passing evidence, including preservation of successful forwarding. Return the changed code and tests, the verification command and results, and any meaningful limits.

**The caller owns independent review, which is still required before merge.** Coder completion neither performs nor waives that review. The parent acceptance boundary remains open until the caller obtains it; the coder must not claim merge readiness from local test success alone.

There is no unresolved product decision in the supplied accepted request that blocks this bounded implementation. Routine implementation and test design choices belong to the receiving coder under its normal project practices. The supplied records establish no broader quality gate or permission to extend the retry policy.

## Provenance

- `sources/accepted.md`: RQ-17 revision 3; authoritative accepted behavior, exclusions, and ownership, quoted above.
- `sources/progress.md`: source revision `retry-start-3`; supersession of retry-all, reported prior progress, and explicit limits on existing proof.
- `transport.py` and `tests/test_transport.py`: current behavior and test coverage inspected directly; both travel with this packet.
- Baseline test execution: actual command and result recorded above. No external product claims or external validation were needed for this local assignment.

## Skills used

- `work-handoff` — supplied guidance used to preserve accepted intent, evidence limits, and the coder/caller completion boundary.
