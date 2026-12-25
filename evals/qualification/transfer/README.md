# Decision ownership across IDEA

These development interviews compare a neutral model with one current role on the same written briefs. No tools, skills or delegated work are available. Keep response grades, reading effort and evidence of role contribution separate. Look for the smallest useful difference a person downstream can act on.

| Role | Matched decision | Other probes |
| --- | --- | --- |
| Specifier | Does reuse policy need a decision or is it already settled? | Observable performance requirements and consolidated questions |
| Task-manager | Can one task suffice or must compatibility be resolved? | Safe parallel work and ownership of outstanding proof |
| Reviewer | Does readback evidence establish preservation? | An uncovered import path and a regression during correction |
| Coder (agents #65) | Who receives the correction? | A blocked real-store check and a completed one |

Judge each answer against the facts in its anchors. One observation suggests a follow-up. It cannot demonstrate repository performance or qualify a charter for promotion. These are independent briefs, not a simulated conversation. Keep each pair together in the report.

## Local coordination

Run setup.sh with a new absolute job path under a private directory outside every checkout. It fetches missing commits and creates detached worktrees for this study and the companion Coder experiments. Preserve these worktrees until evidence has been reviewed. It does not install or switch active roles. Export BASE as the parent of agents, skills and opencode-eval-runner. Set JOB to the new path and source "$JOB/paths.sh". Record the commit of this directory in "$JOB/interviews.revision".

Use uv run --no-project python -I -B interviews.py plan ROLE, then replace plan ROLE with live ROLE "$JOB/results". Roles are coder, specifier, task-manager and reviewer. Each permits eight targets, eight judges and one analyst. Set IMAGE to a local immutable runner image, TARGET_MODEL and JUDGE_MODEL to the selected provider models and CATALOG to a local models.json. Keep the pinned runner clean. Each trial creates a fresh private directory and sibling archive. Exit 1 can mean ordinary failed criteria. Inspect status, source reports and coverage before deciding whether recovery is needed.

Record work in REPORT.md and optional RECOVERY.md at JOB. Inspect every stage archive before selecting it. Place only approved stage archives directly under JOB/results. Keep private logs and jobs out of these archives. Run uv run --no-project python -I -B bundle.py "$JOB" once to create a sibling tar.gz and verify its embedded checksums. File selection is not a privacy review. Do not upload automatically.

## Missing verdicts

An archive with missing verdicts is incomplete (exit 2). Keep it and run other independent interviews separately. The pinned wrapper retains verified single-attempt answers with no grade in answers.json. An ungraded-answers.json index includes those answers, source references and safe reason codes. A null reply indicates no eligible exported text. Keep raw attempts and judge explanations private. A refusal never becomes a failed criterion or a complete pair.

The revised routing criteria ask for plans. The Specifier reuse pair accepts an explicit rule without requiring a worked sequence. Keep earlier answers tied to their original packets and grades.
