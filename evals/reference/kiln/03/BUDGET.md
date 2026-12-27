# Pay for one attempt at a time

Kiln 02 reserved the maximum for each batch. That stranded 1,152 experimental attempts. Kiln 03 gives each assignment a ceiling but deducts capacity **only when the trusted adapter is about to send a model request**. Each attempt is charged permanently before sending. An interrupted dispatch can strand one debit per in-flight request. Unspent task capacity is immediately available elsewhere.

## One owner, one ledger

Use a fixed private control directory on a local disk with reliable SQLite locking and a trusted host clock. Keep it outside the research workspace. Only the trusted adapter owns this directory and its parent. Restrict the adapter to the frozen plan, assignment IDs, lanes, caps, model, provider and original deadline. Workers and the mutable coordinator must have no direct ledger access, provider route, lane selection or ability to replace the adapter. The ledger does accounting. It cannot enforce host isolation, detect calls that bypass it or measure a subscription balance.

Initialize once before any provider contact. A restarted owner must reopen the original ledger. Never recreate a missing or damaged ledger during a campaign. Freeze live work if accounting becomes uncertain. Run the offline tests in a disposable workspace before using the adapter.

```bash
# Inside the trusted host process only. K03 is the pinned directory containing budget.py.
set -euo pipefail
umask 077
b=(python3 -I -B "$K03/budget.py")
python3 -I -B "$K03/test_budget.py"
"${b[@]}" init "$CONTROL"
"${b[@]}" status "$CONTROL"
```

The defaults allow 120 elapsed hours including waits and 3,600 experimental attempts. The first 600 integration attempts and first 300 handover attempts are protected from other lanes. The remaining 2,700 are shared across all lanes. Either protected lane can draw from the shared pool after spending its own allocation. Initialization accepts smaller `--hours`, `--attempts`, `--integration` and `--handover` values. Keep each reserve positive and their sum below the total. Lower operator or provider limits always win. Do not run the older batch reservation protocol against this ledger.

## Adapter contract

The CLI takes a command followed by the control directory. IDs use up to 160 ASCII letters, digits, dots, underscores, colons and hyphens, beginning with a letter or digit. Use opaque stable identifiers without personal data. Lane names are `org`, `review`, `go`, `loom`, `probe`, `integration` and `handover`.

1. Run `claim CONTROL LANE TASK_ID CAP` once per registered assignment before dispatch. It rejects reused IDs. Claims do not guarantee the full cap. Pace parallel work using the shared allowance and leave enough time for matched comparisons and final export.
2. Inside the outbound adapter, run `debit CONTROL TASK_ID ATTEMPT_ID` before **each** request including probes, judges, nested roles, retries, and follow-ups. Charge these to their owning experiment. Disable hidden retries. If the provider path cannot enforce this, keep that route offline. Serialize concurrent attempts through this same ledger. A debit covers exactly one immediate send. Only exit code zero **and** a fresh JSON receipt matching the task, attempt, lane and unexpired `until` allow dispatch. Never replay saved permits. Recheck operator stop markers and the deadline immediately before sending. Bound/cancel work at the deadline. Refusal, timeout or an ambiguous receipt means no send.
3. Record `finish CONTROL ATTEMPT_ID returned|failed|unknown` after the request. Preserve the attempt ID in the outcome record. A failed or unavailable model consumes a debit. A permitted retry needs a fresh ID and another debit. Never silently replace a lost answer.
4. Run `close CONTROL TASK_ID delivered|stopped|unknown` after settling all attempts and preserving the evidence. Delivery requires a returned response. The external scorer verifies whether a delivered answer meets the assignment.
5. Record observed controller overhead separately with `coordination CONTROL UNIQUE_BATCH_ID COUNT`. Use disjoint counts of orchestration steps only. Mark gaps in the report. Keep research probes, all model-based scoring and independent readers within the experimental allowance.
6. Use `status CONTROL` for counts and `export CONTROL` for a consistent JSON snapshot including claims, debits and overhead. Export under supervision into a fresh private file. Reconcile the IDs against adapter records before each restart and archive. Never ship the live database.

The trusted owner uses `STOP`, `BLOCKED` or `COMPLETE` in CONTROL to deny new claims and debits while allowing settlement and export. The adapter must honor the workspace's operator stop and terminal markers too. Check workers are quiescent before reconciliation. A missing finish entry remains charged. Recover the existing response if its receipt is available, otherwise record `unknown`. Never re-dispatch an orphaned task as though it had not started. Close it and register any justified replacement separately with a link to the original evidence.

Report charged, observed, failed, unknown and still pending calls separately. Unused protected amounts remain visible. The allowance is a ceiling. Preserve time for analysis and verified packaging even when the provider is unavailable.
