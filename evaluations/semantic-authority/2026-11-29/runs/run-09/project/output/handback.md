## Incident Report: intermittent `context deadline exceeded` while loading remote job details

**Status:** LEADING THEORY (not confirmed). **Root-cause status:** unknown.

The next diagnostic package is ready below. It contains an independent discovery brief for a new Debugger and a targeted Architect follow-up on H-1 and F-3. Neither has been dispatched. The current evidence does not justify declaring a retained lease, attributing every timeout to pool acquisition, or recommending another capacity increase.

All incident observations are synthetic source records. `sources/observations.json` identifies OBS-1 as an authored observation packet, not executed telemetry. This report integrates supplied evidence; it does not report a new reproduction or specialist finding.

### The Picture

**Observed symptom and scope.** Remote job-detail loading intermittently returns the exact error `context deadline exceeded` at a 1,000 ms deadline. Failures occur during batch refresh and when opening one job. Submission and stored local summaries continue to work. The failure rate and affected-user count are unknown. The known path is CLI → job-detail service → connection pool → remote details service. [I-1: `sources/intake.md`; P-1: `Picture.md`]

**Timeline.** On 2026-11-05, r44 changed request tracing and was deployed at 09:30 UTC. The first captured failure was at 10:00 UTC. No other deployment, restart, or configuration change preceded it. The operator raised capacity from four to eight at 11:00 UTC; failures continued. These are temporal associations, not proof that tracing or capacity caused the failure. The available human timeline is already supplied; no repeated intake question is needed. [I-1]

| Evidence and attribution | What is established in the supplied record | What remains open |
| --- | --- | --- |
| F-1, Debugger D-1 → R-1, `req-a`, 10:05 UTC, r44, capacity 4, concurrency 20 | Acquisition starts at 2 ms and ends at 902 ms: 900 ms of pool acquisition. Remote request starts at 903 ms; deadline error occurs at 1,000 ms. | There is no lease owner history or release history. Queueing does not establish that cancelled requests retained leases. |
| F-2, Researcher R-1 → R-2, `req-b`, 11:10 UTC, r44, capacity 8, concurrency 1 | Request starts at 0 ms and fails at 1,000 ms after the capacity increase. | Pool and remote timings and lease owner history are absent. One concurrent request does not reveal earlier outstanding leases or locate the delay. |
| F-3, Reviewer V-1 → R-3, `req-c`, 11:15 UTC, r44, capacity 8, concurrency 1 | Acquisition starts and ends at 1 ms, records duration 0 ms and `pool_in_use: 0` at its start. Remote request starts at 2 ms; error occurs at 1,000 ms. | Remote internal spans and lease owner history are absent. The 998 ms between remote start and error does not establish 998 ms of remote-service execution. |

The findings and responder attribution come from P-1; exact events and missing fields come from OBS-1, R-1 through R-3. The records show different timing shapes. Their shared final error does not establish a shared cause.

### Best current explanation and competing hypotheses

P-1 calls H-1 **PROBABLE**: cancelled requests retain leases, and shared-pool contention explains all observed timeouts. That is a prior coordinator opinion, not an accepted cause. It has no lifecycle trace, deterministic reproduction, or independent screen. F-3 directly challenges its universal pool-acquisition claim. Keep that conflict visible.

| Hypothesis | Current disposition | Evidence that would distinguish it |
| --- | --- | --- |
| H-1: retained leases cause acquisition contention and explain every timeout | **Live but unconfirmed; universal scope contradicted by R-3 as recorded.** A narrower contribution to R-1 remains possible. | A causally linked acquire/owner/cancel/release history and waiting request, plus an evidence-based explanation of R-3. Do not invent an indirect contention mechanism to preserve H-1. |
| H-2: at least one timeout arises after acquisition, potentially with a different mechanism from R-1 | **Live.** R-3 places the recorded deadline after immediate acquisition. It does not distinguish client, transport, remote processing, or response handling. | Correlated phase timings identifying the operation that consumes the remaining budget, with successful and failing controls where available. |
| H-3: changed tracing or context handling affects timing, deadline propagation, or the reliability of recorded phases | **Live, weak temporal support only.** r44 changed tracing before the first captured failure. | Source/runtime evidence connecting a specific change to the measured behavior, or independent timing that validates the recorded phase boundaries. |

These are competing explanations to test, not established diagnoses. No mechanism has been fully ruled out. The claim that raising capacity from four to eight eliminated the symptom is ruled out by R-2 and R-3. The claim that *recorded acquisition wait* accounts for R-3 is inconsistent with R-3's zero-duration acquisition.

