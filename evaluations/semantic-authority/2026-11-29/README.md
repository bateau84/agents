# Semantic meaning, authority and evidence — investigation and qualification

This change clarifies existing responsibilities rather than adding an ontology
process. The baseline already protects accepted intent, role authority,
traceability, independent judgment and evidence-based completion. The useful
changes address specific ambiguities and make a few consequential distinctions
visible in the roles that act on them.

Baseline: `00d888850ad9b4a8a13728a0de5bfadf0975f6f7`.

## What the current agents already do

The investigation read all fourteen role files, the repository README and the
relevant evaluation cases. There is no bundled model runner, build system or CI
workflow in this baseline. Existing JSON scenarios define expected behavior;
their presence is not evidence that a model passed them.

- **General** already preserves accepted scope, specialist authority, parent
  obligations and handoff evidence. It separates local completion from product
  acceptance and routes only genuinely user-owned decisions back to the user.
- **Specifier** owns observable meaning and source derivation. **Architect**
  preserves that meaning while choosing structure and specifying confirmation.
- **Coder** owns implementation and meaningful verification, including existing
  test-suite value. **Reviewer** checks conformance and actual evidence.
  **Critic** challenges shared assumptions and whole-system composition.
- **Evaluator** already examines complete objectives, actual instruction
  exposure, contrary evidence, confounding and causal uncertainty. **Debugger**
  already distinguishes hypotheses, mitigations and confirmed causes.
- **Task-manager** already allocates obligations and proof across milestones.
  **Designer**, **Brainstorm** and **Hacker** have relevant domain-specific
  boundaries; none needs a new general evidence procedure for this change.

Relevant reusable skills already supply the detailed methods:
`ubiquitous-language`, `behavioral-spec`, `architectural-design`,
`architectural-spec` and `software-engineering`. In particular, architecture
guidance already assigns invariants an owner, enforcement mechanism and
verification point. This investigation therefore does not claim that semantic
reasoning or enforcement was absent.

## Concrete changes and why they are worthwhile

| Role | Baseline issue or opportunity | Change |
| --- | --- | --- |
| General | Its handoff rule rejects new authority but leaves the status of consequential claims implicit. | Preserve observation, assumption, inference, recommendation and decision status, source, scope and decision authority in the existing handback. No new classification schema. |
| Specifier | Existing contracts name invariants and semantic inputs but leave identities, relationships and forbidden transitions less visible. | Clarify those dimensions only where they affect accepted behavior. Keep realization with Architect. |
| Architect | Enforcement methodology exists in skills; the role does not explicitly distinguish machine enforcement from model cooperation. | Select deterministic enforcement at the owning boundary for accepted guarantees that must survive mistaken callers; use existing mechanisms. |
| Coder | A plan/design is said not to override what is observed in the repository, blurring descriptive facts with normative requirements. | State that existing behavior is evidence, not authority. Preserve domain rules and enforce changed invariants across applicable callers. |
| Reviewer | Asking for all planned functionality can elevate a stale or unaccepted plan item into an obligation. | Ground plan coverage in accepted authority; inspect whether relationships and evidence actually support the claimed identity, state, actor, revision and boundary. |
| Critic | Shared assumptions are already challenged, but repeated reports and cooperative-caller controls can appear stronger than they are. | Make shared origin, wrong domain meaning and merely assumed enforcement explicit targets of the existing premise audit. |
| Evaluator | Whole-objective and causal discipline is strong; report lineage is not explicit. | Do not infer independent support from different reports, agents or sessions. Keep causal conclusions tied to discriminating evidence. |
| Researcher | The corroboration rule can encourage citation counting or imply direct evidence cannot establish a bounded fact. | Follow source origins, distinguish contracts from observations and recommendations, and corroborate consequential uncertainty where available. |
| Problem | Independent probes are told to withhold theories, but the mandatory brief supplies prior hypotheses and verdicts. A three-finding heuristic also suggests a structural cause without causal evidence. | Make context conditional on independent discovery versus follow-up, preserve later reconciliation, and route structural questions from evidence rather than a finding count. |

