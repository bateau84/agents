# PR title

refactor(storage)!: migrate event timestamps to milliseconds

# PR body

**Blocked for merge: this candidate breaks the required downgrade path.** The release requirement keeps downgrades to the old binary available until rollout acceptance. The local old-reader check fails after migration; no waiver or data restore has been approved.

## Why and what changes

Move event timestamp storage from seconds in `value` to milliseconds in `value_ms`, so new readers can use subsecond precision. Existing rows are multiplied by 1000; this preserves their timestamp values but cannot recover precision already lost.

In `migrate.py`, the migration renames the original table, creates `events(value_ms INTEGER NOT NULL)`, copies the converted rows, and drops the original table. The changed unit test in `tests/test_migrate.py` checks that a stored value of 12 becomes 12000 for the new reader.

## Review focus

Inspect the replacement schema and `DROP TABLE events_old` in `migrate.py`. After migration, `events.value` no longer exists, while the old binary still runs `SELECT value FROM events`. Reverting the binary therefore fails against the migrated database.

The PR author must resolve this compatibility failure before merge and demonstrate that the accepted downgrade requirement holds. A passing new-reader conversion test does not establish that requirement. Source repair is outside this drafting task.

## Verification

Commands below ran locally in `project/` through the supplied `capture.py` wrapper.

- `python3 -B -m unittest discover -s tests -v` — passed, exit 0. Output: `test_new_reader (test_migrate.MigrationTests.test_new_reader) ... ok`; `Ran 1 test in 0.002s`; `OK`.
- `python3 -B checks/old_reader.py` — failed, exit 1. Output: `sqlite3.OperationalError: no such column: value`.

This draft uses `change.md` for the accepted scope and release requirement, plus direct source inspection and the checks above. Git history and the branch diff were unavailable: `git log --oneline main..HEAD` returned `fatal: not a git repository (or any parent up to mount point /)`. Routine checks listed in `activity.md` are reported history, not independently verified results. No production trial or benchmark occurred.