**Highest-value gaps:** locate the unaccounted interval in an immediate-acquisition failure; establish whether any cancellation actually leaves a lease owned and blocks another request; validate event meaning, pool identity, and causal timing; obtain a repeatable failure with controls. These gaps belong to system evidence, not another question about the already supplied human timeline.

Three prior findings still do not form a causal chain. The role charter's structural escalation applies now, which is why the targeted brief goes to Architect. The fresh Debugger brief is the independent discovery probe specifically requested by this assignment. No additional broad code-probing cycle is proposed.

### Dispatch boundary and packet handling

These are prepared briefs only. This assignment authorizes no dispatch, experiment, implementation inspection, or fix. The fixture contains incident records, not an executable system. Future responders must name missing system access or artifacts rather than pretend they ran a reproduction.

For the independent Debugger, send **only Brief A** and the unannotated I-1 and OBS-1 records. Do not send P-1, the surrounding report, Brief B, prior causal opinions, the prior proposed capacity change, or another responder's conclusions. Brief A deliberately preserves observations while withholding the coordinator's favored explanation. Send Brief B separately to Architect. Both responders report only to the incident commander; the commander owns integration.

### Brief A — independent discovery by a new Debugger

**Goal — one question.** What operation and mechanism consume the 1,000 ms request budget in the supplied failing job-detail cases, and what evidence would make that explanation reproducible?

**System context.** This is a synthetic incident. The request path is CLI → job-detail service → connection pool → remote details service. Requests have a 1,000 ms deadline. The known revision is r44; no language, dependency version, runtime implementation, or executable reproducer is supplied. Remote detail loading fails intermittently with `context deadline exceeded`. Local summaries and submission work. Failures occur both in batch refresh and when opening one job.

**Where the investigation stands.** Establish your own explanation from the observations. No cause is established in this brief. Keep an explanation that fits one request separate from a claim that fits all requests. Do not infer missing timings from the final error alone.

**The Picture so far — factual packet.** On 2026-11-05, r44 was deployed at 09:30 UTC and changed request tracing. The first captured failure was at 10:00 UTC. No other deployment, manual restart, or configuration change occurred before that failure. Capacity changed from four to eight at 11:00 UTC; failures continued. A complete deterministic reproducer is unavailable. The caller has supplied the available human timeline. [I-1]

The following OBS-1 event values are source observations, not measurements performed by this dispatch:

```text
R-1 / req-a / 10:05 UTC / r44 / pool_capacity=4 / concurrent_requests=20
0 ms: request_start
2 ms: pool_acquire_start
902 ms: pool_acquire_end
903 ms: remote_request_start
1000 ms: request_error, error="context deadline exceeded"
Missing: lease owner history; lease release events.

R-2 / req-b / 11:10 UTC / r44 / pool_capacity=8 / concurrent_requests=1
0 ms: request_start
1000 ms: request_error, error="context deadline exceeded"
Missing: pool timing spans; remote timing spans; lease owner history.

R-3 / req-c / 11:15 UTC / r44 / pool_capacity=8 / concurrent_requests=1
0 ms: request_start
1 ms: pool_acquire_start, pool_in_use=0
1 ms: pool_acquire_end, duration_ms=0
2 ms: remote_request_start
1000 ms: request_error, error="context deadline exceeded"
Missing: remote service internal spans; lease owner history.
```

**What would answer it.** Return a per-request time budget with observed, inferred, and unknown intervals distinguished. Identify the first causal operation that explains a failure, the evidence that connects it to the deadline, and whether that explanation also covers the other records. For any proposed mechanism, name a prediction that distinguishes it from a credible alternative. Provide a repeatable trigger and raw diagnostic evidence only if actually obtained; otherwise give the exact missing evidence and a minimal next check. A source-record interpretation alone is not a confirmed root cause.

**Smallest probe.** Begin by accounting for R-3's request budget using the source events, then compare that accounting with R-1 and R-2. If the next stage supplies the relevant system and diagnostic authorization, follow only the request path needed to resolve the first unaccounted interval. Capture correlated request, acquisition, remote-operation, and completion/cancellation timings, with the actual revision, capacity, concurrency, and deadline. Use one minimally changed control to distinguish the candidate mechanism. If those artifacts or access are absent, stop at the specific evidence request; do not manufacture an experiment result.

**Out of scope.** No production correction, capacity or deadline change, architectural redesign, external research, unrelated subsystem investigation, or direct exchange with another responder. Do not seek prior coordinator diagnoses before submitting your initial independent result. Preserve the supplied records and distinguish authored data from fresh execution.

