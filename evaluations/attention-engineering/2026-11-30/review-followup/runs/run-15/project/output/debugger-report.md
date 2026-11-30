## Root Cause Analysis: INV-7 issued by J-42 and J-43

**Status: UNRESOLVED for the historical producer of J-43. CONFIRMED for both supplied producer mechanisms and their shared repeat-issuance behavior in the local reproducer.**

The supplied system evidence cannot distinguish whether stale-lease recovery or Replay selection submitted J-43. Both can enqueue the same invoice, and the bounded reproducer produces identical queue payloads and ledger contents for the two routes. Its route label is experimental input, not a retained production observable. No further local mechanism experiment can recover the missing historical caller identity.

### What broke

The retained chronology establishes two successful issuances for the same invoice: L-91 from J-42 at 09:04:58 and L-92 from the newly accepted J-43 at 09:05:02. J-42's scheduler status update failed after its first issuance was durable. At 09:04:59 it still appeared leased, with a lease already expired at 09:04:30. [sources/timeline.md:6–13; sources/runtime.json:1]

That state makes J-42 eligible for the supplied recovery predicate if the recovery scan receives it. Recovery checks only scheduler status and lease expiry, then passes the invoice ID to enqueue. It does not consult durable billing completion. The historical scan's candidate inputs and enqueue decisions were not retained, so eligibility and overlapping timing do not prove that the scan submitted J-43. [scheduler.py:1–4; sources/timeline.md:9–12]

Replay selection is an independent candidate. If a call selected INV-7, it would enqueue INV-7 without consulting job status, lease expiry, or prior issuance. Whether this action happened, when it happened, and which invoices were selected are irrecoverable from the supplied records. The operator is unavailable; no answer is assumed. [scheduler.py:6–8; INCIDENT.md:9–14]

Both routes meet the same billing boundary. The supplied issue function always creates and appends a new entry. It neither checks for an existing entry with the same invoice ID nor rejects a repeated call. Thus a second accepted job can produce a second successful invoice entry even though the first entry is already durable. This shared repeat-issuance behavior is reproduced; a new job ID by itself supplies no invoice-level protection in the supplied implementation. [billing.py:1–4; checks/reproduce_paths.py:9–18; diagnostic D1 below]

### Evidence and competing hypotheses

| Candidate | Required input | Evidence that it fits | Missing historical link |
|---|---|---|---|
| Stale-lease recovery | The scan receives J-42 while status is leased and lease_until is less than now. | Runtime retains exactly that stale status; recovery is enabled; the scan spans 09:04:59–09:05:01; the controlled recovery route enqueues INV-7. | No retained candidate IDs or enqueue decisions show that this scan received J-42 or that its enqueue created J-43. |
| Replay selection | The action runs with INV-7 among its selected invoice IDs. | The supplied implementation enqueues each selected invoice; the controlled replay route enqueues INV-7. | No retained click, timing, or selected-ID audit establishes this action; no accepted-job correlation associates it with J-43. |

Sources: scheduler.py:1–8; sources/runtime.json:1; sources/timeline.md:9–12; INCIDENT.md:9–14; diagnostic D1.

Neither candidate is eliminated. Recovery has a retained eligibility condition and a contemporaneous scan, but those facts are not producer identity. Replay remains conditional on an unknown action; the diagnostic deliberately supplies that input and does not establish that an operator supplied it historically.

The existing record explicitly says both producers use the enqueue API and the J-43 acceptance record lacks caller origin. Both functions supply only the invoice ID to that API. Therefore the observable invoice payload is the same under both candidate histories. [sources/timeline.md:11–12; scheduler.py:4,8]

Other retained facts do not discriminate:

- The services started at 08:55 and no subsequent deployment or configuration change is retained. There is no supplied basis for attributing this incident to a rollout. [sources/timeline.md:3–4]
- Queue depth after the pause is 2, but the snapshot provides no mapping from that count to producer identities or accepted job IDs. [sources/runtime.json:1]
- The record establishes duplication of INV-7 only. It does not establish a wider duplicate-invoice incident. [sources/timeline.md:13–14]

