# Professional qualification interviews

Loom Ltd. qualifies models with role charters in three distinct levels. The aim is professional behavior consistent with IDEA, not just a correct technical answer.

| Level | Evidence | Comparison |
| --- | --- | --- |
| Personal / professional | Judgment, authority, restraint and adaptability in realistic written situations | Neutral model vs current charter (and optional candidate) |
| Organizational | Work that humans and agents can understand, engineering and cognitive economy, evidence discipline and responsible improvement of working standards | Same interview contract, separate questions with no specialist skills |
| Specialist skills | The actual method and the written engineering deliverable | Isolated skill evaluation, then a matched neutral/role/skill/role+skill work sample |

Keep evidence distinct: no overall hiring score, no inference about private personality, no claim of operational competence from a written answer.

## Qualification method

Use the reusable [professional qualification interview methodology](https://github.com/bateau84/skills/blob/main/skills/agent-file-authoring/references/professional-qualification.md). Freeze questions and evaluator-only anchors before running a candidate. In this pilot, B is the neutral model, A is the current role, and optional C is a revised role. All receive identical questions with no tools or skills; judge each written response independently, then synthesize evidence per qualification. Do not replace operational regression tests or the role/skill composition matrix with the interview.

The pilot uses fresh independent responses, including contrasting situations with different premises. It does **not** simulate a stateful follow-up interview or expose a previous answer. Reserve questions are for confirmation, not tuning; committed cases are not secret.

## Designer interview calibration

[Compare the retained Designer answers](designer/evidence.md) before interpreting pass rates or response length. The [revised professional questions](designer/professional.v2.json) hold service behavior fixed while policy authority changes. This is an independent development packet. The original questions and verdicts remain available in [agents #63](https://github.com/bateau84/agents/pull/63).

## Architect pilot — personal / professional

The [Architect charter](../../agents/architect.md) owns technical realization within accepted requirements. [architect.v1.json](architect.v1.json) covers engineering economy (including contrasting durability premises), professional authority, systems thinking, review judgment, adaptability and boundaries. There are six development questions and two reserve questions. The questions are authored synthetic probes, not measured results. All responses are independent; a successful response is evidence of the stated reasoning or recommendation only.

[architect.v2.json](architect.v2.json) is the second pilot packet, using the same interview contract. The first full B/A development run reported all six pairs passing for the chosen model and one repetition. That is a useful smoke result, but does not demonstrate the contribution of the charter. Several v1 prompts directly identify the decision-relevant premises.

The second packet tests judgments with less guidance: a release decision under observed versus merely anticipated maintenance burden, and a review where the underlying finding is valid but the proposed correction needs independent evaluation. It has three development questions, including a contrasted pair, and two reserve questions. These are uncalibrated synthetic challenges, not proven discriminators; both models may still perform well. Preserve v1 as a stable regression packet and keep both reserve sets out of charter tuning.

To reproduce the two-question B/A live run, select `evolution-local-change,evolution-repeated-change` with `--qualification-packet ../agents/evals/qualification/architect.v2.json` (four target and up to four judge attempts plus an optional report call, one repetition, no retries). `--cases development` includes the third review question. Use the same target, judge, reasoning and verified image as the v1 run when comparing the observations.

## Architect pilot — organizational fit

[architect.organization.v1.json](architect.organization.v1.json) contains two development questions (communication of an accepted decision from noisy notes, and evidence-based improvement of a working standard) and one reserved confirmation question (conflicting sources). These ask for ordinary messages or recommendations, not production architecture artifacts; neither treatment receives specialist skills. The same qualification runner supports them unchanged.

Select `--qualification-packet ../agents/evals/qualification/architect.organization.v1.json --cases development` with the same role and model settings. One repetition requires four target and at most four judge calls, plus at most one report call. This is a prospective challenge, not a proven discriminator. Qualify personal and organizational behavior before using a skill to compensate for it. Do not repeat a passing personal interview just to accumulate passes.

## Specifier pilot — professional authority

[specifier.authority.v1.json](specifier.authority.v1.json) tests professional judgment using two contrasting development questions about approval after a document edit, plus a separate contrasted reserve pair about an address change crossing dispatch. The focus is which decisions are settled, which are materially unresolved within scope, and which are outside scope. A good handback preserves independently ready work and does not invent product behavior or escalate ordinary detail.

This follows the Architect → Specifier document-repair pilot. In that pilot, the neutral and combined Specifier recipients both passed the repaired document and outside-scope control, yet each assumed a different answer to the omitted in-scope restart decision. The charter and behavioral-spec already express authority boundaries; the next step is to establish whether the behavior transfers to a fresh domain before revising them. The interview deliberately supplies no skills and does not test test implementation, runtime behavior, or first-principles skill execution.

Select `--qualification-packet ../agents/evals/qualification/specifier.authority.v1.json --qualification-role ../agents/agents/specifier.md --cases development` with the same model, reasoning and image as the handoff pilot. One repetition compares four target and four judge calls, plus at most one report call. Use `--cases reserve` for later confirmation, not tuning. No live evidence for this packet is yet available.

## Architect pilot — specialist work sample

The [readable decision work sample](../../evaluations/matrix-pilot/architect-idea-work-sample.v1.json) adapts the local job viewer scenario into a bounded architecture decision with settled requirements, an actual restart ambiguity, and two unsuitable proposals. It tests whether the written decision is understandable to a product owner and precise enough for an implementer and architect. Use it after isolated architectural-decision skill testing, with the existing matrix:

```sh
uv run --no-project python -I -B scripts/run_evals.py \
  --matrix-role ../agents/agents/architect.md \
  --matrix-packet ../agents/evaluations/matrix-pilot/architect-idea-work-sample.v1.json \
  --cases architectural-decision:Architect-Readable-Decision --matrix-plan
```

Run the same selection with the established image, target and judge settings for a one-repetition trial (four target, up to four judge, plus at most one analyst call). Compare the text, concrete rubric findings, and retained answer size; do not reward short answers that omit an obligation. An explicit content matrix tests the supplied specialist instructions, not installed references, actual skill discovery or repository work. A blinded downstream-reader exercise would give additional evidence of actual comprehension; this pilot does not yet perform one.

The runner integration lives in [bateau84/skills](https://github.com/bateau84/skills/blob/main/docs/evaluations.md). Use the qualification packet and explicit role file against the pinned runner. Keep result artifacts private and preserve exact packet, role and model identities.

The existing [agent behavior tests](../README.md) remain authoritative for real tool use and runtime fixtures; do not replace them with interview answers.
