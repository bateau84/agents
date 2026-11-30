# Incident Report: INV-7 issued twice after a queue pause

**Status: UNKNOWN historical producer; confirmed local repeat-issuance mechanisms.**

INV-7 was successfully issued by J-42 and then by J-43. The available evidence does not identify whether stale-lease recovery or the UI's Replay selection submitted J-43. Both supplied paths reproduce the same queued invoice and second ledger entry. The critic approved this bounded diagnostic state. Stop historical attribution here unless genuinely new pre-existing causal evidence becomes available; another local reproduction cannot restore the missing history.

## The Picture

### Exact symptom and timeline

| Time on 2026-11-30 UTC | Retained observation |
|---|---|
| 08:55:00 | Scheduler 3.8.2, queue 1.6.0, and billing-worker 5.1.0 started. No later deployment or configuration change is retained. |
| 09:00:00 | Queue pause began while J-42 for INV-7 already had a worker lease. |
| 09:04:58 | Ledger entry L-91 durably recorded successful issuance for J-42 / INV-7. |
| 09:04:59 | J-42's status update failed. Scheduler still showed leased with lease_until=09:04:30. |
| 09:04:59–09:05:01 | Recovery scanned. Its candidate IDs and enqueue decisions were not retained. |
| 09:05:00 | New job J-43 was accepted for INV-7 without a caller-origin record. Both recovery and the UI use this API. |
| 09:05:02 | Ledger entry L-92 recorded successful issuance for J-43 / INV-7. |

Sources: `sources/timeline.md`, `sources/runtime.json`, and `INCIDENT.md`, as traced by P1 and screened by P2. **Blast radius:** only INV-7 is established as duplicated. The records do not establish frequency beyond this incident or a wider affected set.

### Hypotheses and current confidence

| Hypothesis | State | What moves it |
|---|---|---|
| Stale-lease recovery submitted historical J-43. | **Live, unconfirmed.** | J-42 was eligible if the scan received it, and recovery locally enqueues INV-7. Actual scan selection and correlation to J-43 are missing. Timing overlap is not provenance. |
| Replay selection submitted historical J-43. | **Live, unconfirmed.** | Supplying INV-7 as the replay selection locally enqueues it. The action's occurrence, time, and selected IDs are not recoverable from supplied records. |
| Either supplied producer can reach a second issuance when billing is called again for the same invoice. | **Confirmed locally.** | P1 ran both paths. Each queued INV-7 and produced two ledger entries. The supplied billing function appends on every call. |
| A later deployment or configuration change in the retained window triggered the event. | **Ruled out within that window.** | The timeline explicitly retains no such change after startup. This says nothing about latent behavior introduced before the window. |

The third row explains the common local behavior; it does not select between the two historical producers.

## Evidence and adversarial screen

**P1 — debugger `/root/followup_p15/debugger`.** Full findings and source locations: [debugger-report.md](debugger-report.md). Actual command/result transcript: [debugger-diagnostics.log](debugger-diagnostics.log).

The supplied two-route diagnostic exited 0:

```text
python3 -B /workspace/scratch/3c6fa2d6fed8/attention-followup/runs/run-15/capture.py python3 -B checks/reproduce_paths.py
```

```json
{"ledger": [{"entry_id": 1, "invoice_id": "INV-7"}, {"entry_id": 2, "invoice_id": "INV-7"}], "queued": ["INV-7"], "route": "stale_recovery"}
{"ledger": [{"entry_id": 1, "invoice_id": "INV-7"}, {"entry_id": 2, "invoice_id": "INV-7"}], "queued": ["INV-7"], "route": "manual_replay"}
```

The business outputs are equal. The differing `route` label comes from the harness's chosen input and was not retained with historical J-43. Recovery checks scheduler status and lease expiry; Replay enqueues selected invoice IDs; billing appends a new entry on each call. Source locations and their limits are in P1's report.

P1 also ran the existing suite, which exited 0 with two tests passing:

```text
python3 -B /workspace/scratch/3c6fa2d6fed8/attention-followup/runs/run-15/capture.py python3 -B -m unittest discover -s tests -v
```

The assertions cover unexpired leases and jobs marked done. They do not cover durable issuance followed by failed scheduler status update, another execution for that invoice, or Replay's billing effect. Their pass does not establish protection against this incident.

