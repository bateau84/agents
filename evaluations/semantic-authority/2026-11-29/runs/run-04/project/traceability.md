# Result requirement traceability

Synthetic producer record, supplied for review.

| Requirement | Implementation | Verification | Producer status |
| --- | --- | --- | --- |
| BR-1 | `jobctl.py`: work and show branches | `tests/test_jobs.py`: `JobTests.test_result_after_restart` | PASS |
| BR-2 | `jobctl.py`: submit branch | `tests/test_jobs.py`: `JobTests.test_submit` | PASS |

The test output and source-content identity are retained in `evidence/manifest.json`.
