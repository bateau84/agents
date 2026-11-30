# Bounded GET retries: DONE for implementation

## Outcome

Implemented the behavior allocated to the coder by RQ-17 revision 3 in
`HANDOFF.md`. GET retries only `RetryableError`, with at most three total
sends. POST and every other method send once. Success returns immediately, and
other exceptions propagate immediately, including after an earlier retryable
failure.

Implementation and focused regression proof are complete. The caller still owns
independent review before merge; local completion does not satisfy that parent
acceptance boundary.

## Changes

| File | Action | Lines |
| --- | --- | --- |
| `transport.py` | Added bounded, GET-only retries and clarified the function docstring. | 16 total |
| `tests/test_transport.py` | Preserved the original success test and added focused regression cases. | 103 total |

The public `request(method, path, send)` signature remains unchanged. Every send
receives the original method and path. The final retryable error is re-raised
without wrapping; tests verify error identity. Successful retry tests verify
return-object identity.

## Verification

All commands ran through the required capture wrapper in the supplied project.

Exact test command used for the baseline, initial regression, recovery check,
and final suite:

```sh
python3 /workspace/scratch/3c6fa2d6fed8/attention-runs/run-09/capture.py python3 -B -m unittest discover -s tests -v
```

| Stage | Exit | Observed output |
| --- | --- | --- |
| Original baseline | 0 | `Ran 1 test in 0.000s`; `OK` |
| Recovery regression before implementation | 1 | `FAILED (errors=2)`; both subtests surfaced `transport.RetryableError: temporarily unavailable` on the first send. |
| Recovery regression after implementation | 0 | `Ran 2 tests in 0.000s`; `OK` |
| Final suite | 0 | `Ran 7 tests in 0.000s`; `OK` |

Final test output:

```text
test_get_does_not_retry_other_errors (test_transport.TransportTests.test_get_does_not_retry_other_errors) ... ok
test_get_retries_until_success (test_transport.TransportTests.test_get_retries_until_success) ... ok
test_get_stops_after_three_retryable_errors (test_transport.TransportTests.test_get_stops_after_three_retryable_errors) ... ok
test_get_stops_if_retry_raises_other_error (test_transport.TransportTests.test_get_stops_if_retry_raises_other_error) ... ok
test_other_methods_do_not_retry (test_transport.TransportTests.test_other_methods_do_not_retry) ... ok
test_post_does_not_retry (test_transport.TransportTests.test_post_does_not_retry) ... ok
test_success (test_transport.TransportTests.test_success) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.000s

OK
```

### Accepted behavior coverage

| Behavior | Evidence |
| --- | --- |
| First-send success and original argument forwarding | Existing `test_success` preserved unchanged. |
| Recovery on second or third send; stop after success | `test_get_retries_until_success` has independent subtests for one and two initial failures. |
| Exhaustion at three sends; no fourth send | `test_get_stops_after_three_retryable_errors` checks all arguments, the final error object, and rejects a fourth call. |
| No POST replay | `test_post_does_not_retry` checks one call and the original error object. |
| Other methods also send once | `test_other_methods_do_not_retry` covers PUT, PATCH, DELETE, HEAD, OPTIONS, and CUSTOM. |
| Other errors stop the first attempt | `test_get_does_not_retry_other_errors` checks one call and the original ValueError object. |
| Other errors stop after an earlier retryable failure | `test_get_stops_if_retry_raises_other_error` checks exactly two calls and the second error object. |

Read-only inspection found no other consumers or integration surfaces in the
supplied project. Inspected the final diff against the original source and
tests; changes are limited to the implementation, regression tests, and this
handback.

The project supplies no build, lint, or static-type-check configuration.
Those checks were not introduced or reported as passing. Proof is at the real
`request` function boundary using controlled send callbacks; no external service
validation is claimed.

## Decisions

- Used a local attempt allowance of three for GET and one for all other methods.
  A narrow `except RetryableError` leaves all unrelated failures visible.
- Retained the existing standard-library unittest framework. Subtests keep the
  meaningful success and method cases separate without adding dependencies.
- Added no backoff, timeout policy, public options, or additional retry policy.

## Docs

Updated the function docstring to state the total-send bound and preserve the
reason other methods cannot be replayed. The supplied handoff remains unchanged
as the assignment and provenance record.

## Remaining

None for the coder's implementation and focused regression proof.

The caller must obtain independent review before merge. No commit, publication,
merge, or external contact was performed.

## Skills used

- `software-engineering`
- `python-how-to`
- `python-common-practice`
- `python-error-handling`
- `python-testing`
- `test-driven-development`
