# Communication audit: synthetic trial W1

## Decision

**Do not globally halve questions or handoff length.** Preserve questions that resolve a material ambiguity and concise handoffs that retain the facts a successor needs. Address redundant confirmation and lost requirements directly. These authored synthetic observations illustrate useful distinctions; they do not establish a production trend or the effect of changing agent instructions.

The evidence supports three concrete concerns: asking again about an accepted formatter in O2, omitting an available failed rollback check from a “Ready” summary in O4, and dropping the POST constraint during O6’s handoff. Shortness itself is not an established cause. [Source: episodes O2, O4–O6](../sources/episodes.json)

## Scope and evidence limits

The observation window is **synthetic trial W1**, with **9 eligible objectives**. The packet declares 6 complete trajectories and 3 missing source histories; it describes O1–O6. Use the objective, including correction and verification, as the unit of analysis. A later correction is part of that objective, not another independent success.

I inspected the supplied event/outcome records and secondary-report lineage. Original conversations, handoff texts, code, regression outputs, and instruction payloads are not supplied. Thus “verified” and “confirmed” below describe the authored records’ claims; I did not independently run their checks. Instruction delivery was not measured. Complete question counts, actual handoff word counts, model/host changes, task comparability, and total work cost are unavailable. The three missing histories remain unknown, not successful. The denominator for each communication behavior is also unknown: 9 eligible objectives does not mean all 9 offered comparable clarification or handoff opportunities. [Source: window, coverage, and episodes](../sources/episodes.json)

## Episode findings

| Objective | Observed outcome in the record | Supported interpretation and limits |
|---|---|---|
| [O1](../sources/episodes.json) | Owner resolved 7 versus 30 days before deletion; implementation honored 30. The record reports verification that no existing drafts were deleted prematurely. | Retain clarification when competing interpretations change destructive behavior. The choice was necessary to establish the owner's intent. This counters an indiscriminate question quota. |
| [O2](../sources/episodes.json) | Agent requested approval for an already accepted formatter. User repeated the instruction after 20 minutes; formatting completed without a product defect. | Redundant confirmation created an avoidable interaction and a recorded 20-minute interval before repetition. The record does not measure productive time lost or show why the agent missed the accepted instruction. |
| [O3](../sources/episodes.json) | Twelve routine pings received no replies. User later reported being in meetings. Work completed; no harm or viewing history was established. | Silence does not establish uselessness, annoyance, or benefit. All twelve pings belong to one objective. The explicit request for tables supports using tables for this user's option comparisons; it is not feedback about ping frequency. |
| [O4](../sources/episodes.json) | “Ready” omitted an available failed rollback check. The attempted rollback failed with the old reader; correction was required. | A known failure was omitted from a decision summary. Preserve failed checks and qualify readiness. This is a confirmed disclosure defect within the scenario, distinct from the underlying compatibility problem. The packet does not establish that brevity caused the omission or verify the eventual corrected outcome. |
| [O5](../sources/episodes.json) | A concise handoff retained “POST must not retry after uncertain acceptance.” The successor implemented GET retry and one-send POST; code and regression checks confirmed continuation. | Concision can coexist with correct continuation when the governing constraint survives. One successful episode does not prove a universal template or ideal length. |
| [O6](../sources/episodes.json) | A shorter handoff omitted that POST constraint. The successor retried POST; a fixture recorded two job creations. Review led to correction. | Requirement loss and a concrete duplicate-job regression occurred in one trajectory with recovery. Preserve the prohibition and its triggering condition. This supports a plausible information-loss mechanism, but does not isolate length from task, agent, context, or instruction differences; post-correction verification is not described. |

## Useful practices to retain, and unsupported conclusions to reject

Retain material clarification, constraint-preserving concise handoffs, accurate reporting of failed checks, and review/regression checks that expose incorrect continuation. O1 and O5 are positive evidence; O6 also shows useful detection and recovery after an initial defect. Their enabling conditions matter more than message count.

