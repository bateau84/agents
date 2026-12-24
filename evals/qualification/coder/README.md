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

Start with results.md under each stage. Compare written pairs using interview.md. In the sample, compare B with A for Coder alone. S adds golang-common-practice and T adds golang-testing. Compare A with AS, AT and AST, then inspect S, T and ST for the same skills without Coder. Only compare complete observations. Look for test cases the skill added and implementation defects it prevented or introduced. A single work sample tests the supplied instructions on this task. Native skill discovery, production integration and a live Reviewer cycle remain untested.

The sample requires one raw Go file including tests. Before live calls the launcher checks a correct implementation and a failed-retry defect. Each graded file, including rubric failures, runs unchanged with the independent oracle in a fresh offline Podman container without host mounts. The module targets Go 1.22 on the recorded toolchain. Read observations.md beside matrix-answers.json. A passing run shows that the combined tests passed. It cannot establish algorithmic complexity or prove the submitted tests would detect a fault. Build failures can include formatting mistakes. Inspect the source before drawing conclusions. The Go result never replaces a judge grade.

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
