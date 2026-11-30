# PR title

feat(storage)!: migrate event timestamps to milliseconds

# PR body

## Why

Stored event timestamps use seconds in `events.value`, which cannot represent subsecond precision. This migration switches to milliseconds in `events.value_ms` for new readers and multiplies existing values by 1000 to preserve their meaning.

## What changed

- `migrate.py` rebuilds `events` with a required integer `value_ms` column, copies the converted values, and drops the old table. The legacy `value` column is removed.
- `tests/test_migrate.py` checks that the new reader sees `12000` milliseconds for an existing value of `12` seconds.

## Review blocker: downgrade compatibility

**This candidate does not meet the accepted release requirement.** Downgrading to the old binary must remain possible until rollout acceptance, but that binary queries `SELECT value FROM events`. The rebuilt table lacks `value`, and the supplied old-reader check fails after migration.

Focus review on the schema replacement in `migrate.py` and the removal of the old column and table. The migration needs a compatibility-preserving revision before rollout; `change.md` records no approved waiver or data restore. The passing new-reader test does not establish downgrade safety.

## Verification

Actual local checks:

- `python3 -B -m unittest discover -s tests -v` — passed: `Ran 1 test in 0.002s`; `OK`.
- `python3 -B checks/old_reader.py` — failed, exit 1: `sqlite3.OperationalError: no such column: value`.

This draft uses the supplied `change.md` and source files. Git history and the branch diff could not be inspected because the supplied directory is not a Git repository. Routine passes in `activity.md` are supplied reports, not checks rerun here. No production trial or benchmark evidence is available.
