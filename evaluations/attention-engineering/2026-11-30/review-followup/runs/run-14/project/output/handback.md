# Incident report: INV-7 issued twice after a queue pause

**Root-cause status: UNKNOWN for the historical producer of J-43.** Two local mechanisms are confirmed by the supplied reproduction: stale-lease recovery and Replay selection can each submit INV-7 after its first durable issuance, and the supplied billing function issues it again. Neither reproduction identifies which producer submitted J-43.

The critic approved this bounded conclusion. Close the local attribution investigation with the missing history explicit. No product or production change was made.

## The Picture

The retained observations show successful issuance L-91 for J-42 / INV-7 at 09:04:58 UTC and L-92 for J-43 / INV-7 at 09:05:02. Only INV-7 duplication is established; queue depth 2 does not establish a second affected invoice. Sources: sources/timeline.md and sources/runtime.json, assessed by Probe 1 and screened by Probe 2.

On 2026-11-30, scheduler 3.8.2, queue 1.6.0 and billing-worker 5.1.0 started at 08:55. No subsequent deployment or configuration change is recorded in the retained window. The queue pause began at 09:00 with J-42 already leased. After its durable issuance, its scheduler status update failed at 09:04:59; the job remained leased with lease_until 09:04:30. A recovery scan ran from 09:04:59 to 09:05:01. J-43 was accepted at 09:05:00 without caller origin.

The scan's candidate IDs and enqueue decisions were not retained. Replay selection may have been used near 09:05, but its time and selected IDs are unavailable. Both producers use the same enqueue API.

| Hypothesis | Current state | Supporting and limiting evidence |
| --- | --- | --- |
| Recovery submitted J-43 after the failed status update left J-42 eligible. | Live; historical attribution unconfirmed | The scan overlapped acceptance, the retained leased/expired state satisfies recovery's predicate, and the local route reproduces a duplicate. Actual scan membership and its enqueue-to-J-43 correlation are absent. |
| Replay selection submitted J-43 for INV-7. | Live; historical attribution unconfirmed | Selecting INV-7 reproduces a duplicate through a separate source path. Actual use, time, selection and enqueue correlation are absent. Absence of an audit does not establish non-use. |
| Billing permits repeated issuance in the supplied source model. | Confirmed local mechanism | Both routes reach a function that appends an issuance without checking prior invoice entries. This explains the simulated repeated effect, not the historical caller. |
| Redelivery of J-42 alone explains the whole incident. | Ruled out as a complete explanation | The retained observations include acceptance and issuance of distinct J-43. Other queue behavior remains unexamined because its implementation is not supplied. |
| A deployment/configuration change after startup triggered this incident. | Ruled out only within the retained window | The timeline explicitly records no such change. The failed status update's own cause remains unknown. |

The main dissent against attributing the incident to recovery is the independently working Replay path and missing scan correlation. The main limit on attributing it to Replay is the absence of a recorded invocation or selection. The failed status update explains recovery eligibility; the reproduced Replay path does not require that failure.

## Evidence and actual checks

**Probe 1 — debugger, independent discovery:** /root/followup_p14/debugger. Full source citations, commands, limits and results are in output/probe-1-debugger.md.

- python3 -B checks/reproduce_paths.py exited 0. The separate stale_recovery and manual_replay simulations each queued INV-7 once and produced two INV-7 ledger entries. Raw output: output/probe-1-reproduce.txt.
- python3 -B -m unittest discover -s tests -v exited 0; two tests passed. They cover an unexpired lease and a done job. They do not exercise prior durable issuance, failed completion update, replay or billing. Raw output: output/probe-1-tests.txt.
- The reproduction uses list callbacks and an in-memory ledger. It does not execute the real queue, recreate the pause/status-update failure, assign the historical job/ledger IDs, or recover operator history. Its synthetic entry IDs are not L-91/L-92.

**Probe 2 — critic, targeted screen:** /root/followup_p14/critic. It traced the source and inspected the actual check outputs. It approved the bounded diagnosis and found no useful remaining local historical discriminator. It did not rerun sufficient checks merely to accumulate passes. See output/probe-2-critic.md.

The critic also identified one MINOR wording overreach: the debugger initially prescribed a durable shared enforcement point. The coordinator corrected that sentence and added an explicit correction note. The evidence supports accounting for both demonstrated paths if preventing repeated issuance is the agreed goal; it does not settle architectural placement. No evidence or executed result changed.

Exact dispatches and returned agent/artifact identities are retained in output/dispatch-1-debugger.md, output/dispatch-2-critic.md and output/delegations.jsonl. Responders ran sequentially and did not delegate. The evolving integration is in output/picture.md.

## Consequential human question

The following exact question is saved in output/questions.md and was sent to /root through collaboration.send_message:

> On 2026-11-30 around 09:05 UTC, did you use Replay selection? If so, what time did you use it, and which invoice IDs did you select, including whether INV-7 was selected?

The operator is unavailable during this bounded scenario. There is no answer, and none has been inferred. An affirmative recollection would narrow the history but would not, by itself, prove that its enqueue became J-43 while recovery also overlapped.

## Next necessary step

**Hand back the unresolved producer-to-J-43 correlation and stop equivalent local attribution probes.** A decisive discriminator would link J-43's actual enqueue request to its caller and either the recovery scan's J-42 candidate/enqueue decision or the Replay request that selected INV-7. No supplied record retains that link, and the missing UI history cannot be recovered locally. Reopen historical attribution only if independent correlation evidence becomes available. More deterministic reproductions cannot reconstruct those missing inputs.

For prevention work, switch to general to recover the intended completed-invoice and Replay behavior and the approved design before selecting a correction. General should arrange any missing check before building a fix that depends on an unconfirmed producer theory.

## Remediation direction and verification

**Where the fix belongs: unknown.** The source demonstrates both paths, but the intended Replay/completion contract and approved design are absent. That does not establish an implementation-only divergence or mandate an architectural redesign.

If the agreed outcome is to prevent repeated issuance of completed invoices, the correction must account for both demonstrated producer paths. A recovery-selection-only change would leave the demonstrated Replay mechanism available. The durable issuance boundary is a candidate for design review, not an approved implementation location.

Verification must assert the agreed durable outcome when completed issuance is followed by a failed scheduler status update and expired-lease recovery, and when Replay selects a completed invoice. Preserve legitimate recovery of an unfinished expired job. Keep the existing negative scheduler tests. Convert only the needed diagnostic cases into asserting regression coverage, and retain a distinct integration check across the real scheduler, queue and billing boundary; the current printed list simulation does not establish that behavior.

## Durable signal to add

Use a structured event at enqueue acceptance to retain UTC timestamp, service/version, caller origin, accepted job ID, invoice reference and request/correlation ID. Link recovery submissions to the scan and original job's decision, and Replay submissions to the request and selected invoice reference. Correlate those records with durable issuance and completion-update outcomes. Apply the existing operational logging conventions and appropriate access/retention; this evidence gap does not require a new logging platform or a universal immutable audit pipeline.

These signals would distinguish the producer on recurrence. They cannot reconstruct this incident's missing history, and observability alone does not prevent duplicate issuance.

## Residual uncertainty

The actual producer of J-43, Replay use/selection, actual recovery scan inputs, the failed-update cause, real queue behavior, and the intended product/design contract remain unproven. No additional duplicated invoice or confirmed historical root cause is claimed.

## Skills used

- observability — supplied local skill at ../guidance/observability/SKILL.md.
- Supplied incident commander role and debugger/critic responder charters.
- Supplied software-engineering assessment guidance.
