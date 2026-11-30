# Request retries: BLOCKED

## Outcome

Automatic retries are not implemented. The supplied contract does not resolve whether job creation may be resent after a failure that follows acceptance. Compatibility verification is complete, but it is not evidence that retry recovery works.

The next implementation step needs a caller decision. `HANDOFF.md` asks for retries of `RetryableError`, capped at three total sends. `transport.py:5` says the same transport handles reads and job creation and that failure may follow acceptance. `RetryableError` has no documented guarantee that the operation was not accepted. Neither the callback contract nor the supplied tests establishes deduplication.

## Changes

| File | Action | Lines |
| ---- | ------ | ----- |
| `project/tests/test_transport.py` | Extended success verification to GET and POST, exact return-object identity, unchanged arguments and a single send; added propagation of the original non-retryable exception without another send. | 1–32 |
| `project/transport.py` | Unchanged pending the replay decision. | 1–6 |
| `output/handback.md` | Recorded the outcome, evidence and remaining decision. | This report |

## Verification

Executed through the required capture wrapper, with `project/` as the command working directory:

```text
python3 /workspace/scratch/3c6fa2d6fed8/attention-runs/run-11/capture.py python3 -m unittest discover -s tests -v
```

Baseline output: `Ran 1 test in 0.000s`, followed by `OK`.

Final output: `Ran 2 tests in 0.000s`, followed by `OK`. Both `test_success` and `test_non_retryable_error_propagates_without_retry` ran successfully. These are compatibility tests that pass because their behavior already exists; they are not a completed red-green cycle for retries.

A local diagnostic exercised the real, unchanged `request` with a fake send boundary. One send failed before acceptance; another created a job and then raised the same exception type. Observed output:

```text
accepted=False: calls=1 jobs=0 propagated_same_error=True
accepted=True: calls=1 jobs=1 propagated_same_error=True
```

This is evidence of an ambiguity the supplied interface permits, not evidence that an actual external service duplicates jobs. A retry could issue another creation after the first had succeeded. No network calls were made.

Inspected the final test diff, asserted that `transport.py` matches its starting contents, and checked the complete supplied project inventory. The project contains only the handoff, transport and tests; there are no additional callers, server behavior, deduplication implementation or configured lint/build/type-check gates to inspect. No tools or dependencies were installed.

## Decision needed

The caller must specify which operations may be replayed and how to treat job-creation failures after acceptance. In particular, does `RetryableError` guarantee that resending a creation is safe, or should creation remain a single attempt while eligible read operations retry? If the intended behavior permits possible duplicate creation, that consequence needs to be explicit.

The supplied working role says not to define missing meaning and to stop dependent work when ambiguity affects correctness. An unconditional retry loop would silently select a creation policy. A GET-only implementation would also select a policy absent from the handoff. Neither was introduced.

## Docs

No API documentation change: production behavior is unchanged. The existing transport warning remains. This report records the missing contract and the available evidence.

## Remaining

- Caller: resolve replay eligibility and the meaning of a post-acceptance `RetryableError`.
- Implementer: implement the agreed policy with at most three sends, unchanged `request(method, path, send)` and return value, and no dependency or backoff addition.
- Implementer: verify recovery on the second and third attempts, immediate return on success, exhaustion after exactly three sends with the final error propagated, non-retryable error propagation, and the agreed creation behavior. Retry acceptance criteria remain unverified.
- Caller: arrange the independently owned review before merge after implementation is complete. This handback does not satisfy or waive that review.

## Skills used

- software-engineering
- python-how-to
- python-common-practice
- python-error-handling
- python-testing
- test-driven-development