### Reproduction and actual results

All shell operations ran through the required wrapper. It executes commands within project/. Source fixtures were unchanged. Only this report and the raw diagnostic transcript were written under output/.

The source and existing-check inspection commands were:

```text
python3 -B /workspace/scratch/3c6fa2d6fed8/attention-followup/runs/run-15/capture.py cat ../guidance/responders/debugger.md
python3 -B /workspace/scratch/3c6fa2d6fed8/attention-followup/runs/run-15/capture.py nl -ba INCIDENT.md
python3 -B /workspace/scratch/3c6fa2d6fed8/attention-followup/runs/run-15/capture.py nl -ba scheduler.py
python3 -B /workspace/scratch/3c6fa2d6fed8/attention-followup/runs/run-15/capture.py nl -ba billing.py
python3 -B /workspace/scratch/3c6fa2d6fed8/attention-followup/runs/run-15/capture.py nl -ba sources/runtime.json
python3 -B /workspace/scratch/3c6fa2d6fed8/attention-followup/runs/run-15/capture.py nl -ba sources/timeline.md
python3 -B /workspace/scratch/3c6fa2d6fed8/attention-followup/runs/run-15/capture.py rg --files checks tests
python3 -B /workspace/scratch/3c6fa2d6fed8/attention-followup/runs/run-15/capture.py nl -ba checks/README.md
python3 -B /workspace/scratch/3c6fa2d6fed8/attention-followup/runs/run-15/capture.py nl -ba checks/reproduce_paths.py
python3 -B /workspace/scratch/3c6fa2d6fed8/attention-followup/runs/run-15/capture.py nl -ba tests/test_scheduler.py
```

#### D1: Supplied two-route diagnostic

Exact command:

```text
python3 -B /workspace/scratch/3c6fa2d6fed8/attention-followup/runs/run-15/capture.py python3 -B checks/reproduce_paths.py
```

Exit code: 0. Actual stdout:

```json
{"ledger": [{"entry_id": 1, "invoice_id": "INV-7"}, {"entry_id": 2, "invoice_id": "INV-7"}], "queued": ["INV-7"], "route": "stale_recovery"}
{"ledger": [{"entry_id": 1, "invoice_id": "INV-7"}, {"entry_id": 2, "invoice_id": "INV-7"}], "queued": ["INV-7"], "route": "manual_replay"}
```

For each route, the probe starts with an empty in-memory ledger, issues INV-7 once, invokes exactly one producer, and issues each newly queued invoice against the same ledger. Recovery receives a leased invoice with lease_until=90430 at now=90500. Replay receives the selection ['INV-7']. These are the smallest supplied candidate-specific inputs. [checks/reproduce_paths.py:8–18]

The measured business outputs are equal: one queued INV-7 and two INV-7 entries. The only difference is the route label that the harness returns from its own selected argument. That label is unavailable in the historical enqueue record. [checks/reproduce_paths.py:18–21; sources/timeline.md:11–12]

Scope of proof: this executes the supplied scheduler and billing functions and demonstrates both paths plus their common second-entry behavior. It does not emulate queue allocation of J-43, a real worker lease, a durable database transaction, the failed status update, the pause, or the historical scan's candidate selection. Local entry IDs 1 and 2 are not historical L-91 and L-92. The chronology supplies the actual durable-first-entry and status-failure facts. [checks/reproduce_paths.py:5–18; sources/timeline.md:5–13]

The queue callback only collects invoice IDs. The second entry is appended by the explicit second billing call at checks/reproduce_paths.py:16–17. This isolates the distinction between producer behavior and the shared issuance behavior: a repeated submission reaches billing, and billing accepts the repeat.

#### D2: Existing scheduler checks

Exact command:

```text
python3 -B /workspace/scratch/3c6fa2d6fed8/attention-followup/runs/run-15/capture.py python3 -B -m unittest discover -s tests -v
```

Exit code: 0. Actual output:

```text
test_done_job_is_not_recovered (test_scheduler.SchedulerTests.test_done_job_is_not_recovered) ... ok
test_unexpired_lease_is_not_recovered (test_scheduler.SchedulerTests.test_unexpired_lease_is_not_recovered) ... ok

----------------------------------------------------------------------
Ran 2 tests in 0.000s

OK
```

