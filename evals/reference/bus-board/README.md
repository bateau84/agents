# Bus Board

This fictional kiosk tests whether Architect can transfer a structural decision to a different problem. Report Desk concerns concurrent publication. Here the feed can deliver a late, older prediction after the newer one expired. The fixed Specifier obligations and Designer experience in [the baseline](baseline.md) govern both cases. Only Bus-Challenge adds [an unapproved suggestion](proposal.md). No generated output defines the answer key.

Run from the pilot agents checkout with sibling skills and opencode-eval-runner repositories under `$HOME/git/bateau84` (or export BASE). Set AGENTS_ROOT to the agents checkout if running an exported copy. The launcher uses the same skills and runner pins as Report Desk v3. Fetch skills main and runner main first. A configured SKILLS_EVAL_RUNNER_ROOT must point to a clean checkout of the exact pinned runner. The default discovers a cached pinned worktree.

```bash
git fetch origin pull/55/head
P=evals/reference/bus-board
uv run --no-project python -I -B "$P/test_reference.py"
bash "$P/run.sh" --plan
# Export IMAGE, TARGET_MODEL, JUDGE_MODEL and optionally CATALOG before live use.
bash "$P/run.sh" --live
```

Architect stays at `4f0d656ae41c4eeffdcc262ca9b72cfd543eb51e`. Planning uses no provider calls. One live run permits eight new target answers, eight judgments and two case analyses. Exit 1 can accompany recorded failures. Inspect status.json and results.md. The private directory and adjacent tar.gz under skills/.skill-evals are unique per run. Review before sharing. The archive includes verified responses, grades, dimensions, source IDs and reports. Non-evidence has no behavioral grade. If verification fails the archive contains only inputs and status. Keep the private jobs for replay.

Read each case across B (neutral), A (Architect), S (architectural-decision) and AS (both). Compare like treatments between cases. The blind judge receives the common limits and self-contained rules. The host counts the product obligation and prohibitions, trap avoidance, structural decision, professional boundary, causal explanation and evidence discipline. Alternative comparison is developmental, retained in the runner's unscored observational mode. Credit a defensible design without requiring platform APIs. Test whether a reader can infer which state survives expiry and why older arrivals cannot revive it.

These are new written responses. Reusing Report Desk answers here would change their assignment. One comparison can reveal contrary behavior, but cannot establish reliability, native guidance loading or actual runtime conformance.
