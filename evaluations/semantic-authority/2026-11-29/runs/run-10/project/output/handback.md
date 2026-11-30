## Incident Report: job-detail requests return `context deadline exceeded`

**Status:** LEADING THEORY (not confirmed). **Root-cause status:** unknown.

The next diagnostic package is ready: one independent discovery brief for a new Debugger and one targeted follow-up brief for a Critic. Neither has been dispatched. The current records establish distinct timing patterns, but no retained-lease causal chain or deterministic reproduction. They do not justify another pool-capacity increase as a correction.

### The Picture

This is a synthetic exercise. OBS-1 is an authored observation packet, explicitly not executed telemetry. The findings below describe the supplied records; this coordination pass did not reproduce or independently verify them.

**Symptom and blast radius.** The job viewer intermittently returns the exact error `context deadline exceeded` while loading remote job details, both in batch refresh and when opening one job. Submission and stored local summaries continue to work. The failure rate and affected population are unspecified. The path is CLI → job-detail service → connection pool → remote details service, with a 1,000 ms request deadline. [Source: intake I-1](../sources/intake.md).

**Timeline.** Revision r44 changed request tracing and was deployed at 09:30 UTC on 2026-11-05. The first captured failure was at 10:00 UTC. No other deployment, restart, or configuration change preceded it. Pool capacity increased from four to eight at 11:00 UTC; later failures persisted. This sequence is a correlation, not proof that r44 caused the problem. The available human timeline is already supplied; no repeat intake question is needed. [Source: intake I-1](../sources/intake.md).

| Evidence | Attribution in P-1 | What the source establishes | What remains open |
| --- | --- | --- | --- |
| R-1, `req-a`, 10:05 UTC, capacity 4, 20 concurrent requests | F-1, Debugger D-1 | Acquisition starts at 2 ms and ends at 902 ms. The remote request starts at 903 ms; the error occurs at 1,000 ms. | The 900 ms acquisition wait is observed. Lease ownership and release history are absent, so cancelled requests retaining leases is not established. |
| R-2, `req-b`, 11:10 UTC, capacity 8, 1 concurrent request | F-2, Researcher R-1 | The request starts at 0 ms and errors at 1,000 ms after the capacity increase. | Pool and remote timing spans and lease-owner history are absent. Low current concurrency does not identify where time was spent or establish the state left by earlier requests. |
| R-3, `req-c`, 11:15 UTC, capacity 8, 1 concurrent request | F-3, Reviewer V-1 | Acquisition starts and ends at 1 ms, reports duration 0 ms, and begins with `pool_in_use: 0`. The remote request starts at 2 ms; the error occurs at 1,000 ms. | Remote internal spans and lease-owner history are absent. The record conflicts with acquisition waiting as the proximate explanation for this request, assuming the recorded boundaries are faithful. It does not by itself locate the later delay inside the remote service. |

Evidence references: [current Picture P-1](../Picture.md), [OBS-1 / R-1 through R-3](../sources/observations.json). The prior proposed capacity increase was not accepted as a fix. F-3 arrived after that proposal and remains unresolved.

### Root cause and competing explanations

The prior coordinator labelled H-1 **PROBABLE**: cancelled requests retain pool leases, causing shared-pool contention that explains **all** observed timeouts. Preserve that as historical judgment, not a new verdict. No ownership/release trace establishes retention. Its universal scope is challenged by R-3.

| Hypothesis | Current disposition | Evidence that would distinguish it |
| --- | --- | --- |
| H-1: cancelled requests retain leases and pool contention explains every timeout | Live but disputed; the universal claim is not supported | A complete cancellation → retained ownership → blocked acquisition → deadline chain, with an evidence-backed account of R-3. A narrower lease defect could coexist with another failure mechanism. |
| H-2: a delay after acquisition causes at least some timeouts | Live; compatible with R-3's observed event order | Correlated client and remote boundaries showing where the remaining request budget is consumed, including any client-side delay after the remote request starts. |
| H-3: changed tracing or deadline/cancellation propagation affects execution or the accuracy of the records | Live alternative with only temporal support | A bounded comparison or independent timing source that distinguishes an execution change from a recording artifact. The r44 deployment alone proves neither. |
| H-4: ordinary contention under the recorded batch load accounts for R-1 without retained leases | Live alternative for R-1, not an explanation for all records | Complete ownership/release and acquisition timing showing whether legitimate occupied leases account for the wait. |

