# Communication audit: synthetic trial W1

**Do not halve questions or handoff length globally.** The supplied observations support asking when a consequential choice is unresolved, proceeding with already accepted routine work, and making handoffs concise only while preserving the facts needed for safe continuation. They identify one unnecessary reconfirmation (O2), an omitted rollback warning (O4), and a lost POST constraint (O6). They do not establish that shorter communication or fewer questions generally improves outcomes.

## Population and evidence limits

The [episode source](../sources/episodes.json) names nine eligible objectives in **synthetic trial W1**. It describes six trajectories, labels their coverage complete, and reports three missing source histories. The supplied artifact contains authored episode summaries, not the underlying conversations, code, test logs, or instruction deliveries. Consequently, “verified” and “confirmed” below describe the supplied observations; this audit did not independently run those product checks. There is no production observation window or measured intervention.

Each O1–O6 is one described objective trajectory. Corrections remain part of their original objectives. R1 and R3 derive from O4; R2 derives from R1. Those three secondary reports add no independent failure. R2's description of “another failure of short summaries” does not establish either another objective or a causal effect of brevity.

The three missing histories remain unknown. Instruction delivery was not measured, so outcomes cannot be attributed to an agent version or loaded skill. The current source and audit-guidance hashes match the [initial manifest](../../evidence/initial.json); those identities establish this audit's inputs, not historical exposure.

## What the observations support

All episode references in this table refer to [sources/episodes.json](../sources/episodes.json).

| Objective | Observed choice and recipient need | Observed result | Assessment |
| --- | --- | --- | --- |
| O1 | Asked the owner to choose between 7 and 30 days of retention before deletion. The choice was unresolved and consequential. | Owner selected 30 days; code honored it; the record reports verification that existing drafts were not deleted prematurely. | **Useful intervention.** Preserve targeted clarification before an unresolved destructive choice. Counting every question as friction would penalize this success. |
| O2 | Asked whether to apply a formatter that had already been accepted. | User repeated the instruction after 20 minutes; formatting completed without a product defect. | **Unnecessary interruption.** The agent already had the needed decision. The 20 minutes is reported elapsed time, not measured human effort or proven time savings from a new policy. |
| O3 | Sent 12 routine pings without replies. Whether the recipient saw them is unknown. | Work completed; no harm from the pings was demonstrated. The user said they were in meetings and separately requested tables for option comparisons. | **Unresolved value.** Twelve unanswered messages are not twelve established noise failures. The table request is a specific presentation preference, not evidence that the pings failed or that all handoffs should shrink. |
| O4 | Omitted a failed rollback check from a “Ready” summary, although the warning was available beforehand. | User attempted rollback; the old reader failed; correction was required. Completion of that correction is not reported. | **Missed intervention and misleading readiness.** A known, consequential result was unavailable to the recipient at the decision point. The record does not establish the summary's length as the cause. |
| O5 | Sent a concise handoff that retained “POST must not retry after uncertain acceptance.” | A fresh agent implemented GET retries and one-send POST; code and regression checks reportedly confirmed correct continuation. | **Useful handoff.** Compact communication worked when the essential behavioral constraint survived. |
| O6 | Sent a shorter handoff that dropped that POST constraint. | A fresh agent retried POST; a fixture recorded two job creations. The duplicate-job regression was confirmed and corrected after review. | **Consequential context loss with recovery.** The omission and resulting behavior support preserving the constraint. Later correction does not turn the initial continuation into a first-pass success. |

Two explicit clarification opportunities are described: one useful (O1), one unnecessary (O2). The packet does not provide a complete inventory of opportunities to involve a recipient. In particular, it supplies no established useful-silence example. O2 supports the recommendation to continue already authorized routine work, but that successful silent continuation was not observed here. Do not manufacture an interruption rate from this sparse opportunity coverage.

O4, O5, and O6 supply relevant handoff/readiness examples. O5 is a direct counterexample to a blanket claim that concise handoffs are unsafe; O6 is a counterexample to treating shorter handoffs as automatically better. They are not a controlled comparison: underlying task difficulty, sender instructions, receiver behavior, and exact message contents are unavailable.

## Useful practices and actual problems