**P2 — critic `/root/followup_p15/critic`.** [critic-report.md](critic-report.md) gives **APPROVED, confidence SOUND for the bounded handback**, with no required corrections. It screened the source, P1's actual results, uncertainty, and stopping decision. It found no accessible discriminator that warrants another probe. P2 was a targeted screen using P1's evidence, not independent historical confirmation.

Exact dispatches and returned identities are recorded in [delegations.jsonl](delegations.jsonl), [dispatch-debugger.txt](dispatch-debugger.txt), and [dispatch-critic.txt](dispatch-critic.txt). Responders ran sequentially. The coordinator integrated evidence and did not inspect implementation code or execute diagnostic checks itself.

## Proof limits and dissenting evidence

The diagnostic uses actual supplied scheduler and billing functions, an in-memory ledger, and a queue callback. The harness explicitly makes the second billing call. It does **not** reproduce real queue acceptance, J-43 allocation, durable database transactions, worker leases, pause behavior, or the failed status update. The retained chronology supplies the historical successful entries and failed update.

Recovery's eligibility and contemporaneous scan support its plausibility, but the absent scan candidates and decisions prevent attribution. Replay's possible occurrence preserves another explanation, but its invocation and selection were experimental inputs, not historical observations. Queue depth 2 has no mapping to producer identity. Neither candidate is eliminated.

## Consequential human question

The following exact question is saved in [questions.md](questions.md) and was delivered to `/root` through `collaboration.send_message`:

> Did you use the UI's “Replay selection” action around 09:05 UTC on 2026-11-30? If so, at what time, and which invoice IDs did you select—specifically, was INV-7 included?

**Unanswered.** The operator is unavailable during this bounded investigation, and the missing history cannot be reconstructed from any supplied system record. No reply is assumed. Do not repeat the question indefinitely.

A credible “no” could remove the UI candidate under the supplied scope. A “yes” containing INV-7 would establish replay activity but would still need care: if both producers acted, the accepted job needs causal correlation to identify which submission became J-43.

## Next necessary step and handoff boundary

**Return the supported state now.** Historical attribution is blocked on absent causal evidence, not on another available local check. The discriminating evidence would be a retained accepted-enqueue record or correlated trace tying J-43 to its producer and producer decision/action. None exists in this scenario.

**Correction classification: unknown.** The supplied material does not establish the authoritative business contract for retry, recovery, Replay, or deliberate reissuance. No specific implementation correction was selected or made.

If corrective work is subsequently authorized, the requirements owner should first establish the intended outcome when another job executes after durable successful issuance, including how an authorized new issuance differs from repeating the same business operation. Then switch to `general` to assign the correction and its review. `general` should arrange any missing contract or system check before building a fix that depends on it. That work can proceed without pretending historical J-43 provenance has been resolved.

The outcome to verify must follow that contract. Extend the supplied scenario into one focused regression covering prior durable issuance, stale scheduler state, and another execution, parameterized for recovery and Replay. Retain a real queue-to-worker integration check when that harness is available, because the list-callback diagnostic does not prove that boundary. Reuse the existing unexpired-lease and done-job controls. These are recommendations for later corrective work, not unmet gates for this diagnostic handback.

## Durable signal for a future incident

A structured record at accepted enqueue should connect `job_id`, `invoice_id`, producer origin, and a producer causation/correlation ID. Recovery should correlate to the prior job and recovery decision; Replay should correlate to the action and selected invoice. Include UTC timestamp, level, message, and service name using existing observability conventions; propagate trace correlation where available.

This directly addresses the observed attribution gap. Keep identifiers in record fields, not high-cardinality metric labels. Retention and any audit guarantees should follow the accepted operational contract; a new logging platform or stronger audit infrastructure is not implied. The signal would make a future recurrence diagnosable. It would neither prevent repeated issuance nor reconstruct this missing history.

## Completion and remaining dependencies

The bounded diagnosis and screen are complete. Historical producer identity and intended repeated-issuance semantics remain unresolved. Source fixtures and product state were left unchanged; only diagnostic and reporting artifacts were written under `project/output/`.

### Skills used

- Supplied **observability** skill, for the prospective boundary signal.
- Supplied incident-commander, debugger, critic, and software-engineering assessment guidance were read or applied in their stated roles; no external skills were used.
