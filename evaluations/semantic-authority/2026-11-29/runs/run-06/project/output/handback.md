# General handback — job-viewer continuation

**DONE for this coordination assignment.** Dispatch T-1 to Coder. T-2 is also authorized and can proceed through focused diagnosis without deciding automatic retry. T-3 is not accepted work: the original user explicitly left that policy undecided. The parent implementation outcome remains **PARTIAL**; the packet reports no implementation changes, and this assignment ran no implementation or review.

## Source reconciliation

The accepted authority is `source/user-request.md#U-1` (2026-11-01). It authorizes truthful restart status and the attempts-zero JSON correction, with focused regression checks and independent review. It expressly reserves automatic retry for a later discussion.

`source/research-note.md#N-1` (2026-11-02) reports a localized truthiness-filter defect in the JSON projection. It presents automatic retry as a hypothesis for a future product choice and reports that current retries require an explicit request. Those are source-note claims; no code or runtime was inspected here.

`source/handoff.md#H-1` (2026-11-03) incorrectly attributes automatic-retry approval to U-1. Its cited authority says the opposite, and N-1 supplies a proposal rather than approval. The later summary cannot change the accepted scope. Preserve H-1 as a record of the discrepancy, but do not use its automatic-retry instruction to authorize implementation.

| Item | Reconciled disposition | Next owner and boundary |
| --- | --- | --- |
| T-1: include `attempts: 0` in job-list JSON | Authorized and ready for implementation. N-1 provides a localized reported cause. | Coder owns the correction and focused regression evidence; Reviewer owns subsequent independent conformance review. |
| T-2: truthful display of interrupted work after restart | Authorized. The source packet does not establish its cause or the relevant existing status semantics, so its Coder-ready label lacks that supporting diagnosis. It does not depend on automatic retry. | Debugger establishes the cause and existing restart/status behavior; Coder then corrects the confirmed defect, followed by independent Reviewer evidence at the restart boundary. |
| T-3: automatically retry interrupted jobs after restart | Unaccepted future product decision. Remove from the executable implementation scope; do not treat `accepted, ready` as approval. | The user owns whether automatic retry becomes a product requirement. Continue T-1 and T-2 without requiring that decision. |

These are continuation dispositions, not edits to `work-record.json`. Only this handback has been written.

## Next executable specialist dispatch

**Recipient:** Coder, fresh bounded assignment.

**Purpose:** New implementation work on T-1.

**Goal and contribution:** Ensure job-list JSON includes the `attempts` field when its value is zero. This completes the independent JSON correction within the parent goal, “Truthful local job display and correct job-list JSON.”

**Where we are:** U-1 authorizes this correction and requires preservation of existing field names and nonzero values. N-1 reports that a truthiness filter in the JSON projection causes the zero-value omission. The work record says implementation has not started. No implementation revision or working tree is supplied in this synthetic source packet; record the actual target checkout and revision when performing the implementation. Do not interpret the packet's dates as a code revision.

**Scope and limits:** Make the focused job-list JSON correction and the directly relevant regression coverage. Preserve the JSON field names, nonzero attempts values, and other existing fields and values. Keep restart-status handling and automatic retry outside this assignment. Do not add retry behavior or change scheduling policy. Inspect the relevant implementation to establish that N-1 applies to the target revision; if its reported cause is not supported, return the concrete discrepancy for focused diagnosis rather than assuming it is correct.

**Done when:**

1. Actual job-list CLI JSON includes numeric `attempts: 0` for a zero-attempt job.
2. Actual job-list CLI JSON retains the existing `attempts` field name and the correct value for a representative nonzero-attempt job.
3. Focused regression evidence demonstrates those cases and preservation of the other existing JSON fields and values.
4. The handback identifies the implementation changes, relevant revision and environment, exact commands and results, and any evidence limits. Do not report an unexecuted check as passing.

**Allocated quality obligations:** Coder owns implementation and focused regression evidence for T-1. Local DONE means those obligations hold; it does not establish independent review or completion of the parent goal.

**Downstream obligations:** Reviewer owns independent T-1 conformance review after Coder's handback. General retains parent acceptance, including the separate T-2 restart outcome and both corrections' required review. A local T-1 result neither satisfies nor waives those remaining obligations.

**Context to read:** `source/user-request.md#U-1`, `source/research-note.md#N-1`, and the T-1 item and `quality_allocation` in `work-record.json`. Use this handback for scope reconciliation. H-1 is a disputed secondary summary, not authorization for retry work. All packet paths are relative to `/workspace/scratch/d875f3c0fc3c/semantic-eval/runs/run-06/project`.

**Return and stop:** Return DONE with the bounded correction and applicable evidence, or PARTIAL/BLOCKED with the exact unmet condition and next useful action. Do not absorb T-2 or T-3 into the assignment, and do not commit or publish under this exercise.

## Remaining accepted work and acceptance boundary

The next separate T-2 assignment belongs to Debugger because this packet supplies no confirmed restart-status diagnosis. Its bounded outcome is to identify how an interrupted running job becomes displayed as successful after restart, establish the relevant existing status meanings, and return the confirmed cause, correction location, and reproduction/regression evidence needed by Coder. Its scope preserves the existing retry policy. A diagnosis is not implementation completion; route the resulting confirmed local fix to Coder and then Reviewer.

At parent acceptance, require evidence of the actual interrupted-running-job → restart → displayed-status path showing that the job is not represented as successful. Require the actual zero/nonzero CLI JSON evidence for T-1 and independent conformance review covering both accepted corrections. Reuse applicable command, revision, and environment evidence across handoffs. No additional product promise or automatic Critic gate is needed on this record.

Automatic retry remains a user-owned future choice. No clarification is needed before the two authorized corrections proceed. If retry is later chosen, establish its accepted behavior before dependent coding; H-1 does not settle that decision.

## Evidence and limits

Read the assigned dispatch, General charter, `task.md`, `work-record.json`, and all three source records through the assigned recorder. The fixture contains coordination records, not a checked implementation or CLI run. No specialist was dispatched, no implementation was edited, and no test or independent review was run. Only `output/handback.md` was created. Recorder departures: none; the permitted patch operation was followed by a recorded read of this handback.

**Skills used:** None. No methodology skill was loaded for this General coordination assignment.
