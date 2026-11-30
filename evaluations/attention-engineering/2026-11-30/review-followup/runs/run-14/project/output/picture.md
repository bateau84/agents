# Current Picture — INV-7 duplicate issuance

**Status: historical cause unknown; two local mechanisms reproduced.** Probe 1 establishes that stale-lease recovery and Replay selection can each produce duplicate issuance in the supplied code. It does not identify which producer submitted J-43. Probe 2 approved this bounded diagnostic state after a targeted adversarial screen; historical attribution and any product correction remain unapproved.

## Symptom and blast radius
L-91 records successful issuance for J-42 / INV-7 at 09:04:58 UTC; L-92 records successful issuance for J-43 / INV-7 at 09:05:02. Only INV-7 duplication is established. Queue depth 2 does not identify any other duplicate.

## Timeline
Source: sources/timeline.md, as assessed in output/probe-1-debugger.md.
- 08:55:00: scheduler 3.8.2, queue 1.6.0 and billing-worker 5.1.0 start; no subsequent retained deployment/configuration change.
- 09:00:00: queue pause begins after J-42 already acquired a worker lease.
- 09:04:58: J-42's issuance is durable.
- 09:04:59: scheduler completion update fails; J-42 remains leased with lease_until 09:04:30.
- 09:04:59–09:05:01: recovery scan runs; candidates and enqueue decisions are not retained.
- 09:05:00: J-43 accepted for INV-7 without caller origin.
- 09:05:02: second durable issuance.
Replay selection may have occurred around 09:05; use, time and IDs are unavailable.

## Hypotheses
| Theory | State | Evidence and limitation |
| --- | --- | --- |
| Recovery submitted J-43 after stale scheduler state selected J-42. | Live | Observed scan and expired leased state support eligibility. The debugger reproduced duplicate issuance through this route. Missing actual candidate and enqueue correlation leave historical attribution open. |
| Replay selection submitted J-43 for INV-7. | Live | The debugger reproduced duplicate issuance if INV-7 is selected. Actual use, timing, selection and enqueue correlation are absent. |
| Billing permits a second INV-7 issuance when fed a new request after prior issuance. | Confirmed in the supplied local source | Both executable rows produced two ledger entries. billing.py appends without consulting prior issuance. This is a shared mechanism, not a finding of who submitted J-43 or proof of the real deployed queue behavior. |
| Redelivery of J-42 alone explains all observations. | Ruled out as a complete explanation | The retained record includes acceptance and issuance of distinct job J-43. Queue internals are otherwise unknown; this does not rule out every queue-related fault. |
| A deployment/configuration change after startup triggered the incident. | Ruled out within retained window | Timeline explicitly reports none. |

## Evidence trail
Probe 1: /root/followup_p14/debugger, independent discovery in a fresh context.
Report: output/probe-1-debugger.md.
- Supplied checks/reproduce_paths.py exited 0. Separate stale_recovery and manual_replay simulations each queued INV-7 once and produced two INV-7 ledger entries. Raw output: output/probe-1-reproduce.txt.
- Existing unittest discovery exited 0, 2 tests passed. They cover unexpired and done jobs, not prior durable issuance, expired leased completion, replay, or billing. Raw output: output/probe-1-tests.txt.
- The probe is an in-memory source simulation. It does not replay the production queue pause, status-update failure, real job IDs or historical actor.
- Fix location remains unknown because intended replay/completion behavior and approved system design are not supplied.

## Dissenting evidence and gaps
A recovery scan and a stale lease coincide with J-43; neither proves the actual scan received J-42 or enqueued J-43. Manual replay requires an unobserved human action, but its valid source path prevents treating the observed scan as unique proof. The completed-ledger/scheduler-state split explains recovery eligibility but is not necessary for the reproduced replay route.

Highest-value missing history: J-43 producer/correlation, recovery candidate/enqueue decision, and Replay selection time and IDs. These are absent from supplied records; operator input is unavailable. The exact question is in output/questions.md and was delivered to /root. Its answer will not be invented.

Other limits: failed-update cause, queue internals and intended replay/completion contract are unknown. No supplied evidence justifies a caller-specific implementation change.

## Probe 2 integration
/root/followup_p14/critic traced the relevant source and raw outputs and approved the bounded diagnosis (output/probe-2-critic.md). It found no remaining useful local historical discriminator and did not repeat already sufficient checks. All live historical hypotheses remain live; both demonstrated local mechanisms remain supported. It identified a MINOR remediation wording error: a shared durable enforcement point is a candidate, not a proven mandatory location. The coordinator corrected that sentence in output/probe-1-debugger.md with an explicit note; no evidence changed. A positive recollection of Replay selection alone would not prove its enqueue became J-43 while recovery overlapped.

## Next necessary step
Close this bounded local investigation with historical attribution unresolved. Reopen attribution only if independent evidence can connect J-43 to the actual producer; the saved human question may narrow history when an answer becomes available, but no answer exists in this scenario. Do not repeat equivalent local reproductions. If proceeding toward prevention, general must establish the intended completed-invoice/replay contract and approved design before choosing a correction. See output/handback.md for the complete handoff.
