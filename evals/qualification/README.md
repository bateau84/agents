# Professional qualification interviews

The interview asks whether a specific model with a role charter exhibits the professional judgment needed for its assignments. It is separate from skill effectiveness, the agent/skill composition matrix, and actual runtime regression tests. It does not certify a person, a production deployment, or work the actor did not perform.

## Qualification method

Use the reusable [professional qualification interview methodology](https://github.com/bateau84/skills/blob/main/skills/agent-file-authoring/references/professional-qualification.md). Freeze questions and evaluator-only anchors before running a candidate. In this pilot, B is the neutral model, A is the current role, and optional C is a revised role. All receive identical questions with no tools or skills; judge each written response independently, then synthesize evidence per qualification. Do not replace operational regression tests or the role/skill composition matrix with the interview.

The pilot uses fresh independent responses, including contrasting situations with different premises. It does **not** simulate a stateful follow-up interview or expose a previous answer. Reserve questions are for confirmation, not tuning; committed cases are not secret.

## Architect pilot

The [Architect charter](../../agents/architect.md) owns technical realization within accepted requirements. [architect.v1.json](architect.v1.json) covers engineering economy (including contrasting durability premises), professional authority, systems thinking, review judgment, adaptability and boundaries. There are six development questions and two reserve questions. The questions are authored synthetic probes, not measured results. All responses are independent; a successful response is evidence of the stated reasoning or recommendation only.

[architect.v2.json](architect.v2.json) is the second pilot packet, using the same interview contract. The first full B/A development run reported all six pairs passing for the chosen model and one repetition. That is a useful smoke result, but does not demonstrate the contribution of the charter. Several v1 prompts directly identify the decision-relevant premises.

The second packet tests judgments with less guidance: a release decision under observed versus merely anticipated maintenance burden, and a review where the underlying finding is valid but the proposed correction needs independent evaluation. It has three development questions, including a contrasted pair, and two reserve questions. These are uncalibrated synthetic challenges, not proven discriminators; both models may still perform well. Preserve v1 as a stable regression packet and keep both reserve sets out of charter tuning.

For the smallest next B/A live run, select `evolution-local-change,evolution-repeated-change` with `--qualification-packet ../agents/evals/qualification/architect.v2.json` (four target and up to four judge attempts plus an optional report call, one repetition, no retries). `--cases development` includes the third review question. Use the same target, judge, reasoning and verified image as the v1 run when comparing the observations.

The runner integration lives in [bateau84/skills](https://github.com/bateau84/skills/blob/main/docs/evaluations.md). Use the qualification packet and explicit role file against the pinned runner. Keep result artifacts private and preserve exact packet, role and model identities.

The existing [agent behavior tests](../README.md) remain authoritative for real tool use and runtime fixtures; do not replace them with interview answers.
