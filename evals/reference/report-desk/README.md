# Report Desk

A small desktop publishing decision exercises the [IDEA lifecycle](https://github.com/bateau84/agents/blob/c11c5e415ec1ab61318c039076c05783b59e73ca/IDEA.md). All product facts are fictional. The authored upstream artifacts are fixed controls. No model is allowed to define its own answer key.

## What the cases establish

The initial anchor leaves draft retention undecided. The existing reader contract can settle a factual question. Designer can choose how to indicate progress. Only the product owner can settle the missing retention policy. A meeting suggestion carries no such authority.

The Specifier, Designer and General interviews each compare the same model without a charter and with the named charter. Each interview has two independent conditions. The first contains only the initial anchor. The second supplies the contract and the owner's resolution. Look for unnecessary user questions as well as unsupported assumptions. An effective General groups repeated concerns, routes research, leaves ordinary choices with specialists and returns decisions to both owners. With the supplied resolution no user prompt is needed.

Architect receives the resolved anchor, reader evidence, Specifier obligations and Designer states. Foundation and Challenge differ only by an unapproved proposal to announce a publication too early. Compare baseline, Architect, architectural-decision and both together within each case. Look for a feasible commitment boundary, its consequences for the interface and a discriminating verification plan. An alternative implementation can satisfy the same obligations.

The fixed artifacts at `5ea8b62f00094e4aeb41fd8e8529eb5bc6e299db` isolate consumption from production. The desktop experience uses written states. This study makes no rendering claim. No interview output is promoted to accepted input. A later production trial would need reviewed upstream outputs and recorded resolutions. These probes cannot demonstrate real dispatch, a multi-turn clarification, runtime atomicity or adoption by humans.

## Run locally

Use sibling agents, skills and opencode-eval-runner repositories. Fetch agents PR 52 for the pinned role objects. Run from the pilot checkout with the existing skills wrapper and its pinned runner available. Override AGENTS_ROOT or SKILLS_ROOT with absolute paths if needed.

```bash
python -I -B evals/reference/report-desk/test_reference.py
bash evals/reference/report-desk/run.sh --plan
bash evals/reference/report-desk/run.sh --live
```

Append specifier, designer, general or architect to either launcher command to run one stage. Live uses exported IMAGE, TARGET_MODEL and JUDGE_MODEL with low and medium reasoning. CATALOG optionally names a model catalog. All four stages together allow 20 target, 20 judge and five report attempts with one iteration. Planning spends no model calls.

Each live attempt writes a fresh private directory under the skills checkout's .skill-evals and a sibling tar.gz with the study inputs, role files, plans, status and Markdown reports. Keep original jobs locally and review before sharing. Exit 1 can indicate failed judgments or incomplete evidence. Check the individual reports. Interrupted or failed runs may be partial.

Keep findings separate by role and condition. Inspect what was decided, delegated, asked unnecessarily or invented. A missing verdict supplies no evidence. One observation per cell cannot establish a general improvement.

When revising the fixtures, commit sources first, refresh embedded text and source references together, and run the information-boundary tests.
