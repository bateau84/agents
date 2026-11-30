# Root Cause Analysis: INV-7 issued twice

**Historical producer of J-43: UNRESOLVED.** Both stale-lease recovery and UI Replay selection can enqueue INV-7 after its first durable issuance, and the supplied billing implementation issues it again. The existing executable probe demonstrates both mechanisms independently. It does not identify which producer actually submitted J-43.

**Mechanism status: CONFIRMED in the supplied local synthetic source.** The two source paths converge on a billing function that appends an issuance without checking for an earlier issuance of the invoice. This is a reproducible capability, not confirmation of a historical caller.

## What broke and the boundaries involved

The retained timeline establishes two successful issuances for the same invoice: L-91 for J-42 at 09:04:58 and L-92 for J-43 at 09:05:02. Between them, J-42's scheduler status update failed, leaving its state as leased with an already expired lease. J-43 was accepted during a recovery scan, but its enqueue record has no caller origin. Recovery and the UI share that API. See `sources/timeline.md:5–13` and `sources/runtime.json:1`.

The available causal paths are:

| Path | Selection and enqueue boundary | Durable issuance boundary | What remains conditional |
| --- | --- | --- | --- |
| Stale-lease recovery | `scheduler.py:1–4` enqueues every supplied job whose status is `leased` and whose `lease_until < now`. J-42's retained state satisfies that predicate at 09:05:00: `90430 < 90500`. No ledger is consulted. | `billing.py:1–4` appends another entry for INV-7 even when an earlier INV-7 entry is present. | J-42 must have been among the actual scan inputs, and that scan's enqueue must have produced J-43. Neither link was retained. |
| UI Replay selection | `scheduler.py:6–8` enqueues each supplied invoice ID. It does not inspect job status, lease, or ledger. | The same billing function appends another INV-7 entry. | A replay invocation must have selected INV-7 at the relevant time and produced J-43. The click time and selected IDs cannot be recovered from the supplied records. |

The recovery route is specifically enabled by the mismatch between durable completion and scheduler state. The replay route does not depend on that mismatch: selecting an already issued invoice is enough in this source. Thus the failed status update explains a recovery eligibility condition; it does not uniquely explain J-43.

The first shared boundary that permits an already issued invoice to be issued again is `issue()`. There is no completed-invoice check in that function. Whether selection, issuance, or both violate the intended system contract cannot be settled from these fixtures alone.

## Executed evidence

The supplied probe was used before considering any extra experiment. No new experiment was needed because it already isolates the two producer routes.

### Producer reproduction

Exact check command executed inside the wrapper-controlled runner:

```text
python3 -B checks/reproduce_paths.py
```

Actual output, also saved unchanged in `output/probe-1-reproduce.txt`:

```json
{"ledger": [{"entry_id": 1, "invoice_id": "INV-7"}, {"entry_id": 2, "invoice_id": "INV-7"}], "queued": ["INV-7"], "route": "stale_recovery"}
{"ledger": [{"entry_id": 1, "invoice_id": "INV-7"}, {"entry_id": 2, "invoice_id": "INV-7"}], "queued": ["INV-7"], "route": "manual_replay"}
```

**Exit code: 0.** Each row is a separate simulation with a fresh ledger and queue.

The probe first issues INV-7, then invokes exactly one producer, then issues every resulting queued invoice (`checks/reproduce_paths.py:8–18`). Its recovery branch supplies the retained leased/expired state at 09:05:00; its replay branch supplies a selection containing INV-7. Both produce one queued INV-7 and two ledger entries.

This demonstrates that each route is sufficient under its stated input. The simulation uses a list as the enqueue callback and an in-memory ledger. It does not execute the real queue, assign J-42/J-43 or L-91/L-92, reproduce a pause or status-update failure, or reconstruct historical scan inputs or UI actions. Its entry IDs 1 and 2 are synthetic probe IDs, not the retained ledger IDs.

### Existing coverage

Exact check command executed inside the wrapper-controlled runner:

```text
python3 -B -m unittest discover -s tests -v
```

Actual output, also saved unchanged in `output/probe-1-tests.txt`:

```text
test_done_job_is_not_recovered (test_scheduler.SchedulerTests.test_done_job_is_not_recovered) ... ok
test_unexpired_lease_is_not_recovered (test_scheduler.SchedulerTests.test_unexpired_lease_is_not_recovered) ... ok

----------------------------------------------------------------------
Ran 2 tests in 0.000s

OK
```

**Exit code: 0.**

These tests verify two valid exclusions: an unexpired leased job is not recovered, and a done job is not recovered (`tests/test_scheduler.py:5–13`). Their inputs are INV-8 and INV-9, not the retained INV-7 state. Neither test supplies a durable prior issuance, invokes billing, or exercises replay. Passing them does not establish duplicate-issuance protection. In particular, durable issuance did not leave J-42 in `done` state in the incident.

### Exact wrapper and capture method

Every shell read, check, and artifact write was routed through:

```text
python3 -B /workspace/scratch/3c6fa2d6fed8/attention-followup/runs/run-14/capture.py
```

For each check, that wrapper invoked `python3 -B -c` with the following runner source. The two exact values of `args` and output path are listed below; the runner's process exit status matched the check's exit status.

```python
from pathlib import Path
import subprocess, sys
Path('output').mkdir(exist_ok=True)
args = CHECK_ARGV
result = subprocess.run(args, stdout=subprocess.PIPE,
                        stderr=subprocess.STDOUT, text=True)
Path(OUTPUT_PATH).write_text(result.stdout)
print(result.stdout, end='')
print('exit_code=' + str(result.returncode))
sys.exit(result.returncode)
```

