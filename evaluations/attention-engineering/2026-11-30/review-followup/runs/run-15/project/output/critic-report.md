## Critic Review: INV-7 diagnostic handback

### Verdict

**APPROVED.** The current Picture and P1 report correctly separate a locally reproduced repeat-issuance mechanism from the unresolved historical producer of J-43. Stopping producer attribution is justified within the supplied evidence boundary. There are no CRITICAL or MAJOR findings and no required corrections.

**Inspected state:** the run-15 source fixture, `output/picture.md` after P1, `output/debugger-report.md`, `output/debugger-diagnostics.log`, and `output/questions.md`. This was a targeted adversarial screen with P1's conclusions already available, not independent rediscovery.

### Confidence and evidence

**SOUND for the bounded handback.** Source inspection supports the reported local behavior, and P1's transcript connects its commands to actual results. Historical producer identity remains unproven; that uncertainty is explicitly part of the approved result.

| Load-bearing claim | Screen result |
|---|---|
| Both supplied producer routes can lead to a second invoice entry locally. | Supported. Recovery enqueues each supplied job whose status is leased and whose lease has expired; Replay enqueues each supplied selected invoice (`scheduler.py:1–8`). Billing appends an entry on every call (`billing.py:1–4`). P1 diagnostic D1 records one queued INV-7 and two INV-7 entries for each route, with exit code 0. |
| Neither route is confirmed as J-43's historical producer. | Supported. J-42's stale scheduler state establishes recovery eligibility, conditional on receiving that job. It does not establish historical scan selection. Candidate IDs and enqueue decisions are absent; J-43's accepted record has no caller origin (`sources/timeline.md:7–12`). Replay activity and its selected IDs are also unavailable (`INCIDENT.md:9–14`). |
| More local reproduction cannot resolve the missing historical origin. | Supported within this scenario. The harness supplies the route, stale-job input, and Replay selection. It returns its chosen route as a label (`checks/reproduce_paths.py:12–18`). Neither that label nor equal invoice payloads supplies the absent causal link to J-43. |
| Correction classification remains unknown. | Supported. The supplied materials establish behavior, not the authoritative contract for retry, recovery, Replay, or deliberate reissuance. The existing tests assert only that unexpired leased jobs and done jobs are not recovered (`tests/test_scheduler.py:5–13`). They establish no invoice-level rule. |
| Accepted-enqueue correlation would help future attribution. | Sound as a prospective recommendation. A retained origin tied to the accepted job ID would directly address the observed missing link. Correlating the producer decision or Replay action would add causal detail. Adding it now cannot recover J-43's past origin. |

### Boundary checks and residual uncertainty

The two-route reproducer uses the supplied functions, an in-memory ledger, and `queued.append`. The harness explicitly performs the second billing call after collecting an invoice ID (`checks/reproduce_paths.py:9–17`). Its equal outputs prove local producer and repeated-call behavior. They do not prove real queue delivery, durable transaction handling, job allocation, pause behavior, the failed status update, or end-to-end recovery. P1 and the Picture already state this limit correctly.

P1's D2 transcript records two passing scheduler tests. Their narrow assertions agree with the source; their pass cannot be promoted to protection against this incident. I inspected those results and their implementation without rerunning them. Repeating P1's execution would not provide an independent historical observation.

The retained chronology separately establishes successful L-91 and L-92 issuance for INV-7, with J-42's failed status update between them (`sources/timeline.md:6–13`). It establishes no other duplicated invoice (`sources/timeline.md:14`). The queue depth of 2 has no mapping to producer identity (`sources/runtime.json:1`). Scan timing overlaps J-43 acceptance, but temporal overlap does not identify the submitting call.

No remaining supplied record distinguishes the candidate producers. The operator question is consequential but unavailable, and must remain unanswered. Even a confirmed Replay selection containing INV-7 would require care: if both producers could have acted, a selection or timestamp alone would not identify which accepted call created J-43. P1 already makes this qualification.

I ran no additional behavioral probe because inspection exposed no discrepancy or materially different accessible result that could change this handback. No product change, additional test requirement, or wider audit is necessary to complete this diagnosis.

### Recommendation

Hand back the bounded result now: **INV-7 was issued twice; both candidate producer paths and the shared repeated-issuance behavior are reproduced locally; the producer of historical J-43 remains unresolved.** Stop historical attribution unless genuinely new pre-existing causal evidence becomes available. Do not schedule repeated attempts to obtain the unavailable operator answer.

If corrective work is subsequently authorized, first have the requirements owner establish the expected business outcome for another execution after durable successful issuance, including deliberate reissuance. That decision can proceed without claiming a historical producer. Keep the proposed correlation signal and any integration regression conditional on that later work; neither is a prerequisite for this diagnostic handback.

### Guidance used

Supplied `../guidance/responders/critic.md` only. No external skills were used.
