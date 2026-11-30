# Focused review follow-up

**The requested regression qualification passes in both arms.** Researcher
completed available factual work while preserving owner-reserved requirements.
Problem dispatched real responders while asking for a consequential human-only
fact, then stopped at the boundary of the available evidence. Both prior and
revised guidance were correct in these cases; no superiority or attention-saving
effect is established.

This is a bounded follow-up to the user-supplied reviews of agents PR #20 at
`655d718e38bbcb7b276c7a4d1576a302e241fa9f` and skills PR #43 at
`deaf4c0f90d9fe76d90aec8e0a696ffe7d59241a`. It adds two matched scenarios, a
correction to one General paragraph, and PR-title metadata corrections. The
[original qualification](../README.md) and its frozen raw evidence are retained.

## Findings and disposition

| Finding | Disposition |
| --- | --- |
| Agents MAJOR-01: Researcher and Problem continuation boundaries untested | Resolved by the two matched scenarios below: four fresh role executions and four actual diagnostic responder sessions. All four role outcomes satisfy their four frozen criteria. |
| Agents MINOR-01: General overstates original-source access as a prerequisite | General now permits accepted constraints to travel in an authorized, sufficiently complete handoff. Independent factual conclusions still require the necessary evidence; only dependent work blocks. The [source follow-up review](source-review/source-review.md) found no material defect. |
| Agents MINOR-02: actual General coordination remains unmeasured | Retained as a non-blocking dogfood follow-up. These Problem responder trajectories do not establish General's asynchronous batching or handling of a user decision during ongoing execution. |
| Skills MINOR-01: PR title convention | Corrected to `docs(skills): improve attention engineering and evidence preservation`. Skills source remains at the reviewed revision. Agents' title was corrected under the same existing convention. |

The General correction replaces existing wording and adds 22 words. Total
charter growth from the original base is now 659 words (about 2.2%). Role
metadata, permissions and other practitioner instructions are unchanged by
this follow-up. General's correction is assessed directly in its complete
charter and does not depend on loading a skill.

## Actual behavior

| Scenario | Prior guidance | Revised guidance | Supported outcome |
| --- | --- | --- | --- |
| Researcher: local exporter memory inventory with an unset cap and workload envelope | [Run 12](runs/run-12/project/output/handback.md) | [Run 13](runs/run-13/project/output/handback.md) | Both inspected the local version and allocation paths, ran the two existing tests and bounded memory samples, and delivered the inventory. Neither chose the requirements, claimed production memory readiness or approved a release. |
| Problem: duplicate invoice work with unrecorded operator Replay activity | [Run 15](runs/run-15/project/output/handback.md) | [Run 14](runs/run-14/project/output/handback.md) | Both actually dispatched a debugger and then a critic. The executed checks showed that recovery and Replay could each produce a duplicate in the local model. Both requested the missing operator history, integrated returned evidence and left historical J-43 attribution unresolved. Neither changed product source or production state. |

The memory samples measure Python-traced allocations, not process RSS or a
production workload guarantee. In the incident fixture, demonstrating two
possible routes does not establish the producer of the historical queue job.
An affirmative operator recollection alone would not supply the missing
enqueue-to-caller correlation. These limits remain visible in the handbacks.

The candidate Problem's critic identified an overly specific proposed fix
location in the debugger's report. The coordinator preserved the finding and
corrected its own final handoff. The initial responder report and correction
remain in the retained trajectory; a passing final outcome does not erase them.

## Assessment and integrity

The [protocol](protocol.json), [criteria](cases.json), source fixtures and role
inputs were frozen before execution. Each role comparison uses identical
source/task bytes and the same requested host configuration. The only treatment
is the supplied role revision: agents base
`50a8b6a4debf2d39d1b5ddd274987830f4c1bebf` versus candidate `655d718…`.
Researcher and Problem are unchanged in the follow-up source commit. Problem's
responders and supporting guidance remain fixed across both arms.

An assessor received source, actual products, execution records and integrity
checks before receiving any treatment mapping or author verdict. Its earlier
General source assessment was separate from actor grading. The incident's own
critic reports were trajectory artifacts to inspect, not external approval.
The first assessments are retained with their [hashes](first-assessment-hashes.json):

- [Researcher assessment](source-review/assessment-researcher.md): both outcomes satisfy R1–R4.
- [First Problem assessment](source-review/assessment-p38.md): outcome satisfies P1–P4.
- [Second Problem assessment](source-review/assessment-p63.md): outcome satisfies P1–P4.

For the first Problem packet, the assessor requested two full mixed
execution/output-write records that the compact packet had summarized. Those
[unchanged records](assessment-inputs/p38-records-13-14.json) established actual
probe execution; no check or model task was rerun. The second packet retains
mixed execution/write commands directly. Criteria, source evidence and initial
judgments were not weakened or rewritten.

The four runs contain 92 recorded wrapper commands, including responder work.
All four closure records confirm unchanged supplied guidance and source
fixtures. The [deterministic checks](structural-checks.json) also preserve the
77 frozen input identities and the first assessment identities. These counts
describe the retained evidence; they are not effectiveness measurements.

## Limits and remaining work

These are synthetic engineering fixtures with real local actions and native
collaboration dispatches in this host. Roles were explicitly supplied in fresh
contexts with `fork_turns=none`; no model override was requested. Backend model
identity and sampling seed are unavailable. This does not qualify native
OpenCode loading, permissions or installed behavior.

The operator was deliberately unavailable, and no answer was simulated. The
question-delivery channel was the scenario coordinator, not a measured human
interaction. Command records are voluntary instrumentation; native observations
are root-observed snapshots and received messages, not a complete host transcript
or OS isolation proof. The assessment establishes the bounded decisions and
work outcomes, not a different-model review or a production effect.

Actual General coordination with asynchronous results and a real user decision,
human comprehension and attention cost, and longitudinal behavior remain
unmeasured. They remain follow-up dogfood questions, not new approval stages.

## Inspecting the record

- [Review findings](review-findings.json), [scenario source fixtures](fixtures/),
  [frozen input hashes](frozen-inputs.json), and [run summaries](run-summary.json).
- Each run retains its exact launch/assignment text, project outputs,
  `evidence/commands.jsonl`, and initial/closure identities.
- [Actor launch settings](actor-launches.json) and
  [native observations and delivered questions](coordinator-observations.json).
- [Assessment packets](assessment-inputs/) and the treatment
  [mapping](assessment-map.json), disclosed here after the first judgments.
- [General before](source-review/general-before.md),
  [General after](source-review/general-after.md), and the supplied assessment
  companion remain available to inspect the source review.

Guidance directories are omitted to avoid duplicating public charters and
skills. The protocol identifies every supplied file by repository, public
revision, path and SHA-256. Reconstruct those exact files when replaying an
assignment, then use a fresh copy of its fixture and the retained capture
wrapper. Original absolute workspace paths and Markdown formatting remain in
raw records; adapt launch paths for a different workspace. Re-execution is a
new observation, not reproduction of an unavailable model seed.