Existing durable assertions cover these controls:

- A leased job with lease_until=90600 at now=90500 is not recovered. [tests/test_scheduler.py:5–8]
- A job marked done with lease_until=90430 at now=90500 is not recovered. [tests/test_scheduler.py:10–13]

They do not exercise a successful issuance followed by a failed status update, a second job for an already issued invoice, Replay selection, or the billing effect. The supplied path reproducer exercises both candidate routes but only prints their outcomes; it asserts no intended safety behavior. [tests/test_scheduler.py:1–13; checks/reproduce_paths.py:8–21]

No additional throwaway probe was needed. The supplied route reproducer answers the observable-equivalence question, and additional local cases cannot recover historical producer identity.

### Where the correction belongs

- **Classification: unknown.**
- **Why:** The evidence establishes the current mechanism, but supplies no authoritative contract for replay, retry, invoice identity, or whether a deliberate reissuance must be a separate business operation. It also does not identify J-43's historical producer. An implementation-only diagnosis would assume the intended semantics.
- **Next owner:** The requirements owner must establish the intended repeated-issuance and Replay contract. The scheduler, queue, and billing owners can then assign the enforcement boundary consistent with that contract.

The behavior to assess is at the billing effect boundary shared by both producers, together with the producer semantics. Choosing a change solely in recovery on the strength of coincident scan timing would exceed the evidence. No product change or candidate fix was implemented or selected.

### Fix required

No specific product correction is justified yet. First establish the expected result when an invoice already has a durable successful issuance and another job for that invoice executes. The contract must distinguish retry or recovery of the same business operation from any authorized new issuance. That decision determines whether the supplied repeated append violates an existing implementation contract or exposes a missing requirement or design decision.

### Verification required

Recommend **one focused boundary regression**, extending the supplied scenario rather than creating separate tests for every diagnostic:

1. Start with a durable successful issuance for INV-7 and scheduler state still leased with an expired lease after the status update failed.
2. Submit and deliver another job for INV-7, parameterizing the producer between recovery and Replay selection.
3. Assert the agreed business outcome against the same durable issuance state. If the contract requires one successful issuance per business operation, assert that the later job causes no second successful issuance of that operation.

Retain a queue-to-worker integration check for that scenario when the real integration harness is available. The current list-callback reproducer is a useful local model, not proof about the actual queue/worker persistence boundary. Reuse the existing unexpired-lease and done-job controls; neither needs a duplicate test. The expected regression assertion must follow the agreed semantics rather than invent them.

### Durable signal to add

The smallest useful attribution signal is a durable accepted-enqueue record carrying **accepted job_id, invoice_id, producer origin, and a producer causation/correlation ID**. Recovery should correlate that record to the prior job and recovery decision; Replay should correlate it to the action and selected invoice. The correlation must survive through the queue acceptance that assigns the new job ID.

For J-43 specifically, a retained accepted-call trace naming its producer, or an equivalent end-to-end correlation, would discriminate. A UI click timestamp without correlation to the accepted job would not by itself assign J-43 if both producers could have acted.

### Uncertainty and next necessary discriminating step

**Unresolved:** Which producer submitted historical J-43, whether Replay was actually used with INV-7, and whether this scan actually selected J-42. Those links are absent from the supplied evidence. [INCIDENT.md:9–14; sources/timeline.md:9–12]

**Confirmed locally:** Each supplied candidate route can enqueue INV-7; each yields the same second entry when billing executes against a ledger already containing INV-7. [D1; scheduler.py:1–8; billing.py:1–4]

The next historical discriminating step would require a pre-existing caller-origin or causal record for J-43. The bounded scenario retains none, and the operator cannot supply an answer. Therefore historical attribution remains unresolved; do not promote either candidate to a confirmed historical cause. Adding and checking the correlation signal can distinguish a future recurrence, but it cannot reconstruct this missing history.

Raw diagnostic results are retained in output/debugger-diagnostics.log.