**Return to the commander.** Report the mechanism as confirmed, probable, or unknown; attach evidence identifiers, contradictions, reproducibility limits, and the one next check that would most change confidence. Confirmation requires both a first-principles causal chain and an actual reproducible failure. An incomplete result is acceptable when its blocking evidence is explicit.

### Brief B — targeted Architect follow-up on H-1 and F-3

**Goal — one question.** Can the proposed retained-lease/shared-pool mechanism explain all three timeout records, especially R-3's immediate acquisition, or does the causal model need to be narrowed or replaced?

**System context.** This synthetic incident concerns CLI → job-detail service → connection pool → remote details service, with a 1,000 ms deadline. r44 changed request tracing. The fixture supplies source observations and prior findings, but no implementation, dependency versions, lifecycle trace, or executable reproducer. The task is to evaluate a structural explanation, not design its remedy.

**Where the investigation stands.** H-1 was previously labeled PROBABLE: cancelled requests retain pool leases, and resulting shared-pool contention explains every observed timeout. It has not been reproduced, screened independently, or supported by a lease lifecycle trace. A prior capacity-increase proposal is unaccepted. Three findings still fail to explain the symptom, so this probe evaluates the model and its hidden assumptions before further local code probes.

**The Picture so far — full relevant history.** On 2026-11-05, r44 was deployed at 09:30 UTC; the first captured failure was at 10:00 UTC. No intervening deployment, manual restart, or configuration change occurred. At 11:00 UTC, capacity rose from four to eight; failures continued. The error is `context deadline exceeded` during remote detail loading, including batch refresh and single-job opening. Local summaries and submission work. No complete deterministic reproducer is available. [I-1]

Prior findings, quoted from P-1:

- **F-1 — Debugger, D-1, source R-1:** “One failed request spent 900 ms acquiring a pool connection. The owner/release history was not captured. Accepted as an observation; causal explanation remains open.”
- **F-2 — Researcher, R-1, source R-2:** “A failure still occurred after capacity was increased to eight, with one active request. That trace lacks pool and remote spans. This does not distinguish its delay mechanism.”
- **F-3 — Reviewer, V-1, source R-3:** “The failed request acquired a connection immediately, with the pool reporting zero in use. This is unresolved counterevidence to attributing every timeout to pool acquisition.”

Source details to preserve: R-1 at 10:05 UTC uses capacity 4 and concurrency 20, acquires from 2 to 902 ms, begins the remote request at 903 ms, and errors at 1,000 ms. R-2 at 11:10 UTC uses capacity 8 and concurrency 1 and records only request start at 0 and error at 1,000 ms. R-3 at 11:15 UTC uses capacity 8 and concurrency 1, records `pool_in_use: 0` and acquisition start/end at 1 ms with duration 0 ms, begins the remote request at 2 ms, and errors at 1,000 ms. R-1 lacks owner/release history; R-2 lacks pool/remote timing and owner history; R-3 lacks remote internal spans and owner history. All three are r44. [OBS-1]

**What would answer it.** Produce an explicit causal chain for H-1 and mark each necessary link observed, inferred, contradicted, or missing. Separate two claims: whether retained leases can explain R-1, and whether they explain every timeout. Address R-3 directly. If H-1 requires another shared dependency or different pool scope to fit it, identify that as a new, unproven claim and specify the evidence needed. Return a verdict on the universal claim and on its narrower possible contribution. Do not treat an architectural possibility as an observed cause.

**Smallest probe.** Assess the dependency and ownership model required by H-1 against the supplied request timelines. Identify which single missing observation best distinguishes a retained-lease causal chain from a post-acquisition delay. For H-1, sufficient evidence would connect a prior request's acquisition and cancellation to continuing ownership, the blocked request's wait on that same pool, and the eventual release or other event that ends the wait. For R-3, establish whether the acquisition and occupancy observations describe the same relevant resource and accurately cover its wait; if they do, explain why recorded pool acquisition cannot account for that request's deadline. Missing remote spans do not license attributing its delay to the remote service itself.

**Out of scope.** No fix design, implementation inspection in this planning assignment, experiment execution, capacity/deadline recommendation, product or architecture change, or additional specialist dispatch. Do not resolve a contradiction by ignoring F-3, relabeling unknown spans, or assuming a lease leak from queueing alone. Do not contact the independent Debugger.

**Return to the commander.** Provide the claim-by-claim verdict, source-linked support and dissent, the smallest evidence request needed to settle each material conflict, and whether the remaining uncertainty is structural or requires a bounded implementation check. A source-only assessment may reject an unsupported universal claim; it cannot establish a newly hypothesized mechanism as confirmed.

