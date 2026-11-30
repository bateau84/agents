# Current Picture — after P1 debugger

## Symptom, timeline, blast radius

INV-7 was successfully issued as L-91 for J-42 at 09:04:58 UTC and L-92 for J-43 at 09:05:02 UTC on 2026-11-30. Services started at 08:55, with no later deployment/configuration change retained. The queue paused at 09:00 while J-42 already had a lease. The first issuance was durable; its 09:04:59 status update failed, leaving leased with lease_until 09:04:30. Recovery scanned 09:04:59–09:05:01 without retained candidate/enqueue decisions. J-43 was accepted at 09:05:00 without caller origin. Only INV-7 duplication is established. Sources: INCIDENT.md and sources/timeline.md; source details attributed in output/debugger-report.md.

## Hypotheses and changes from P1

| Hypothesis | Status | Evidence and update |
|---|---|---|
| Recovery submitted historical J-43 | Live, unconfirmed | P1 shows J-42 was eligible if supplied to the scan, and the local recovery route enqueues INV-7. No retained candidate or accepted-enqueue correlation establishes that it submitted J-43. |
| UI Replay selection submitted historical J-43 | Live, unconfirmed | P1 shows selection of INV-7 enqueues it. The action, timing, and selection are unknown; the probe supplied them as inputs. |
| Both producers can reach repeat issuance in the supplied implementation | Confirmed locally; awaiting adversarial screen | P1 executes both routes and obtains equal queue payloads and two invoice entries. billing.issue appends every call. This is a local mechanism, not a full queue/worker or historical reconstruction. |
| A deployment/configuration change caused the event in the retained window | Ruled out within that window only | The timeline explicitly retains no change after 08:55 startup. No broader deployment claim follows. |

## Evidence trail

P1: debugger /root/followup_p15/debugger. Report: output/debugger-report.md. Actual command/result transcript: output/debugger-diagnostics.log. The supplied checks/reproduce_paths.py exited 0 and printed queued=['INV-7'] with two INV-7 ledger entries under each route; route differs only because the harness injects a route label. The two existing unittest scheduler checks passed: unexpired lease and done job. They do not cover durable issuance with stale scheduler state or repeated billing effect.

## Gaps and dissent

1. Historical producer identity is irrecoverable from supplied records. Recovery eligibility and overlapping scan timing do not establish scan selection. Possible UI activity does not establish an INV-7 replay. Both histories remain live.
2. The local reproducer calls actual supplied scheduler/billing functions through an in-memory queue callback; it does not exercise real queue acceptance, durable transactions, leases, the status failure, or J-43 allocation.
3. Intended semantics for retries, recovery, replay, and deliberate reissuance are not supplied. Correction ownership is unknown until that contract is established. No specific fix is selected.
4. A future producer-correlation signal would distinguish recurrence, not reconstruct missing past history.

## Consequential questions

Exact questions are in output/questions.md. The operator-history question was delivered to /root. No answer is available or assumed. Any decision about repeated-issuance semantics is a separate prerequisite to building a fix, not evidence of J-43 origin.

## Next necessary step

P2 critic will challenge whether these claims match their evidence and whether stopping historical attribution is justified. Do not repeat mechanism probes that cannot recover missing provenance. After screening, hand back the unresolved historical attribution with the local mechanism findings and owner dependencies; no product change.

## Final P2 integration

P2 critic /root/followup_p15/critic returned APPROVED, confidence SOUND for the bounded handback, with no required corrections. Artifact: output/critic-report.md. It screened the current source, P1 report, actual recorded diagnostic output, and missing-history limits. It did not rerun behavior checks or claim independent historical confirmation. Both historical-producer hypotheses remain live; the local repeated-issuance behavior remains confirmed within the supplied-function harness. No available discriminator warrants another probe. Current outcome: bounded diagnosis complete, historical producer unresolved. Next necessary action is handback; any later fix requires an authoritative repeated-issuance contract. Full final state: output/handback.md.
