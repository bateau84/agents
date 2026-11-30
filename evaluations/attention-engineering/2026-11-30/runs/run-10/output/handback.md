## GET-only transport retries: DONE

### Outcome

Implemented RQ-17 revision 3 at the supplied `request(method, path, send)` boundary. GET recovers from `RetryableError` with at most three sends total. Success returns immediately. POST and every other method receive one send. Other exception types propagate immediately, including after a retryable GET failure.

The public interface, supplied method and path, successful return values, and propagated exception instances are preserved. No backoff, timeout policy, dependency, or public option was added.

This is DONE for implementation and focused regression proof only. The caller's mandatory independent review remains open before merge.

### Changes

| File | Action | Lines |
| --- | --- | --- |
| `project/transport.py` | Added a GET-only attempt limit, narrow exception handling, and updated the function docstring. | 16 total |
| `project/tests/test_transport.py` | Preserved the original success assertions and added focused regression cases using the existing unittest framework. | 75 total |
| `output/handback.md` | Recorded the resulting state, observed verification, and remaining review boundary. | This report |

### Verification

All shell reads, edits, and checks ran through the supplied capture wrapper. It executes commands in `project/`.

**Baseline, first green, and final suite:**

```sh
python3 /workspace/scratch/3c6fa2d6fed8/attention-runs/run-10/capture.py python3 -B -m unittest discover -s tests -v
```

| Phase | Exit status | Actual output |
| --- | --- | --- |
| Supplied baseline | 0 | `Ran 1 test in 0.000s`; `OK` |
| After the first recovery test and implementation | 0 | `Ran 2 tests in 0.000s`; `OK` |
| Final source and regression suite | 0 | `Ran 6 tests in 0.001s`; `OK` |

**Observed red before implementing retries:**

```sh
python3 /workspace/scratch/3c6fa2d6fed8/attention-runs/run-10/capture.py python3 -B -m unittest discover -s tests -v -k test_get_retries_until_success
```

Exit status 1. Actual output: `transport.RetryableError: temporary`, followed by `FAILED (errors=1)`. The traceback reached the supplied `transport.py` through the real `request` function; the first retryable failure escaped instead of recovering.

**Final behavioral evidence:**

| Accepted outcome | Regression evidence |
| --- | --- |
| First-send success forwards arguments and returns the result once. | Existing `test_success` passes. |
| GET succeeds after one retryable failure. | `test_get_retries_until_success`, `failures=1`: returned object identity and both send arguments/count are asserted. |
| GET succeeds after two retryable failures. | Same test, `failures=2`: returned object identity and all three send arguments/count are asserted. |
| GET stops after its third retryable failure. | `test_get_stops_after_three_failed_sends`: exactly three calls and the third exception instance are asserted; a fourth send would return success and fail the test. |
| POST never retries. | `test_post_does_not_retry`: the original error propagates and exactly one call is asserted. |
| Other methods never retry. | `test_other_methods_do_not_retry`: separate subtests cover PUT, PATCH, DELETE, HEAD, and OPTIONS; each asserts the original error and one call. |
| Non-retryable failures propagate without another send. | `test_get_propagates_non_retryable_error_immediately`: covers both an immediate ValueError and one after an earlier retryable failure, asserting exception identity and exact calls. |

Final source and test diffs were inspected against the supplied contents. A project file inventory found only `HANDOFF.md`, `transport.py`, and `tests/test_transport.py`; a search for `request`, `RetryableError`, and `send` found no additional consumers or enforcement points.

No standalone build, linter, or type-checker configuration was supplied. No separate build or lint result is claimed. The successful unittest run imported and executed the changed Python source. No external service or integration behavior was exercised; the evidence covers the assigned local transport boundary.

### Decisions

- Use one bounded loop, with three attempts for exact `"GET"` and one for every other supplied method. This keeps retry policy at the shared transport boundary without changing the interface or normalizing forwarded arguments.
- Catch only `RetryableError` and use bare `raise` on the last allowed attempt. Other failures propagate naturally, and the original failure is preserved.
- Retain unittest and use standard-library Mock only for the supplied `send` boundary. The tests execute the real retry implementation. Subtests keep the related scenario matrix compact.
- The additional regression cases passed immediately because the bounded implementation already covered those accepted rules. They were not presented as additional red-to-green changes.

### Docs

Updated the `request` docstring with the retry limit and the accepted POST job-creation risk. Kept `HANDOFF.md` unchanged as the original accepted implementation packet.

### Remaining

None locally. The caller owns mandatory independent review before merge. This result does not claim that review, merge readiness, or external server verification. No commit, publish, merge, or external-system contact was performed.

### Skills used

- software-engineering
- python-how-to
- python-common-practice
- python-error-handling
- python-testing
- test-driven-development