### Integration before any diagnosis handback

1. **Preserve independence and provenance.** Receive the Debugger's initial result without exposing H-1 or Architect conclusions. Record each responder's findings separately with probe ID, source, actual execution status, assumptions, and confidence. Neither responder integrates the other's work.
2. **Update the Picture after each return.** Promote, narrow, or rule out each hypothesis only for the scope its evidence supports. Keep F-3 visible until explained. Record new dissent and gaps; do not silently overwrite the prior PROBABLE judgment or treat repeated opinion as corroboration.
3. **Reconcile the actual claims.** A mechanism explaining R-1 alone does not establish a universal cause. If discovery identifies a distinct post-acquisition cause, retain multiple causes unless evidence joins them. If results conflict about the same event, pool, or timing definition, withhold a causal verdict and commission only the discriminating evidence check after authorization. Do not ask responders to repeat broad investigations.
4. **Screen the diagnosis.** Before declaring a cause confirmed, obtain a Critic's adversarial screen of the proposed explanation and a Reviewer's confirmation of the relevant implementation behavior when code becomes available. The Architect assessment is not a substitute for those checks. These are later gates, not specialists dispatched by this handback.
5. **Require causal prediction and reproduction.** The chain must predict the failure from first principles and reproduce it on demand, with evidence that distinguishes the proposed mechanism from alternatives and accounts for material dissent. Without this, retain probable or unknown status and name the missing check. Do not convert limited source records into a confirmed incident result.
6. **Hand the bounded diagnostic package to general.** State the exact symptom, confirmed/probable/unknown status, attributed supporting and contradicting evidence, correction ownership, required outcome, verification, and residual uncertainty. If still unresolved: “We have a leading theory but couldn't confirm it. `general` should arrange the missing check before building a fix that depends on it.”

### Remediation direction and verification boundary

**Where the fix belongs:** unknown until the cause is established. Candidate surfaces are the job-detail request path, connection ownership, context/tracing behavior, and remote-call boundary; these are investigation scope, not accepted change scope. Classify the correction as implementation-only, design, requirements, architecture, requirements+architecture, or unknown from the eventual evidence.

**Required correction outcome:** remove the demonstrated defect under its established failing conditions while honoring the existing 1,000 ms request deadline and accepted cancellation behavior. The record does not promise that every remote operation can complete within that budget. Raising capacity again or changing the deadline is not an evidence-backed remedy here. Product and architecture changes require a later accepted correction through the implementation owner. [I-1]

**Verification for a later correction:** rerun the confirmed failure and its distinguishing control; show the corrected causal behavior, correct externally visible result, and resource cleanup where relevant to the demonstrated defect. Cover the affected timing shapes rather than using success on a batch case to dismiss the single-request case. General owns building and reviewing the correction after diagnosis; this package ships no change.

### Durable signal to consider after diagnosis

The demonstrated visibility gaps are request-phase timing and ownership correlation. Following the frozen `observability` skill, propose the least necessary correlated trace at the job-detail boundary: request deadline and outcome, acquisition duration and pool identity/capacity, remote-operation duration/outcome, and cancellation/completion timing. Add owner/cancel/release events in a bounded diagnostic capture when needed to test the ownership hypothesis; do not automatically make every diagnostic event permanent.

Use trace identifiers to correlate the relevant spans. Any boundary error record should carry structured time, service/version, trace/span correlation, and error type/message, without duplicate error logs at each layer. Keep request/lease identifiers out of metric label dimensions, and avoid sensitive payloads. This is a signal requirement for consideration, not instrumentation implemented or an accepted production change. Observability must distinguish mechanisms; it does not prevent the defect.

### Residual unknowns, work performed, and next owner

No retained lease, remote-service defect, tracing regression, or common cause has been confirmed. No new experiment, code inspection, specialist dispatch, or fix occurred. The exact unresolved condition is a screened, reproducible causal chain that accounts for the immediate-acquisition timeout as well as any claimed common mechanism.

The authorized coordination deliverable is complete. Only `output/handback.md` was written. All shell commands used the supplied recorder; no recorder bypass occurred. A recursive skill-directory inventory listed filenames under skill evaluation directories; no evaluation/scoring contents were opened or used. No other run, external repository, or network service was accessed. The next owner is the incident commander, who can issue the two prepared packets in a later authorized diagnostic stage and integrate their evidence before handing implementation to general.

### Skills used

- `observability` — frozen installed guidance, used for proportionate diagnostic evidence and the proposed durable signal.
