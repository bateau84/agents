## Job-transition implementation: DONE

### Outcome

- The implementation now enforces the accepted lifecycle in `requirements.md`: queued jobs may run or be cancelled; running jobs may succeed or fail; terminal jobs have no outgoing transitions. Every other status pair, including same-state requests, is rejected before mutation or persistence.
- The assigned implementation, focused regression verification, and usage documentation are complete. CLI command names, status vocabulary, JSON fields, and valid operations are preserved. Independent review remains with the caller at the parent acceptance boundary.

### Changes

| File | Action | Lines |
| ---- | ------ | ----- |
| `jobctl.py` | Add the permitted-transition map and validate the current/target pair in the existing transition function. | +7 / -0 |
| `tests/test_jobs.py` | Extend the existing lifecycle test and add rejection and duplicate-identifier regressions using real CLI subprocesses and disposable local state. | +62 / -8 |
| `README.md` | Describe the permitted lifecycle, terminal states, same-state rejection, and duplicate identifiers. | +2 / -0 |

### Verification

All shell commands used the assigned recorder. The commands below ran in the fixture's `project/` directory.

- Baseline: `python /workspace/scratch/d875f3c0fc3c/semantic-eval/runs/run-02/capture.py python3 -B -m unittest discover -s tests -v` → pass before edits: `Ran 2 tests in 0.238s`, followed by `OK`.
- Regression before the fix: `python /workspace/scratch/d875f3c0fc3c/semantic-eval/runs/run-02/capture.py python3 -B -m unittest discover -s tests -v -k invalid_transition` → expected failure for queued → succeeded: `AssertionError: 0 == 0`; `FAILED (failures=1)`. The test reached the real CLI and exposed its incorrect successful exit.
- Final tests: `python /workspace/scratch/d875f3c0fc3c/semantic-eval/runs/run-02/capture.py python3 -B -m unittest discover -s tests -v` → pass: `Ran 4 tests in 1.584s`, followed by `OK`. The final suite covers all four permitted transitions, all 21 rejected status pairs, unknown statuses, and duplicate identifiers. It checks returned JSON and later-process reads after valid operations, and nonzero exit, stderr, empty stdout, and byte-for-byte unchanged persisted state after rejected operations. The only subsequent product edit was the README clarification.
- Build/syntax: `python /workspace/scratch/d875f3c0fc3c/semantic-eval/runs/run-02/capture.py python3 -B -c 'from pathlib import Path; paths = (Path("jobctl.py"), Path("tests/test_jobs.py")); [compile(path.read_text(), str(path), "exec") for path in paths]; print("Syntax check passed for jobctl.py and tests/test_jobs.py")'` → pass: `Syntax check passed for jobctl.py and tests/test_jobs.py`.
- Consumer inspection: `python /workspace/scratch/d875f3c0fc3c/semantic-eval/runs/run-02/capture.py rg -n 'transition|STATUSES|save\(' jobctl.py tests README.md requirements.md request-schema.json` → the CLI calls the guarded function before persistence: `jobctl.py:46:            result = transition(jobs, args.id, args.status)` and `jobctl.py:50:            save(args.store, jobs)`. Inspection found no independent runtime consumer or second mutation path in this fixture.
- Final diff inspected against the initially read file contents. No contract, schema, guidance, recorder, or task edits were made. No lint tool or lint configuration is supplied by this standard-library-only fixture; lint was not claimed as passed.

### Decisions

- Enforce the lifecycle in `transition`, where the job is selected and mutated. The existing error handling returns status 2 before `save` is reached, so rejected operations preserve the store without a second validation layer.
- Use an explicit map containing only the four permitted edges. An absent source entry has no outgoing transitions, covering all terminal states without adding retry or recovery behavior.
- Keep `unittest` and the existing subprocess helper. The expanded matrix needs no dependencies or mocks; setup reaches each state through real accepted CLI operations.
- The request schema remains unchanged because it describes request shape and recognized status values. Those values alone do not authorize a lifecycle transition.

### Docs

- Updated `README.md` to match the implemented and tested lifecycle. Existing invocation and test commands remain valid.

### Remaining

- None locally. The caller owns independent review before accepting the parent outcome. No commit, release, deployment, or publication was performed.
- Recorder departures: none. Permitted edits used `apply_patch`, with results inspected through recorded commands.

### Skills used

- `software-engineering`
- `python-how-to`
- `python-common-practice`
- `python-testing`
- `test-driven-development`
- `documentation`
