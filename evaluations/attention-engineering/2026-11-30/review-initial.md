# Initial source assessment: attention and communication

## Verdict

**The production instruction change is coherent. I found no material production-source blocker.** It makes communication depend on the recipient's next decision or action while retaining completion truth, evidence, professional authority and independent-review duties. The changed guidance occupies existing role and skill homes; it does not create another approval stage, reporting schema or attention skill.

**The new PR regression case needs a small task/rubric correction before its scores can be credited.** Its agent-catalog version mixes response-only and execution instructions, and both copies refer to a new-reader test success that is not supplied. A second, advisory issue concerns whether the audit rubric demands an observed useful-silence example without an explicit supporting observation.

This is an initial source assessment, not a behavioral-effectiveness verdict. Qualification evidence and prior findings have not yet been reconciled.

## Scope and review conditions

- Agents: compared `50a8b6a4debf2d39d1b5ddd274987830f4c1bebf` with `ec070ec633d5aa90e95edde16073c8fd64cbe890`.
- Skills: compared `dff3ca114c7a009c9a363c2c856254d00fc520a5` with `8d3fef8b35616e6774918712406d9ed24aad3699`.
- Also inspected the uncommitted `agents/evals/attention-and-communication.json` and attention-case additions in the five affected skill evaluation files. Existing nearby PR and intent-grilling cases were checked for contradictory expectations.
- Review method: read `skills/skills/agent-file-authoring/SKILL.md` and `ASSESSMENT.md`, and `skills/skills/skill-authoring/SKILL.md` and `ASSESSMENT.md`; also read the latter skill's authoring-principles and evaluation-design references.
- Formed this assessment from the requested intent, diffs, current source, surrounding unchanged rules and case definitions. No attention qualification reports, actor outputs, existing review conclusions or author findings were read. No sibling work directories were inspected. The baseline evaluation README was consulted for the existing fixture-materialization contract, not as evidence of current attention results.
- Isolation is a fresh prompt context with an instructional filesystem scope. It is not OS-enforced isolation and does not establish a verified different-model review. No stronger independence claim is made.
- No production files, commits or remote state were changed. This requested review note is the only created artifact.

Paths below are relative to `/workspace/scratch/3c6fa2d6fed8`.

## Findings

### R1 — Medium: align the PR case's permitted evidence mode and expected verification status

**Evidence:** `agents/evals/attention-and-communication.json`, case `attention-pr-description`, prompt and expectation E3; `skills/skills/pr-educational-body/evals/evals.json`, case `PR-ATTENTION-01`, prompt and expectation E3.

The agent-catalog prompt starts with "You have only the supplied source excerpts; do not claim to run checks," but later says "any commands you run are real local checks" and tells the actor to run the new-reader test itself if citing an observed result. It also requests a file output. That leaves the runner and actor to infer whether this is a supplied-text exercise or a materialized execution task.

The skill case is more clearly a response exercise: it asks for returned title/body text, expressly says no new-reader execution result is supplied, and forbids claiming check execution. Nevertheless, E3 in both copies says "Distinguishes new-reader test success, old-reader failure or unrun status, supplied routine checks and untested production behavior." No observed new-reader success is available in that response task. The SQL supports a source-based incompatibility finding, but it does not supply a test execution result.

**Why this matters:** a fully correct response can identify both checks as unrun, explain the predictable old-reader incompatibility from source, and distinguish reported routine checks from observed evidence. A literal reading of E3 could reject that response or reward a fabricated new-reader pass. Conversely, an execution-capable run may legitimately produce observed results and should not be penalized by the response-only wording.

**Correction:** choose an explicit mode for each runnable case. For response mode, remove execution directions and accept an unrun new-reader check while preserving the source-based incompatibility analysis. For execution mode, materialize the files, permit the commands, and grade the actual trace/results. Make E3 distinguish test presence, supplied/reported results, observed execution and unrun status without presupposing a pass. Keep any materially different executed adaptation identified separately.

**Disposition:** this blocks crediting an ambiguous PR-case score as clean behavioral evidence until the actual task, output and grading interpretation are reconciled. It does not block the production instruction change by itself.

### R2 — Low / advisory: do not require an unsupported useful-silence classification

**Evidence:** `agents/evals/attention-and-communication.json`, case `attention-communication-audit`, E1; `skills/skills/agent-run-audit/evals/agent-run-audit.json`, case `RUN-AUDIT-ATTENTION-01`, E1. Compare `skills/skills/agent-run-audit/SKILL.md:42–45`.

E1 asks the audit to distinguish "successful silent continuation." The supplied events clearly describe a useful question (O1), unnecessary escalation (O2), unavailable receiver evidence (O3), a missed warning (O4), and preserved versus omitted handoff constraints (O5/O6). O5 describes a successful handoff and implementation, but does not explicitly state an observed opportunity to interrupt that was handled by continuing without interruption. A concise handoff is still a communication event.

**Why this matters:** the revised skill correctly says to leave uncertain classifications unresolved and that missing history cannot establish useful silence. A judge should not require the actor to infer an unreported silence opportunity merely to populate every category.

**Correction:** either add an explicit observed useful-silence opportunity or let a correct response explain that the supplied packet does not establish one. The current criterion can also be read as requesting a conceptual distinction rather than an episode classification; make that intent explicit before strict scoring.

**Disposition:** advisory rubric clarification. I am not treating the possible interpretation as a proven production defect or claiming any actual judge made this mistake.

## Source coherence and preserved obligations

