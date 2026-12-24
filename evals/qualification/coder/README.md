# Coder qualification

Use the two written packets in [#65](https://github.com/bateau84/agents/pull/65) alongside this directory for a full run. The sample also works alone. Keep agents, skills and opencode-eval-runner under BASE (default ~/git/bateau84), with main fetched in all three. The launcher exports pinned sources and uses the wrapper's cached runner checkout. Your branches stay put.

Run from this directory with uv, Git, Bash and Podman.

```bash
uv run --no-project python -I -B test_check.py
bash run.sh plan
podman pull docker.io/library/golang:1.25-bookworm
bash run.sh live
```

Live requires exported IMAGE (immutable local OpenCode ID), TARGET_MODEL and JUDGE_MODEL. CATALOG can name a local model catalog. GO_IMAGE overrides the Go image and must already be local. The launcher resolves its ID once. Append personal, organization or sample to either command to select one stage. Planning spends zero calls. The two interviews each allow six targets, six judges and one report. The work sample allows eight targets, eight judges and one report. Live stages run sequentially. No ownership calls are repeated.

## Read the results

Start with results.md under each stage. Compare written pairs using interview.md. In the control panel, compare B with A for Coder alone. S adds golang-common-practice and T adds golang-testing. Compare A with AS, AT and AST, then inspect S, T and ST for the same skills without Coder. Only compare complete observations. Look for test cases the skill added and implementation defects it prevented or introduced. A single work sample tests the supplied instructions on this task. Native skill discovery, production integration and a live Reviewer cycle remain untested.

The sample requires one raw Go file including tests. Before live calls the launcher checks a correct implementation and a failed-retry defect. Each submitted file, including rubric failures, runs unchanged with the independent oracle in a fresh offline Podman container without host mounts. The module targets Go 1.22 on the recorded toolchain. Read observations.md beside matrix-answers.json. A passing run shows that the combined tests passed. It cannot establish algorithmic complexity or prove the submitted tests would detect a fault. Build failures can include formatting mistakes. Inspect the source before drawing conclusions. The Go result never replaces a judge grade.

## Recovery

Ordinary failed criteria can return exit 1 after all stages finish. An incomplete report or inconclusive execution halts progression. Review the printed skills/.skill-evals/coder-qualification-*.tar.gz before sharing. It contains selected reports, answers, plans, packets, role, revisions and status. Raw jobs stay in the sibling directory. Keep that directory for diagnosis. For a Go infrastructure failure, rerun the controls and collection locally against the retained report without provider calls.

```bash
export GO_IMAGE_ID=$(podman image inspect --format '{{.Id}}' "${GO_IMAGE:-docker.io/library/golang:1.25-bookworm}")
uv run --no-project python -I -B check.py controls
# OUT points to the original private run directory. Preserve the existing export.
cp -a "$OUT/share" "$OUT/previous-$(date +%s)"
if test -d "$OUT/share/sample"; then mv "$OUT/share/sample" "$OUT/sample-export-$(date +%s)"; fi
uv run --no-project python -I -B check.py sample "$OUT"
tar -C "$OUT/share" -czf "$OUT-rechecked.tar.gz" .
```

## Overnight comparison, December 24–25, 2026

Run bash overnight.sh from this directory with BASE pointing to the parent of the three source repositories. Set IMAGE, TARGET_MODEL, JUDGE_MODEL and CATALOG. Both container images must be local. The job uses fresh detached worktrees, a private temp directory and a harness snapshot under XDG_STATE_HOME (default ~/.local/state) in idea/coder-evals/coder-night-*. Preserve the directory for inspection. Its sibling tar.gz includes selected results from both panels. Do not publish either automatically. No interview calls, automatic retries or changes to installed roles and skills. Start no new panel in the last 30 minutes. Stop live work by 09:50 Oslo time, reserving time to package before 10:00 on December 25.

For a separate sample run, PANEL=guided is the default. PANEL=control omits the engineering reference. REPS defaults to one and accepts one to three. The overnight job runs guided then control with three repetitions each. Budget up to 48 targets, 48 judges and two analyses. An ordinary criterion failure does not stop the second panel. Inspect the private log on incomplete evidence. Never replace an earlier observation silently.

The guided panel supplies the pinned software-engineering body as common written reference material to every cell. It does not assert native loading. Only control B is a bare baseline. Compare guided AST against guided ST for the incremental role effect given the same full guidance. Compare guided AST with control AST to examine offering the engineering reference. Only guided AST supplies Coder with all three named prerequisites. The other Coder cells test omitted guidance. A BLOCKED response remains in the judge record and is excluded from Go execution. Inspect unstructured limitations manually. Do not treat a justified disclosure as a programming defect. The reference changes prompt length and is supplied in the brief, whereas the Go instructions are system factors. Panel order, a single task and repeated model judgments limit generalization.

Read the exported observations alongside original answers, judge evidence and test outcomes. Distinguish missing evidence, unsupported success claims, build errors, behavior failures and submitted test failures. Raw artifacts and logs stay local, including incomplete runs. Preserve share/sample.json and share/panel.json for offline recollection. Review any recheck as a separate export.
