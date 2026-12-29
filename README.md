# agents

Standalone agent instructions in [`agents/`](agents/).

[IDEA artifact lifecycle and decision authority](IDEA.md) defines who can settle a gap and what downstream work may rely on.

## Specialists own interpretation and method

Receiving specialists reconstruct the accepted assignment from its purpose,
governing sources, scope, completion criteria and applicable quality obligations.
They distinguish binding constraints from suggested techniques and unverified
reports, perform enough initial inspection to orient themselves, and obtain the
role-required and task-appropriate skills before the work those skills guide.
That initial understanding remains revisable: guidance and new evidence can
change the approach without changing the accepted outcome or granting new
authority. Ordinary problem solving stays with the specialist; unsettled meaning,
scope and permissions stay with their owners. If mandatory guidance is unavailable,
only independent work can continue and the dependent obligation remains incomplete.
Missing optional guidance alone does not block completion.

These responsibilities live in each dispatchable specialist's role file, so a
detailed or imperfect parent prompt need not supply the working method. General
preserves purpose, boundaries and evidence, and inspects the handback. It remains
responsible for clear delegation. No extra planning document, approval checkpoint,
fixed skill count or new runtime mechanism is required. Dispatched Brainstorm
applies the same principle to its one advisory response; a sufficient brief needs
no tool calls, and actual skill use fits within its existing Leaning part.

Each specialist's existing handback includes **Skills used**: what it actually
consulted and the relevant use, with required guidance that was unavailable,
skipped or obtained only during later correction disclosed honestly. A suggested
skill is not an observed load, and a load is not proof of application or a correct
outcome. Reviewers choose their own assessment guidance; producer records aid
discovery without dictating the verdict or exposing earlier opinions before an
independent first assessment.