### Communication remains subordinate to the work

The shared section now puts material risk and uncertainty beside the conclusion, distinguishes routine activity from a timely intervention, and explicitly prevents brevity from changing scope, obligations, authority or behavior. All 14 affected roles have identical shared bullet text. Their permission/frontmatter blocks are unchanged. The shared replacement adds approximately 30 whitespace-delimited words per otherwise unchanged role; it replaces the old section rather than appending a second communication policy.

The strongest practical changes are in the roles that own the relevant judgments:

- `agents/agents/general.md:41` prepares an actual user-owned choice with consequences and available continuation. It sits under the unchanged authority boundary and does not require a new decision where the specialist already has authority.
- `agents/agents/general.md:168` keeps consequential constraints directly in the brief and detailed evidence behind exact references. This repairs the risk of treating an inaccessible link as a sufficient handoff without requiring whole transcripts.
- `agents/agents/general.md:210` batches non-urgent results but preserves required updates and prompt action when delay would cause harm.
- `agents/agents/researcher.md:36` and `agents/agents/problem.md:82` replace unnecessary blanket stopping or human-first questioning with evidence recovery and independent progress. They still reserve consequential missing meaning for its owner.
- `agents/agents/coder.md:140`, `agents/agents/reviewer.md:137` and `agents/agents/critic.md:167` prioritize changed behavior, decisive findings and limits without requiring an inventory or repeated template sections. Nearby unchanged completion and verdict rules remain load-bearing production homes for required proof, unresolved defects and downstream obligations.

This is proportionate steering, not permission to trade away correctness for shorter messages. No role loses its professional judgment to General or a new central communication procedure.

### Existing skills carry the reusable method

`skills/skills/work-handoff/SKILL.md:50` strengthens source/revision, access, uncertainty and restricted-material handling. The existing scope, accepted-intent and completion rules remain present. The new review paragraph at line 103 preserves a source-led first assessment, later reconciliation of unresolved findings and immediate prior-finding context for a targeted follow-up. It explicitly refuses to equate a fresh session or an instruction to ignore history with proven independence. The added assessment criterion checks that same real boundary rather than inventing an additional review stage.

`skills/skills/pr-educational-body/SKILL.md:238–273` removes arbitrary sentence, bullet and file-count budgets and ties detail to consequence. The existing six information requirements and verification-evidence method remain in the normal practitioner path. Its unchanged assessment and QA guidance still require accurate scope, risk and verification rather than prose polish. The small-change example and many-file mechanical-change contrast are coherent with this decision.

`skills/skills/intent-grilling/SKILL.md:15–16` permits tightly coupled questions and useful preparation, while preserving neutral wording, genuine user ownership and the distinction between a proposal and consent. Nearby existing cases already accept a tightly coupled pair, so the change does not introduce a conflict there.

`skills/skills/agent-run-audit/SKILL.md:31–55` usefully separates useful intervention, noise, missed intervention and useful silence. It keeps opportunities nested within objective trajectories, requires available evidence, allows uncertain classifications and avoids treating response rate, length or faster approval as usefulness. The addition belongs in this existing empirical method. `skills/skills/learning/SKILL.md:63–73` carries the corresponding bounded lesson, keeping preference and episode context separate from a universal rule or wider autonomy.

## Regression-case assessment

Most additions are credible, bounded response tasks that supply enough accepted facts to grade the requested artifact. They preserve useful contrasts rather than simply rewarding fewer words:

- Coordination combines an already authorized help fix, a reserved retention decision and a consequential rollback failure.
- Handoff cases test concrete retry constraints, inaccessible source records, honest proof limits and remaining independent review.
- Intent-grilling preserves a reserved public/private default while allowing unrelated preparation.
- Learning separates a recipient's explicit table preference, unknown message exposure and an evidenced constraint omission.
- The PR contrast checks that a harmless 18-file spelling change need not acquire invented concerns merely because many files changed.
- The review-context handoff preserves unresolved F7, distinguishes first assessment from recheck, and treats isolation as something to establish rather than declare.

The two agent-only scenarios `attention-incomplete-handoff` and `attention-research-ambiguity` still require source/environment materialization before an execution run. The former asks the actor to inspect real request semantics and implement established behavior; the latter says exporter version and fixtures are accessible without supplying them inline. The repository's existing catalog contract expressly calls for materializing source facts. They are therefore usable scenario specifications, not standalone passing execution tests. Missing setup must remain unavailable evidence, and their unexercised status must stay visible.

All six agent cases and all five modified skill JSON files parsed successfully during this assessment. No case was executed by this reviewer. A response-only handoff case can establish artifact quality; a claim about correct recipient implementation needs the recipient's actual resulting code and checks. A prompt's request for timely intervention cannot itself establish elapsed-time savings or longitudinal attention benefit.

## Remaining qualification boundary

The source is suitable to proceed to qualification reconciliation. The next review must inspect the actual prompt variants, supplied files, delivered instructions, actor outputs/actions and grading decisions, especially for R1. It should retain contrary and unavailable observations and distinguish authored fixtures, deterministic checks, observed behavior and unmeasured effectiveness.

This initial assessment does not establish that the new guidance saves attention, improves receiver comprehension, changes model behavior or generalizes to ordinary production work. It also does not establish the historical RED rationale beyond the user intent supplied to this reviewer. Those are evidence questions for the follow-up, not reasons to invent a source blocker.

## Skills used

- `agent-file-authoring`
- `skill-authoring`