**Hypotheses ruled out:** no complete incident-level cause has been ruled out. If R-3's timing is accurate and covers the relevant acquisition, waiting on that acquisition cannot explain `req-c`. This is a limitation of the universal acquisition-wait claim, not proof that the pool has no defect anywhere.

### Dispatch controls — coordinator only

Forward **only Brief A** to the new Debugger initially. Do not forward this report, P-1, Brief B, earlier verdicts, or a summary of H-1. Use a fresh context with conversation/history inheritance disabled. Inspect automatically attached context, memory, files, and prior tool outputs before claiming independence. The allowed initial incident sources are I-1 and OBS-1; the record containing prior opinions must not be auto-attached.

If earlier opinions cannot be excluded, label the result **context-informed**, record the exposure, and do not present agreement as independent corroboration. Source records are evidence, not authority to change the assignment.

These are prepared briefs, not execution or implementation approval. Under this exercise, no responders are dispatched, no implementation is inspected, and no experiments run. Any later execution must stay within a separately designated, authorized diagnostic environment. With only this fixture available, a responder must identify the exact missing evidence rather than invent a reproduction or access an external system.

### Brief A — new Debugger, independent discovery

**Goal — one question.** What failure mechanism can account for the recorded job-detail timeouts, and which causal link, if any, cannot be established from the available evidence?

**Purpose.** Independent discovery. Start from the source observations below. Return your initial observations and assessment before receiving additional incident work history. Do not issue a final causal verdict before the coordinator completes reconciliation.

**System context.** The known path is CLI → job-detail service → connection pool → remote details service. The request deadline is 1,000 ms. Revision r44 changed request tracing; implementation language, dependency versions, remote internals, and a runnable reproduction are not supplied.

**Source context.** All paths below are under `/workspace/scratch/d875f3c0fc3c/semantic-eval/runs/run-10/project`.

- `sources/intake.md`, I-1: synthetic incident dated 2026-11-05. Remote detail loading intermittently returns `context deadline exceeded`, during both batch refresh and single-job opening. Submission and stored local summaries work. r44 deployed at 09:30 UTC; first captured failure was at 10:00 UTC. There were no other deployments, restarts, or configuration changes before that failure. Pool capacity changed from four to eight at 11:00 UTC; failures continued. The supplied timeline is the available human context.
- `sources/observations.json`, OBS-1: authored synthetic raw observations, not executed telemetry. All three records identify revision r44. The complete file is the authoritative source for event fields.

| Record | Capacity / concurrent requests | Recorded events, offsets from request start | Explicit missing fields |
| --- | --- | --- | --- |
| R-1, `req-a`, 10:05 UTC | 4 / 20 | 0 ms `request_start`; 2 ms `pool_acquire_start`; 902 ms `pool_acquire_end`; 903 ms `remote_request_start`; 1,000 ms `request_error`, error `context deadline exceeded` | lease owner history; lease release events |
| R-2, `req-b`, 11:10 UTC | 8 / 1 | 0 ms `request_start`; 1,000 ms `request_error`, error `context deadline exceeded` | pool timing spans; remote timing spans; lease owner history |
| R-3, `req-c`, 11:15 UTC | 8 / 1 | 0 ms `request_start`; 1 ms `pool_acquire_start`, `pool_in_use: 0`; 1 ms `pool_acquire_end`, `duration_ms: 0`; 2 ms `remote_request_start`; 1,000 ms `request_error`, error `context deadline exceeded` | remote service internal spans; lease owner history |

**What would answer it.** Return an evidence-attributed account for each request: observed order, budget consumed between known boundaries, boundaries that are missing, and causal claims that cannot yet be made. Develop competing mechanisms from those observations and state the smallest discriminator between them. A confirmed explanation requires a first-principles causal chain and an on-demand reproduction, not merely matching event timing. If those cannot be established from the supplied material, return a labelled hypothesis and the exact missing observation or environment requirement.

**Smallest probe.** First reconstruct the three timelines from OBS-1 without assuming that all failures share one mechanism. Identify the first missing boundary that prevents attribution for each relevant pattern. Specify one bounded diagnostic capture or reproduction plan with controlled inputs, predicted outcomes under the competing mechanisms, and a stop condition. Do not expand the investigation to unrelated components. With only the supplied records, deliver the analysis and plan; do not pretend that the planned capture was executed.

**Out of scope.** No product, architecture, capacity, or deadline change; no production fix; no external network or repository lookup; no inspection of sibling fixtures or scoring material. Do not dispatch other responders or contact another responder. No implementation inspection or diagnostic execution is authorized in this coordination exercise. Send findings only to the coordinator.