The design is informed by [Vercel's Next.js skill-activation evaluation](https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals),
which reports better results from project orientation followed by explicit skill
loading than implicit activation, and [Anthropic's published research-subagent
instructions](https://github.com/anthropics/claude-cookbooks/blob/main/patterns/agents/prompts/research_subagent.md),
which give the recipient its own planning and adaptation responsibility.
[SkillsBench](https://arxiv.org/html/2602.12670v4) separates invocation from task
success, while [Skill Following](https://aclanthology.org/2026.findings-emnlp.244/)
examines whether retrieved guidance actually improves matched task outcomes.
These findings support the design choices; they do not establish that this
particular charter change prevents omissions or improves this installation.
The [behavioral cases](evals/specialist-task-ownership.json) and
[evaluation instructions](evals/README.md) define how to check that distinction.

## Definition of Done and bounded completion

The **Definition of Done** is the applicable shared quality baseline. **Acceptance criteria** describe the particular outcome. A **completion contract** combines both with the assignment's scope, contribution to the parent goal, required evidence and stopping boundary. Existing requests, plans and result records can carry this information; no new artifact or host schema is required.

The responsible agent finishes once that bounded contract is evidenced, or returns the exact unfinished condition when work is partial or blocked. Optional improvement does not create another assignment. Credible material defects and mandatory evidence gaps still require attention. A document ready for downstream work, a completed implementation task, an accepted milestone and a release are different claims; none silently proves the next.

Allocate shared quality obligations to responsible owners and acceptance boundaries. Local completion satisfies only the criteria and quality obligations allocated to that assignment. Independent review or integration proof assigned elsewhere remains mandatory and open at the parent boundary. For example, Coder can finish implementation, regression tests and docs before Reviewer performs independent review; General completes the parent objective only after all its obligations are evidenced. Executors cannot move an unmet check to another owner or waive it to obtain DONE.

General preserves this context through dispatch, Task-manager makes completion executable, Coder implements and verifies it, and Reviewer/Critic judge the claim at its actual boundary. Brainstorm, Specifier and Architect define observable outcomes and document readiness without claiming the product already exists. Role-local instructions remain usable when loaded independently of this README.

An independent review needs the same accepted criteria as implementation for the work it judges. Keep the governing source, required changes, unchanged controls and proof obligations available even when withholding earlier opinions. The [review handoff qualification](docs/qualification/review-handoff.md) exercises a narrowed brief, a real regression and a requirement for lasting test coverage.

The wording adapts established practices: the [Scrum Guide](https://scrumguides.org/scrum-guide.html) and [Scrum.org's DoD/acceptance distinction](https://www.scrum.org/node/72145) separate shared quality from individual outcomes; [NASA's requirements traceability](https://www.nasa.gov/reference/6-2-requirements-management/), [verification](https://www.nasa.gov/reference/5-3-product-verification/) and [validation](https://www.nasa.gov/reference/5-4-product-validation/) connect intent to evidence at the right level; [Google's code review standard](https://google.github.io/eng-practices/review/reviewer/standard.html) distinguishes necessary quality from optional polish. These are method sources, not an adoption of their full processes or evidence that this wording reduces agent effort.

## Semantic meaning and evidence authority

Agents preserve the meaning of accepted work across implementation and handoffs. Existing behavior is evidence of what the system does, not authority to change what it must do. A valid schema or populated reference does not establish a permitted operation, an authorized decision, or proof of an accepted outcome.

Specifier owns observable meaning; Architect chooses its realization and necessary enforcement; Coder implements the accepted rules at their owning boundary. Reviewer checks whether the actual behavior and evidence satisfy the claim, while Critic challenges shared mistaken premises. General preserves claim status, sources and decision authority across handoffs. Researcher follows source origins, Evaluator distinguishes independent evidence and causal conclusions, and Problem separates independent discovery from hypothesis follow-up without losing unresolved findings.

These responsibilities live in the individual role files. Modeling and validation procedures remain in reusable skills; consequential constraints needing deterministic enforcement belong in executable controls. No ontology, graph store, new role, mandatory labeling scheme or runtime integration is required. The [investigation and qualification record](evaluations/semantic-authority/2026-11-29/README.md) explains the existing strengths, precise changes, research basis and limits of the behavioral comparison.

## Engineering knowledge and work continuity

Requirements, architecture and design describe the system, its intended behavior,
supported limits and meaningful decisions. The shared
[`technical-communication` methodology](https://github.com/bateau84/skills/tree/main/skills/technical-communication)
separates that knowledge from current work state and historical execution evidence
by purpose and continuing relevance. Keep the current rule, its exceptions
and the reasons it still holds together. Preserve decision records and their links.
For OKF bundles, the shared `okf-authoring` guidance covers moving superseded
explanations to the bundle log. Pending reviews and verification progress belong
in existing operational records.

Producers preserve unresolved obligations before removing annotations during
substantive document work. General keeps the operational home recoverable across
handoffs, Task-manager preserves actual commitments, and Reviewer and Critic check
both information placement and loss of meaning in their existing assessments.
An issue, pull request, existing work log or ordinary handback remains usable when
Loom is unavailable. No additional review stage, documentation role, parallel
document structure or blanket historical cleanup is required.

## Scratch and work directories

Every standalone charter defines two lifetimes for agent-created working data:

| Kind | Purpose | Cleanup boundary |
| --- | --- | --- |
| **Scratch** | Disposable input, output or checkout for one operation, such as a targeted test. | Remove promptly after the operation and required evidence capture, once no consumer uses it. |
| **Work** | Resumable state, such as an implementation worktree or investigation another session must continue. | Preserve across sessions and restarts; remove after its owning work is resolved, no consumer remains, and needed outputs are safely retained. |

The distinction is lifetime, not file type. A checkout can be scratch or work.
Session end and age do not establish that work is finished. A clean Git status
does not prove that local commits, ignored files or retained evidence exist
elsewhere. Scratch must be retained as work when continuation depends on it.

Prefer Loom's available workspace capability, following the installed tool
contract and permissions. If that capability is absent, use unique, owned directories under
`AGENT_WORKSPACE_ROOT`, or `${XDG_DATA_HOME:-$HOME/.local/share}/agent-workspaces`
when unset, with `scratch/` and `work/` subdirectories. Check the actual filesystem
and available capacity before substantial use. The default is an organized
location, not a guarantee about the underlying disk. Do not silently fall back to
`/tmp` or scatter directories in the home directory. A denied or failed managed
operation does not authorize falling back to manual filesystem operations.

Keep ownership and retention decisions in the existing work record or handback:
purpose, path or workspace ID, continuing owner, and the condition for cleanup.
The responsible agent removes finished scratch and releases its workspace use;
General preserves continuing ownership across specialist sessions and resolves
cleanup that needs follow-up. Use the manager's lifecycle operations for managed
allocations, including retention, handoff, release and removal. Use filesystem-appropriate
cleanup and Git-aware removal of linked worktrees only for standalone allocations.
Preserve unique work and required evidence before deletion, and never clean up
another active consumer's directory. Existing role write boundaries still apply.

The policy works without installing a companion skill. Loom provides deterministic
workspace behavior only where its installed capability supports it; these
instructions alone do not enforce directory placement or guarantee cleanup after
a process crash. The [workspace lifecycle cases](evals/workspace-lifecycle.json)
cover both managed and fallback use and distinguish definitions from observed
agent behavior.

## Test-suite ownership

Agents maintain the value of the affected suite as well as its coverage. Coder inspects existing tests and chooses whether to extend, consolidate, replace, retire, or add coverage. Debugger separates diagnostic experiments from durable regressions. Reviewer and Critic assess distinct protection and maintenance cost; General and Task-manager preserve applicable evidence across handoffs, and Evaluator examines verification cost over whole objectives. Role-local instructions remain usable without loading this README.

The shared method lives in `test-driven-development` in [bateau84/skills](https://github.com/bateau84/skills/tree/main/skills/test-driven-development). It retains TDD's behavioral test list and Red–Green–Refactor cycle, including refactoring tests. The [test pyramid's duplication guidance](https://martinfowler.com/articles/practical-test-pyramid.html#AvoidTestDuplication) and [Google's testing guidance](https://abseil.io/resources/swe-book/html/ch11.html) inform choosing adequate, economical evidence while preserving distinct integration boundaries. Domain language and invariants guide what to protect; DDD does not prescribe test counts or suite-duration quotas. These are method choices, not measured evidence that these instructions reduce cost.

Required gates, independent judgment, accepted guarantees, and meaningful regression protection remain binding. A long suite can be justified. The goal is confidence worth its cumulative cost, not fewer tests or a universal time limit.

## Clear replies and written work

Each agent carries the same short communication rules. They apply throughout authorized work: replies, documents, specifications, designs, reports, plans, comments, and handoffs. Lead with what this recipient needs to understand, decide or do, including material uncertainty; follow with essential reasoning and accessible evidence. Use familiar words, explain necessary terms and remove repetition.

Keep routine activity quiet when no update is required, and interrupt when delay threatens an accepted outcome or timely action is needed. This distinguishes useful intervention and useful silence from noise and missed intervention. Keep the details needed to implement, challenge or act: conditions, exceptions, uncertainty, evidence and exact contracts. A short reply does not replace a required complete artifact; an ignored message neither grants permission nor proves it was unnecessary.

General prepares genuine user decisions and preserves consequential constraints in selective handoffs. Architect decides routine structure and explains material alternatives; Reviewer prioritizes defects and proof limits; Critic exposes the premise or counterexample that could change the decision. Researcher resolves factual ambiguity before asking, and Problem asks for missing human-only evidence without delaying independent probes. Coder explains changed behavior and verification, while Evaluator distinguishes communication problems from preference, changed scope and inconclusive feedback. Existing profession-specific responsibilities remain authoritative.

The common rules are embedded in each agent file because those files can be loaded on their own. Give the decision or behavior in words before an exact reference. Keep the common section consistent. Specialists can use the companion `technical-communication` skill when available for substantial documents, alongside methods such as `work-handoff`, `pr-educational-body` and `agent-run-audit`. Daily replies and handoffs work from the role instructions alone. Permissions, context isolation and delivery controls remain harness responsibilities; prose cannot enforce them. Instruction changes and fixture definitions alone do not prove saved attention or broader effectiveness.

The [attention-engineering investigation and qualification](evaluations/attention-engineering/2026-11-30/README.md) records the source basis, ownership choices, exercises and remaining limits. Behavioral evaluation cases and their limitations are described in [`evals/README.md`](evals/README.md).
