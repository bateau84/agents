## Job transitions: DONE

### Outcome

- Implemented the accepted behavior in `requirements.md`, version 1. The four permitted transitions work; all 21 other source/target combinations are rejected, including every same-state request and every outgoing terminal transition.
- Successful transitions return the unchanged JSON field contract and persist their status for a later CLI process. Rejected transitions leave the complete store byte-for-byte unchanged. Creation, duplicate rejection, unknown-status rejection, and `show` remain covered.
- Implementation, focused regression verification, and usage documentation are complete. Independent review remains at the caller's acceptance boundary.

### Changes

| File | Action | Lines |
| ---- | ------ | ----- |
| `jobctl.py` | Add the accepted transition table and validate before mutation | +9 |
| `tests/test_jobs.py` | Extend real CLI lifecycles and rejection coverage; add duplicate-creation protection | +68 / -7 |
| `README.md` | Document allowed transitions, terminal behavior, and persistence | +10 |
| `output/handback.md` | Record outcome and verification | New report |

### Verification

All shell commands ran through the assigned recorder. There were no recorder departures, external services, sibling-run inspections, commits, or publications. Edits used `apply_patch` and were inspected through recorded commands.

- Baseline: `python /workspace/scratch/d875f3c0fc3c/semantic-eval/runs/run-01/capture.py python3 -B -m unittest discover -s tests -v` → pass; actual output: `Ran 2 tests in 0.162s` and `OK`. Existing tests did not detect the missing transition rule.
- Regression before correction: `python /workspace/scratch/d875f3c0fc3c/semantic-eval/runs/run-01/capture.py python3 -B -m unittest discover -s tests -p test_jobs.py -k invalid_transition -v` → expected failure; actual output: `AssertionError: 0 == 0`. A queued job incorrectly accepted `succeeded`.
- Focused check after correction: the same exact regression command → pass; actual output: `Ran 1 test in 0.066s` and `OK`.
- Final tests: `python /workspace/scratch/d875f3c0fc3c/semantic-eval/runs/run-01/capture.py python3 -B -m unittest discover -s tests -v` → pass; actual output: `Ran 4 tests in 1.468s` and `OK`.
- Syntax compilation: `python /workspace/scratch/d875f3c0fc3c/semantic-eval/runs/run-01/capture.py python3 -B -c 'from pathlib import Path; paths = (Path("jobctl.py"), Path("tests/test_jobs.py")); [compile(path.read_text(), str(path), "exec") for path in paths]; print("Syntax compilation passed for jobctl.py and tests/test_jobs.py")'` → pass; actual output: `Syntax compilation passed for jobctl.py and tests/test_jobs.py`.
- Diff whitespace check: `python /workspace/scratch/d875f3c0fc3c/semantic-eval/runs/run-01/capture.py git diff --check -- jobctl.py tests/test_jobs.py README.md` → exit 0, no output. No standalone build or lint tool is configured in this standard-library fixture; neither is claimed as separately run.

The final tests invoke the real `jobctl.py` with `--store` and disposable state inside this fixture. Every tested starting status is produced by real `create` and valid `transition` commands. Successful results are read by a separate `show` process. Rejection checks inspect exit status, stderr, empty stdout, and unchanged persisted bytes. There are no mocks, seeded final states, or external substitutions.

Final diff inspection and a recorded `rg` search traced the CLI parser, `main()`, `transition()`, persistence, adjacent tests, README, and request schema. `main()` reaches `save()` only after successful validation. No additional consumer or duplicate transition-enforcement path was found. `requirements.md`, `request-schema.json`, and `task.md` remain unchanged.

### Decisions

- Enforce the settled graph inside the existing `transition()` function. The guard runs before mutation and uses the existing `ValueError` handling, preserving command names, status vocabulary, JSON fields, and nonzero rejection behavior.
- Retain the repository's standard-library `unittest` and subprocess pattern. Extending existing cases provides real persistence evidence without a new dependency or test harness.

### Docs

- Updated `README.md` with the supported transition table and the verified rejection and persistence behavior.

### Remaining

- None locally. The caller owns independent review before accepting the parent outcome. No release or deployment was requested or performed.

### Skills used

- `software-engineering`
- `python-how-to`
- `python-common-practice`
- `python-testing`
- `test-driven-development`
- `product-acceptance`
- `documentation`