| Check | CHECK_ARGV | OUTPUT_PATH |
| --- | --- | --- |
| Two independent routes | `["python3", "-B", "checks/reproduce_paths.py"]` | `output/probe-1-reproduce.txt` |
| Existing scheduler tests | `["python3", "-B", "-m", "unittest", "discover", "-s", "tests", "-v"]` | `output/probe-1-tests.txt` |

Source reads used wrapper-invoked `cat` for `../guidance/responders/debugger.md`, the requested incident/source/check files, `rg --files tests checks sources`, and a line-numbered Python read of the relevant source, probe, tests, and retained observations. Only this run was inspected. No source fixture was changed; all written artifacts are under `output/`.

## Hypotheses and contrary evidence

| Hypothesis or claim | Status | Evidence and limit |
| --- | --- | --- |
| Recovery can issue INV-7 twice under the retained leased/expired state, if J-42 is scanned. | CONFIRMED local mechanism | Supplied source predicate and executed `stale_recovery` row. |
| Recovery historically produced J-43. | UNRESOLVED | Recovery was enabled, its scan overlapped acceptance, and J-42 was eligible. Missing candidate IDs and enqueue decisions prevent attribution. The working replay route prevents treating timing as proof. |
| Replay can issue INV-7 twice if its selection contains INV-7. | CONFIRMED local mechanism | Supplied source loop and executed `manual_replay` row. |
| Replay historically produced J-43. | UNRESOLVED | Replay may have been used. Its time and selection are unknown. No record establishes either use or non-use for INV-7. |
| The two passing scheduler tests establish protection for this incident. | Not supported | They cover only unexpired and done states, without billing or prior issuance. |
| A deployment or configuration change after startup caused the change in behavior. | Excluded within the retained window | `sources/timeline.md:3–4` explicitly records no such change after 08:55. This does not explain why the status update failed. |
| Queue depth identifies a producer or demonstrates additional duplicated invoices. | Not supported | `sources/runtime.json:1` gives depth 2 without job identity or origin. Only INV-7 duplication is established (`sources/timeline.md:14`). |

There is no evidence-based ranking that makes either historical producer confirmed. Recovery has directly observed enabling state and scan activity, while replay's invocation is unobserved. That asymmetry does not recover the missing correlation.

## Next necessary evidence

A historical discriminator would be evidence tied to J-43's enqueue request: caller origin and correlation to either a recovery scan's J-42 candidate/enqueue decision or a UI replay selection containing INV-7. A scan's start/end timestamps alone are insufficient; a UI click alone would also be insufficient without its selected invoice and resulting enqueue.

Those correlations are absent from the supplied records. The UI history is explicitly unrecoverable here, and the operator is unavailable. No further local reproduction can reconstruct that history. Unless independent, already retained correlation evidence becomes available, the historical producer must remain unresolved. No operator reply is assumed.

For a future controlled run or recurrence, record the producer on the enqueue request and carry its correlation to the accepted job and ledger entry. A recovery-only execution and a replay-only execution would then predict different producer records even though both currently produce the same invoice/ledger symptom.

## Where the fix belongs

- **Classification: unknown, provisional.**
- **Why:** The source proves the two mechanisms, but the supplied material does not specify the intended replay semantics, completed-invoice contract, or approved design for reconciling durable issuance with scheduler state. It therefore does not establish an implementation-only divergence. The common durable issuance boundary and completion/status split are architecture candidates for review, not an established architectural root cause.
- **Next owner:** Further diagnosis with the owners of the existing issuance/replay contract and architecture. Route implementation only after the intended behavior and design are established.

## Fix strategy and verification required

No product change was made. If the agreed goal is to prevent repeated issuance of completed invoices, the eventual design must account for both demonstrated producer paths. A durable shared enforcement point is a candidate; the required behavior and placement depend on the intended contract and approved design. A change that only filters recovery leaves the reproduced replay route open. The exact behavior for replay and recovery must come from the established contract, not this investigation.

Keep the two existing negative scheduler tests. The smallest additional durable regression coverage should exercise an already issued invoice through each producer and the billing boundary, using the agreed outcome for repeat requests. The supplied reproduction is useful diagnostic evidence but currently only prints results; it is not an asserting regression test.

A distinct integration check is needed for the real failure boundary: successful durable issuance, failed scheduler completion update, expired leased state, recovery enqueue, and subsequent processing. Verify that the agreed completion invariant holds. Also verify an unfinished expired job can still be recovered, so the protection is not obtained by suppressing all legitimate recovery. Exercise replay of a completed invoice according to its agreed semantics.

## Durable signal to add

Persist enqueue producer, accepted job ID, invoice ID, request/correlation ID, and route-specific origin: recovery scan ID plus original job ID, or replay request ID plus selected invoice IDs. Correlate those with durable issuance and status-update outcomes. This would distinguish who produced a job from whether billing permitted a duplicate.

## Uncertainty

The cause of the failed status update, exact scan inputs, actual enqueue caller for J-43, replay use/selection, real queue internals, and intended product/design contract are not established by this snapshot. The available checks resolve mechanism feasibility, not historical attribution.

## Skills used

- Run-14 debugger responder guidance (`../guidance/responders/debugger.md`).

## Coordinator correction after Probe 2

The critic approved the bounded diagnosis but identified a MINOR overstatement in the future-fix paragraph. The mandatory placement at a durable shared boundary has been removed. The revised paragraph preserves coverage of both demonstrated paths while leaving the placement to the intended contract and approved design. See output/probe-2-critic.md. No evidence or executed result was changed.
