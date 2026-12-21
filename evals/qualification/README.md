# Professional qualification interviews

The interview asks whether a specific model with a role charter exhibits the professional judgment needed for its assignments. It is separate from skill effectiveness, the agent/skill composition matrix, and actual runtime regression tests. It does not certify a person, a production deployment, or work the actor did not perform.

## Qualification method

Use the reusable [professional qualification interview methodology](https://github.com/bateau84/skills/blob/main/skills/agent-file-authoring/references/professional-qualification.md). Freeze questions and evaluator-only anchors before running a candidate. In this pilot, B is the neutral model, A is the current role, and optional C is a revised role. All receive identical questions with no tools or skills; judge each written response independently, then synthesize evidence per qualification. Do not replace operational regression tests or the role/skill composition matrix with the interview.

The pilot uses fresh independent responses, including contrasting situations with different premises. It does **not** simulate a stateful follow-up interview or expose a previous answer. Reserve questions are for confirmation, not tuning; committed cases are not secret.

## Architect pilot

The [Architect charter](../../agents/architect.md) owns technical realization within accepted requirements. [architect.v1.json](architect.v1.json) covers engineering economy (including contrasting durability premises), professional authority, systems thinking, review judgment, adaptability and boundaries. There are six development questions and two reserve questions. The questions are authored synthetic probes, not measured results. All responses are independent; a successful response is evidence of the stated reasoning or recommendation only.

The runner integration lives in [bateau84/skills](https://github.com/bateau84/skills/blob/main/docs/evaluations.md). Use the qualification packet and explicit role file against the pinned runner. Keep result artifacts private and preserve exact packet, role and model identities.

The existing [agent behavior tests](../README.md) remain authoritative for real tool use and runtime fixtures; do not replace them with interview answers.