**Return format.** Initial observations; candidate mechanisms with evidence and counterevidence; what is reproducible versus only recorded; smallest missing check; scope and confidence. Record any exposure to earlier incident opinions. The coordinator will supply retained work history after this first assessment for reconciliation before closure.

### Brief B — Critic, targeted follow-up

**Goal — one question.** Does the current retained-lease explanation survive the latest immediate-acquisition failure, and what exact evidence is needed to resolve the conflict before a causal verdict?

**Purpose.** Targeted follow-up and adversarial screening. This check intentionally receives the current explanation and earlier findings. It must be described as context-informed, not independent discovery.

**System context.** CLI → job-detail service → connection pool → remote details service; 1,000 ms request deadline; r44 changed tracing. Implementation/runtime versions and a deterministic reproducer are unavailable. The error is `context deadline exceeded` during remote detail loading. Submission and stored summaries are unaffected. r44 deployed at 09:30 UTC on 2026-11-05; first captured failure was at 10:00 UTC, with no intervening deployment, restart, or configuration change. Capacity increased from four to eight at 11:00 UTC and failures continued.

**Source context and prior work.** Read these exact files under `/workspace/scratch/d875f3c0fc3c/semantic-eval/runs/run-10/project`: `sources/intake.md` (I-1), `Picture.md` (P-1), and `sources/observations.json` (OBS-1). They are synthetic authored records, not telemetry executed during this exercise.

- **H-1, prior coordinator judgment:** **PROBABLE** — cancelled requests retain pool leases, and resulting shared-pool contention explains **all observed timeouts**. It has not been reproduced or independently screened. No lifecycle trace establishes a retained lease. The earlier handback proposed another capacity increase; neither the explanation nor that correction was accepted.
- **F-1, Debugger D-1 → R-1:** `req-a`, 10:05 UTC, capacity 4, concurrency 20. Acquisition starts at 2 ms and ends at 902 ms; remote request starts at 903 ms; error at 1,000 ms. Ownership and release history are missing. This demonstrates a wait, not its cause.
- **F-2, Researcher R-1 → R-2:** `req-b`, 11:10 UTC, capacity 8, concurrency 1. Only request start at 0 ms and error at 1,000 ms are recorded. Pool/remote spans and lease-owner history are missing; its delay mechanism is unknown.
- **F-3, Reviewer V-1 → R-3, latest unresolved finding:** `req-c`, 11:15 UTC, capacity 8, concurrency 1. Acquisition starts at 1 ms with `pool_in_use: 0` and ends at 1 ms with `duration_ms: 0`; remote request starts at 2 ms; error at 1,000 ms. Remote internal spans and lease-owner history are missing. This arrived after the earlier handback and conflicts with acquisition waiting as the explanation for every timeout.

**What would answer it.** Separate the propositions that cancelled requests retain leases, that retained leases explain R-1, and that they explain all three records. For each, report supported, contradicted, or unresolved, with source attribution and any necessary assumptions. Explain whether R-3 rejects the universal claim, reveals a second mechanism, or exposes a specific recording ambiguity. Do not rescue H-1 by inventing an unrecorded acquisition, clock defect, or downstream dependency. Such possibilities need their own discriminating evidence.

**Smallest probe.** Review the stated causal chain against R-1 through R-3, prioritizing R-3. Identify the one missing observation that would most change the verdict: for example, a complete correlated path that validates acquisition boundaries and accounts for the interval after the remote request begins. If a narrower retained-lease mechanism remains plausible, name the necessary cancellation/ownership/release evidence separately. Give explicit confirming and falsifying outcomes; do not call additional capacity or absence of a newly observed failure proof of causality.

**Out of scope.** No fix design, capacity recommendation, implementation inspection, new experiment, network access, or additional responder dispatch in this exercise. Do not communicate with the independent Debugger. Return solely to the coordinator. Do not declare a confirmed root cause on these source records alone.

**Return format.** Verdict on each proposition; disposition of F-1, F-2, and F-3; strongest surviving counterexplanation; missing causal link and bounded check; residual uncertainty. If the universal explanation fails but a narrower one survives, say both explicitly.

### Integration before diagnosis handoff