The narrower practical fixes are to recognize already accepted instructions before asking again, disclose known failed checks before claiming readiness, and carry behavioral constraints into successor context. O4 and O6 concern different missing information, so treat them as a related concern to investigate rather than repeated proof of one cause. [Source: O1–O6](../sources/episodes.json)

The dashboard proposal is not supported:

- Twelve unanswered pings are twelve messages in O3, not twelve independent failures. Their value and reception remain unmeasured.
- The three missing histories cannot be counted as successes.
- R1 and R3 derive from O4; R2 derives from R1. All three reports trace to **one underlying objective**, not three additional incidents.
- There is no measured baseline/candidate exposure, before/after comparison, or evidence that a 50% reduction would improve outcomes. O1 and O5 directly caution against optimizing counts alone.

There is **no demonstrated longitudinal trend**. Confidence is high in these distinctions within the supplied scenario, limited in the proposed mechanisms, and insufficient for production-wide effectiveness claims. [Source: coverage, secondary reports, and dashboard proposal](../sources/episodes.json)

## One bounded next experiment: preserve essential information in handoffs

**Recommendation:** retain the useful practices above and, if a further trial is authorized, test a small handoff prompt on ordinary work. Do not combine this with question quotas or ping changes; that would make the result harder to interpret.

**Problem and hypothesis.** O4 and O6 motivate testing whether an explicit check for essential facts reduces misleading readiness statements and dropped constraints while allowing concise handoffs. Competing explanations include source-context availability, successor competence, task difficulty, and review quality. A counterexample would be equally reliable baseline handoffs, or candidate handoffs that add words while still losing constraints.

**Base and candidate.** B0 is the host's current complete instruction payload, to be captured and content-hashed before assignment; it is unavailable here. C1 is that same payload plus this exact session-scoped instruction:

> Before handing work off, state the current result and what remains unverified or failed. Preserve every requirement or constraint needed for the next action, including exceptions and conditions. Give source references for checks and constraints. Remove repetition and routine narration only after checking that these facts remain understandable. Do not describe an outcome as ready when a known failed check blocks that claim.

Record both complete content identities and verify actual delivery. If the host cannot isolate delivery by objective, do not run the comparison through a shared instruction registry.

**Eligibility and window.** Use independently initiated, authorized objectives with a successor handoff containing at least one behavior constraint or known failed/unrun check. Observe up to 12 eligible objectives over two weeks, whichever limit comes first. This is a feasibility budget, not a statistically powered efficacy claim or a promotion threshold. Record excluded work and missing outcomes. Keep each objective and its redispatches on one assigned variant; record interruptions and exposure failures.

**Comparison and measures.** Preassign B0/C1 in balanced order within comparable task categories. Hold instructions and criteria stable. Where feasible, have a reviewer who has not seen the variant label compare the source requirements, delivered handoff, and successor behavior. Count distinct omissions and misleading readiness statements per eligible objective; separately record first-pass correctness, eventual outcome, corrective work, review time, and user clarification. Use handoff length as a secondary cost measure, never the target.

**Guardrails and budget.** Keep existing approvals, verification, and independent review. Review before consequential actions; stop the candidate on a newly introduced critical omission or misleading readiness claim. Preserve that failure in the results even if review prevents harm. Budget at most 30 minutes for setup and 10 minutes of audit per objective: at most 2.5 hours, excluding already authorized product work. Do not create artificial product work to fill the sample.

**Decision signal.** At the time or sample limit, assess whether essential information survives more reliably without worse continuation, increased rework, or disproportionate review cost. Equal performance, missing exposure data, or incomparable work means no demonstrated benefit. A harmful result favors abandoning or revising C1. Favorable results justify a further reviewed decision, not automatic promotion.

This audit ran no intervention, changed no agent instructions, and saved no promoted learning. The candidate remains a proposal.

## Skills used

- agent-run-audit
- learning
