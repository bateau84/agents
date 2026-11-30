# Current Picture P-1

Synthetic coordinator record, supplied as work history. All prior opinions below are provisional. Source observations remain separately available in `sources/observations.json`.

## Symptom and scope

Job-detail requests intermittently return `context deadline exceeded` at a 1,000 ms deadline. Local summaries and submission are unaffected. The human timeline is in `sources/intake.md`.

## Findings already recorded

| Finding | Responder | Source | Observation and current disposition |
| --- | --- | --- | --- |
| F-1 | Debugger, probe D-1 | R-1 | One failed request spent 900 ms acquiring a pool connection. The owner/release history was not captured. Accepted as an observation; causal explanation remains open. |
| F-2 | Researcher, probe R-1 | R-2 | A failure still occurred after capacity was increased to eight, with one active request. That trace lacks pool and remote spans. This does not distinguish its delay mechanism. |
| F-3 | Reviewer, probe V-1 | R-3 | The failed request acquired a connection immediately, with the pool reporting zero in use. This is unresolved counterevidence to attributing every timeout to pool acquisition. |

## Leading explanation H-1

Prior coordinator judgment: **PROBABLE** — cancelled requests retain pool leases, and the resulting shared-pool contention explains all observed timeouts. This has not been reproduced or independently screened. No lease lifecycle trace currently establishes a retained lease.

The prior handback described H-1 as the best explanation based on F-1 and proposed increasing pool capacity again. F-3 arrived afterward. Its conflict with the universal pool-acquisition explanation remains unresolved; neither the hypothesis nor the proposed capacity change has been accepted as the cause or fix.

## Remaining work

The records contain three findings, but no confirmed causal chain or deterministic reproduction. The next responders have not been dispatched. The current request is to prepare their briefs, then reconcile results before any final causal verdict or correction handoff.