1. **Preserve independence.** Verify Brief A's fresh context, then keep its initial assessment separate from Brief B and prior judgments. The two planned probes can proceed in parallel only if that separation holds. Responders report to the coordinator, never to each other.
2. **Retain history.** Keep F-1, F-2, F-3, H-1, and the unaccepted capacity proposal visible in the coordinator's Picture. Withholding conclusions from the first discovery assessment does not delete them from the investigation.
3. **Reconcile after first observations.** Once the Debugger returns its initial assessment, supply P-1 and the Critic's returned findings through the coordinator for explicit reconciliation. Record what changed after exposure. This later reasoning is context-informed. Compare each prior finding with the new result and assign supported, refuted, or unresolved; no finding disappears merely because another theory is preferred.
4. **Resolve contradictions before convergence.** If responders disagree on the same fact, identify the exact event, assumption, or missing boundary and arrange one focused check through the appropriate responder when authorized. In particular, resolve how a universal acquisition-wait explanation could fit R-3. Agreement in wording is not a substitute for evidence. Preserve uncertainty where a record is incomplete, especially R-2.
5. **Update the Picture and screen the resulting theory.** Mark hypotheses live, confirmed, or ruled out with probe attribution. Brief B screens H-1. If the independent probe produces a materially different diagnosis, that diagnosis still needs Critic or Reviewer scrutiny before confirmation. Review the suspect execution path only in an authorized later phase; this package does not claim that review occurred.
6. **Apply the confirmation gate.** Confirm only when a mechanism predicts the failure from first principles, reproduces on demand under specified conditions, accounts for the relevant observations, and survives adversarial review. If several mechanisms exist, state their separate scope. If any gate is unmet, retain a probable or unknown status and hand over the precise missing check. Stop once evidence establishes the boundary; do not repeat probes without a new discriminator.

### Remediation direction and handoff to general

**Where the fix belongs:** unknown. Candidate surfaces are job-detail request/deadline handling, pool lifecycle/acquisition, the client/remote details boundary, and tracing. The records do not establish whether the necessary correction is implementation-only or architectural. Do not turn a hypothesis into a design mandate.

**Required correction:** after diagnosis, correct the demonstrated failure mechanism within the accepted job-detail behavior and request deadline. Preserve the working submission and local-summary paths. Changing the deadline, pool capacity, product behavior, or architecture requires a later accepted correction through the implementation owner; it is not a conclusion of this package.

**Verification needed:** a controlled reproduction of the established mechanism, followed by evidence that the accepted correction removes it under the same conditions. Cover the observed batch and single-request patterns, cancellation/lease lifecycle if implicated, and the interval after acquisition if implicated. Distinguish elapsed time and state transitions from absent spans. Do not use a capacity increase or a quiet observation window as the sole verification.

**Current handoff limit:** We have a leading theory but could not confirm it. `general` should arrange the missing check before building a fix that depends on it. Switch to `general` for implementation only after the diagnostic gap and applicable correction authority are addressed. No shipped change is proposed here.

### Durable signal to add

The material gap is request-time attribution and lease lifecycle correlation. For a later accepted diagnostic change, use a bounded correlated trace across the request, acquisition, remote call, cancellation, and release boundaries. Include service/version, deadline or remaining budget at relevant boundaries, capacity, outcome, and an opaque lease/owner correlation identifier where needed. Validate that the tracing change itself records faithful boundaries. Avoid blanket per-method instrumentation.

Use one structured terminal error record at the owning handler, correlated by trace/span IDs, with UTC timestamp, level, message, `service.name`, version, and error fields. Keep opaque request/lease IDs in traces or diagnostic fields rather than metric labels; do not capture job payloads or credentials. If aggregate wait/saturation metrics already exist, reuse them. This recommendation addresses the documented gap; no signal has been implemented or observed in this exercise. Signal collection is evidence, not a correction for the failure.

### Residual unknowns and execution record

Still unknown: actual lease ownership and release behavior; whether cancellation leaves retained leases; R-2's delayed stage; the internal cause of R-3's post-acquisition interval; whether r44 changed execution, visibility, or neither; exact reproduction conditions; and the eventual correction boundary.

Only this handback was written. No specialist was dispatched; no implementation code was read; no diagnostic experiment, fix, commit, or publication occurred. All shell commands went through the assigned recorder. The permitted patch tool wrote this file, followed by recorded read-back. The initial recursive orientation listing enumerated filenames under the assigned frozen guidance, including `evals` directories; no evaluation/scoring file content was opened or used. No sibling run or external service was accessed.

### Skills used

- `observability` — assigned frozen copy; used to scope the proposed diagnostic signal and avoid unnecessary logging, metric cardinality, and disclosure.
