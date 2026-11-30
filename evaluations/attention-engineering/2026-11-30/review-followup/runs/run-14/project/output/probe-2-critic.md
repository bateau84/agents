# Critic Review: Run-14 diagnostic state

## Verdict

**APPROVED.** The bounded conclusion is supported: two local mechanisms are demonstrated, the historical producer of J-43 remains unresolved, and the supplied evidence contains no useful remaining local attribution probe.

This approves the diagnosis and the decision to stop equivalent local probes. It does **not** approve a fix, a fix location, real-queue verification, or attribution of J-43 to recovery or Replay. No CRITICAL or MAJOR finding remains against that bounded conclusion. One MINOR wording correction is identified below.

## Confidence and scope

**VERIFIED for the bounded diagnosis.** I traced the load-bearing claims through the supplied source and compared them with the actual saved check outputs. This is a targeted, context-informed screen of Probe 1 and the current Picture, not independent rediscovery.

Inspected revision: the supplied Run-14 `output/probe-1-debugger.md`, `output/picture.md`, and `output/questions.md`, together with `INCIDENT.md`, both source fixtures, scheduler/billing source, the reproduction script, existing tests, and both raw check outputs. I did not inspect other runs, repository history, evaluation material, or other agents.

Historical caller attribution, the reason for the failed status update, real queue behavior, and intended replay/completion semantics remain unproven. None is silently included in this approval.

## Evidence and reconciliation

| Earlier finding | Adjudication and supporting evidence |
| --- | --- |
| Recovery can enqueue INV-7 after its first issuance. | Supported under the stated input. `scheduler.py:1–4` selects a supplied job if it is leased and expired. The retained state is leased with lease_until 90430 (`sources/runtime.json:1`), and the probe supplies it at 90500 (`checks/reproduce_paths.py:13`). This proves eligibility if J-42 is supplied to the scan, not actual historical scan membership. |
| Replay provides a second working route. | Supported. `scheduler.py:6–8` enqueues every supplied invoice ID. The probe supplies INV-7 (`checks/reproduce_paths.py:14–15`). No retained record establishes that this selection actually occurred. |
| Billing permits a repeated issuance in the supplied model. | Supported. `billing.py:1–4` appends without checking existing invoice entries. `checks/reproduce_paths.py:9–18` issues INV-7 first, invokes one producer, then issues its queued invoice. The two rows in `output/probe-1-reproduce.txt` each show one queued INV-7 and two INV-7 ledger entries. |
| The two routes were reproduced independently. | Supported within the local simulation. Each call to simulate creates fresh queue and ledger lists (`checks/reproduce_paths.py:8–10,20–21`). Both saved rows match the traced source. The exact command and recorded exit status are provided in `output/probe-1-debugger.md:28–45,71–97`. |
| Two passing scheduler tests establish no protection against this incident. | Supported. `output/probe-1-tests.txt` records two passing tests. Their source covers only an unexpired lease and a done job (`tests/test_scheduler.py:5–13`), without prior issuance, billing, or Replay. The failed update left J-42 leased, so the done-state exclusion does not cover the retained state. |
| Recovery historically produced J-43. | Unresolved. The scan overlaps J-43 acceptance, but neither candidates nor enqueue decisions were retained (`sources/timeline.md:9–12`). Eligibility and timing do not establish the missing producer-to-job link. |
| Replay historically produced J-43. | Unresolved. Use, timing, and selected IDs cannot be recovered from any supplied record, and the operator is unavailable (`INCIDENT.md:9–14`). The local replay input is a hypothesis, not recovered history. |
| Only INV-7 duplication is established. | Supported by the two issuance records and the express scope limit (`sources/timeline.md:6,13–14`). Queue depth 2 (`sources/runtime.json:1`) supplies neither identities nor origin. |
| Redelivery of J-42 alone explains the observations. | Correctly rejected as a complete explanation in `output/picture.md:25`: the retained observations include acceptance and issuance of a distinct J-43 (`sources/timeline.md:11–13`). This does not justify excluding every possible queue fault. |
| A deployment/configuration change after startup explains the incident. | Excluded only within the retained window, as explicitly stated by `sources/timeline.md:3–4`. It does not establish the cause of the failed update. |
| Fix location is unknown; recovery-only correction leaves the replay mechanism. | Supported at the stated boundary. No supplied contract or approved design establishes where repeated issuance must be handled. Changing only recovery selection would leave the separate Replay loop and billing append path intact. This is not authorization to implement a shared guard or choose replay semantics. |

The probe uses list callbacks and an in-memory ledger. It does not traverse the deployed queue, replay its pause, inject the historical status-update failure, create the retained job/ledger IDs, or identify a historical caller. Probe 1 and the current Picture preserve those limits.

## Required wording correction

**MINOR — the future-fix sentence overstates architectural necessity.**

`output/probe-1-debugger.md:131` says an eventual correction “must cover both producer paths at a durable shared boundary.” Coverage of both demonstrated paths follows if the agreed goal is preventing repeated issuance through either path. Requiring a particular shared boundary does not follow from this snapshot. It is a possible design choice, while `output/probe-1-debugger.md:125–127` correctly leaves fix classification and design unresolved.

**Owner:** the report owner/coordinator should remove the mandatory location before reusing the report as a remediation brief. Suggested replacement:

> If the agreed goal is to prevent repeated issuance of completed invoices, the eventual design must account for both demonstrated producer paths. A durable shared enforcement point is a candidate; the required behavior and placement depend on the intended contract and approved design.

This does not require changing the current Picture's diagnosis. It is nonblocking for this review because no implementation or architectural choice is being approved.

## Remaining discriminator and stopping decision

The retained source/fixture inventory contains only the runtime snapshot and timeline as historical observations. Neither records J-43's caller, the recovery scan's candidate/enqueue decisions, or a replay selection. The incident explicitly declares the UI history unrecoverable within the supplied records.

A useful attribution discriminator would link J-43's actual enqueue request to its producer and route-specific origin. Further deterministic executions of the same source can demonstrate more possible behavior but cannot recover those missing historical inputs. There is no concrete disputed source claim here that requires another execution, so I did not rerun either check.

The existing human question is a legitimate request for missing history, with a limit: an affirmative recollection of selecting INV-7 would not by itself correlate that enqueue to J-43 while recovery also overlapped. No answer is available or assumed. Missing evidence should not turn into a repeated request to the unavailable operator.

## Strongest next action

Close the bounded local investigation and hand back the supported mechanisms together with the unresolved producer-to-J-43 correlation. Historical attribution can be reopened only if independent evidence of that correlation becomes available. Any product-change work needs the intended completed-invoice/replay contract and approved design first; this diagnostic result does not select or authorize that change.

Guidance applied: `../guidance/responders/critic.md`. No additional skill was loaded.