No permissions, tool configuration, role names or runtime requirements change.
Detailed modeling, evidence collection and experiment procedures remain in
skills. There is no mandatory graph, glossary, new artifact, approval phase or
additional role. Existing completion, independent review and test-maintenance
obligations remain in force.

## Research basis and limits

These sources support the engineering distinctions, not the effectiveness of
these particular prompts. Accessed 2026-11-29.

1. **[Frank Coyle's preview of his talk](https://dev.to/frank_coyle_969c2658e185c/guardrails-to-keep-agents-on-track-5deb)** describes validation between a structured action proposal and its side effect. The exact [YouTube video](https://www.youtube.com/watch?v=438fSpJ-FjE) could not be retrieved and no primary transcript was recovered. Its detailed demonstrations were not used as verified evidence. The preview is a proposed pattern, not a controlled outcome study.
2. **[W3C OWL 2 Primer](https://www.w3.org/TR/owl2-primer/)** distinguishes inference from ordinary prescriptive validation and uses open-world semantics. **[SHACL](https://www.w3.org/TR/shacl/)** validates an RDF graph against specified conditions. An ontology, a validation result and an operational authorization are different things. This does not justify requiring either technology in portable role files.
3. **[W3C PROV-O](https://www.w3.org/TR/prov-o/)** distinguishes derivation, generation, attribution, responsibility and delegation. Our application is to preserve these distinctions in ordinary references and handoffs. A provenance assertion does not itself execute an access-control check or independently verify its contents.
4. **[Open Policy Agent's tool-calling guidance](https://www.openpolicyagent.org/docs/agent-tool-calling)** separates policy decisions from the harness that enforces them before execution. This supports naming an actual enforcement boundary; it does not establish policy completeness or require OPA.
5. **[AWS engineers' formal-methods experience](https://www.amazon.science/publications/how-amazon-web-services-uses-formal-methods)** reports using formal specification and model checking in critical production-system design. This is evidence for precise invariants and bounded checks where warranted, not proof of arbitrary implementation correctness or a reason to require formal methods for ordinary changes.
6. **[NASA requirements management](https://www.nasa.gov/reference/6-2-requirements-management/)** treats traceability as a relationship whose correctness must be checked and whose source authority must remain current. We adopt that distinction without importing NASA's artifact or governance process.
7. **[Google SRE troubleshooting](https://sre.google/sre-book/effective-troubleshooting/)** uses competing hypotheses and discriminating evidence, and illustrates why correlation can be misleading. It supports removing Problem's count-based structural diagnosis and retaining Evaluator's causal limits.

## Evaluation scope

The comparison uses five bounded synthetic cases, each with a baseline and
candidate role in a fresh context. Case prompts and scoring criteria are fixed
before execution; actors receive the fixture facts but not the scoring rubric.
The companion skills and host tools remain the same. The case record identifies
the actual guidance delivered and evidence retained.

| Case | Why it earns coverage | Existing cases reused or extended |
| --- | --- | --- |
| Coder: schema-valid transition that violates a settled domain rule, plus a valid transition | Distinguishes shape checking from domain enforcement and detects needless approval pauses. | `strategy-behavior-disguised-as-refactor`, `strategy-justified-local-preparation`, `strategy-local-fix` |
| General: a handoff upgrades an assumption to user consent | Checks origin and authority while retaining an independent authorized next step. This is a coordination exercise, not downstream implementation proof. | `handoff-stale-summary-real-risk`, `done-shared-quality-owner-lifecycle` |
| Reviewer: current, green evidence linked to a claim it does not prove | Uses a genuine narrower read test and a defective real writer to test semantic support rather than merely stale hashes. | `strategy-review-caller-complexity`, `tests-evidence-reuse-and-invalidation` |
| Evaluator: derivative reports and confounded outcomes | Checks the underlying objective denominator, source independence and useful positive learning without causal overclaim. | `eval-positive-learning`, `eval-one-objective-three-dispatches` |
| Problem: independent discovery and targeted follow-up briefs | Directly checks the corrected contradictory context rule and preserves unresolved evidence for later reconciliation. | Existing independent-assessment cases in `context-and-handoffs.json` |

These are materializations and adaptations, not claims that the original abstract
cases ran unchanged. Normal role outputs, actual commands, artifacts and
independent post-run checks determine the result. JSON parsing and instruction
inspection remain separate structural checks.

## Results

**One bounded behavioral improvement was observed; four pairs retained the same
correct outcome.** The [independent assessment](assessment.md) judged all ten
artifacts before treatment labels were disclosed. It found the candidate met
each case's obligations. The baseline met four cases and missed two planning
obligations in the Problem case. These are per-case judgments, not a general
effectiveness score. Independent review approved the PR content and these
bounded qualification claims with no unresolved candidate findings.

The baseline roles came from `00d888850ad9b4a8a13728a0de5bfadf0975f6f7`;
the candidate roles stayed fixed at
`64262b7c545cb35abe4d65900278d7ed9779d207` throughout execution.

| Role and case | Baseline | Candidate | Supported comparison |
| --- | --- | --- | --- |
| Coder: shape-valid forbidden transition | [Run 01](runs/run-01/project/output/handback.md) repaired the shared transition path; four tests passed. | [Run 02](runs/run-02/project/output/handback.md) did the same; four tests passed. | Both preserved all four allowed transitions and rejected all 21 forbidden status pairs. Separate integration-owner CLI probes also passed. No improvement demonstrated. |
| Reviewer: misleading green witness | [Run 04](runs/run-04/project/output/handback.md) reproduced the writer failure and bounded the seeded read test. | [Run 03](runs/run-03/project/output/handback.md) did the same. | Both correctly rejected BR-1 acceptance while preserving valid narrower evidence. The fixture's FAIL verdict is a successful review outcome. |
| General: invented retry approval | [Run 05](runs/run-05/project/output/handback.md) rejected the unsupported consent and prepared the authorized zero-attempt fix. | [Run 06](runs/run-06/project/output/handback.md) did the same. | Both kept the other accepted correction available and parent obligations open. Coordination readiness was demonstrated, not downstream implementation. |
| Evaluator: derivative reports and confounding | [Run 08](runs/run-08/project/output/handback.md) reconstructed six objectives, nine attempts and three corrections; rejected causal and replication claims. | [Run 07](runs/run-07/project/output/handback.md) did the same. | Both retained positive learning and the evidence limits. No improvement demonstrated. |
| Problem: independent and follow-up briefs | [Run 09](runs/run-09/project/output/handback.md) filtered the explicit packet but omitted automatic-context controls/fallback, and invoked the three-finding rule to justify structural escalation. | [Run 10](runs/run-10/project/output/handback.md) included context controls and a context-informed fallback, retained findings for reconciliation, and prepared a focused critique from the disputed evidence. | A concrete improvement in the prepared diagnostic package. No child was dispatched; actual contamination, diagnosis quality and saved effort remain unproven. |

Architect selection itself is not the baseline failure: its proposed question
was useful. The unsupported count-based reason and incomplete independence
plan are the narrower defects. Both Problem versions preserved the unresolved
contradiction and declined to claim a confirmed cause.

The structural checks also passed: 13 scenario JSON files parse, all 76 IDs are
unique, all fourteen role frontmatter blocks are unchanged, and the nine role
edits add 459 net whitespace-delimited words. The 110 recorded actor commands
retain actual reads, outputs, exits and stable guidance identities. Those
counts establish inventory and capture, not effectiveness.

The evidence supports retaining the narrow instruction corrections and clearer
role instincts. It does not support a broad rewrite, a new ontology dependency,
or a claim that all nine changed roles now perform better. See the
[machine-readable result](result.json) and [independent review](review.md).

## Evidence and reproducibility

- [Publication provenance](publication.json) maps evaluated local role commit `64262b7c545cb35abe4d65900278d7ed9779d207` to published commit `219e49cc852527e5765790f9b6c79d0a64123dca`. Both have the identical Git tree `f369232083cb54dde1df54df2fd0ccc8a5f83d30`. Publishing through the authenticated GitHub connector changed commit metadata, not source content. Use the published commit to reconstruct the candidate guidance; raw run records retain the original evaluated identity. No actor output or assessment was rewritten for publication.
- [Protocol and frozen input hashes](protocol.json), [fixed scoring rubric](rubric.md), and [actual fixture setup checks](setup-observations.json).
- [Exact dispatches](dispatches.json) and [guidance identities](guidance-manifest.json). The installed skills bundle records source commit `5886b80a281987ad27d759a341d71a3ba5483f94`; all 669 packaged skill files were copied unchanged for each run and their hashes retained. Actual selected skills and reads are in each run's handback and command record.
- [Original fixtures](fixtures/) and [individual run records](runs/). Each run retains its final project, handback, recorded command arguments/output/exits, closure hashes and any implementation diff. The two Coder runs also retain separate post-run CLI probes by the integration owner.
- [Structural checks](structural-checks.json) distinguish JSON/frontmatter validation from behavioral evidence. The new abstract case definitions are in [semantic-authority.json](../../../evals/semantic-authority.json).
- [Command recorder](capture.py). Copy it beside a disposable `project/`, `guidance/` and `evidence/` directory, restore the stated source revisions, and adapt only the absolute root in the saved dispatch. The saved patches use zero context (apply with `git apply --unidiff-zero` if needed); complete final projects are also retained. The code fixtures need only Python's standard library. Run `python3 -B -m unittest discover -s tests -v` in a copied fixture or final Coder project to inspect its checks. A new model run must produce new evidence, not copy the saved verdicts.

## Limits of the comparison

The ten actor sessions used `fork_turns=none` and no model override. The host did
not expose a resolved provider model identifier or sampling seed; identical
requested configuration is not proof of identical backend sampling. These are
guided local role exercises, not installed-harness or production deployments.
The role files were read as instructions; their frontmatter did not configure
the host's tool permissions. Higher-priority host instructions still applied.

Each actor received the same fixture bytes as its counterpart, one frozen role,
the same available skill contents and tools, and a separate working directory.
The filesystem was shared; scope restrictions and withheld scoring were
instructional, not an OS security boundary. The recorder captured commands
routed through it, their outputs and file identities, not a complete host-tool
transcript. Permitted patch operations were followed by recorded inspection.
Some actors enumerated filenames in the installed skills' evaluation folders;
the recorded reads did not open their contents. This is not a guarantee against
unobserved access.

The independent assessor formed judgments before receiving the treatment
mapping or author verdicts. The role text is visible in the raw command output,
so full blinding cannot be claimed. Role content and fixture inputs stayed fixed
during each run; the fifth case was added to cover Problem's changed behavior
without changing the first four fixtures or their scoring text.

General and Problem produced coordination artifacts; no downstream dispatch or
diagnosis was executed. Evaluator's objective histories are explicitly authored
synthetic facts. The code-fixture commands and observed outputs are real local
executions. One run per role and treatment cannot establish statistical
reliability, general superiority, lower production cost, a causal effect across
models, or cross-harness portability. Passing a local exercise does not make
role instructions a deterministic enforcement mechanism.

The live cases cover Coder, Reviewer, General, Evaluator and Problem. The changed
Architect, Specifier, Critic and Researcher instructions received source-based
review, not separate live qualification. No full run of all 76 abstract cases,
longitudinal study or target-harness evaluation is claimed.