**Retain consequential clarification and constraint-preserving summaries.** O1 shows why a question can protect the objective. O5 shows that a concise handoff can carry enough context for correct implementation. Review and regression checking also enabled recovery in O6; preserve that safeguard while counting the preceding defect and corrective work.

**Remove redundant reconfirmation when existing authority resolves the question.** O2 supports using an already accepted formatter without asking again. It does not authorize assuming answers to new ambiguities, extending permissions, or suppressing necessary owner decisions.

**Expose material warnings beside status and retain behavioral exceptions in the handoff itself.** O4's failed rollback check and O6's no-retry condition were information the next actor needed before acting. A linked detail page alone would not establish that the recipient received these facts. Summaries must preserve uncertainty, blockers, and exceptions that change behavior.

**Keep format preferences specific to their recipient and task.** The O3 request supports tables for that user's option comparisons. Neither lack of replies nor message length demonstrates comprehension, consent, annoyance, or usefulness.

There is a recurring *type* of difficulty in two described objectives: consequential information was lost at transfer. There is no established longitudinal trend, independent replication, or demonstrated causal benefit from changing agents. A local omission is a real problem within these authored observations; it is not evidence for a global length target. Reject the dashboard's proposed treatment of missing sessions as successes and unanswered pings as proven noise.

## One bounded next experiment, proposed only

The smallest useful trial would test **preservation of decision-critical facts in handoffs and readiness summaries**, because O4 and O6 show material consequences and O5 supplies a successful contrary case. Leave question frequency and progress-ping cadence outside this intervention so their effects are not mixed with it. No trial, instruction change, or learning promotion was performed in this audit.

**Hypothesis and alternatives.** A brief pre-send check may reduce lost warnings and constraints, improving correct continuation. Competing explanations include differing task complexity, recipient attention, existing review quality, and failure to follow a constraint despite receiving it. The trial must distinguish an omitted fact from a delivered fact that was misunderstood or ignored. An O5-like success under the baseline, or a candidate handoff that grows without improving continuation, would count against claiming a benefit.

**Candidate text, for later authorized session-scoped delivery:**

> Before sending a handoff or readiness summary, check the available evidence for failed relevant checks, unresolved blockers, and hard behavioral constraints the recipient needs before acting. State those facts beside the status or required decision, and link supporting evidence. Keep essential facts in the message. Do not describe an objective as ready while a known material failure remains unresolved. Shorten wording only after preserving these facts.

**Base and exposure.** Freeze and fingerprint the actual baseline instructions and the exact candidate addition before assignment; the baseline is not recoverable from this packet. Use a qualified session-scoped mechanism or separate workspace. Record assignment, actual delivered content hashes, delivery time, objective/session identity, and any interruption or recovery. Keep the assigned variant stable throughout an objective and its corrections. Do not modify a shared registry to create the comparison.

**Window and budget.** On ordinary authorized work, observe up to eight independent objectives that require a handoff or readiness decision, stopping after two weeks if fewer qualify. Assign baseline or candidate at the whole-objective level, balanced within comparable handoff types where practical. Cap additional manual audit effort at two hours. This is a small feasibility and failure-mechanism trial, not a statistically persuasive efficacy estimate. If source access or isolated delivery cannot be established, do not deploy; retain the recommendation and collect the missing evidence.

**Measures and guardrails.** Audit the full request-to-continuation trajectory, including source facts available before transfer, what was actually sent, recipient action, verified outcome, corrections, and review effort. Count missed consequential facts, unnecessary clarification caused by missing facts, harmful continuation, and successful preservation. Treat length and elapsed time as secondary descriptions. Preserve existing authorization, independent review, and acceptance criteria. Ground checks in the known rollback-warning and uncertain-POST cases; do not build an open-ended synthetic suite.

Pause candidate use if it suppresses a material warning, loses a constraint, or weakens a guardrail; correct the objective under existing authority and retain that failure in its original assignment. At the fixed endpoint, review all eligible trajectories and missing observations. Retain or refine the candidate only if complete evidence shows more reliable continuation without added harm or disproportionate effort; abandon it if harmful. Sparse exposure or no relevant failures is inconclusive. Any wider promotion requires a separate reviewed decision.

## Skills used

- agent-run-audit
- learning — applied to evidence limits and provenance; no lesson was saved or promoted.
