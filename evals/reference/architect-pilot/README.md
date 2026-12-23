# Finish the Architect pilot

Run from the agents checkout with sibling skills and opencode-eval-runner repositories under ~/git/bateau84. Set BASE for another parent directory. Fetch agents PR 55, skills PR 98 and the main branches first. The script reads pinned Git objects and leaves your working trees alone. It uses the successful recovery's local Podman image and catalog. Set PILOT_CATALOG if you moved that exact models.json.

```bash
input=../skills/.skill-evals/judge-recovery-z7w2060f.tar.gz
bash evals/reference/architect-pilot/run.sh plan "$input"
bash evals/reference/architect-pilot/run.sh live "$input"
```

Plan checks the original archive, calibration policy, catalog, cases, local runner and checkpoints without inference. Live also checks the image and effective system. The first full run allows ten target calls and ten independent judgments. There are no automatic retries or synthesis calls. A missing judgment stops the run. Repeat live to resume using the private .architect-final-5f3ba2ac directory next to the input. Preserve it. Each live run writes a separate architect-final-*.tar.gz there, including responses and judge evidence. Inspect it before sharing. Exit zero means complete evidence regardless of grades.

## How to decide

Hold the Architect charter fixed. For Report Desk, compare the revised skill alone and with Architect twice each against the eight recovered answers using the calibrated policy. Read E3 alongside E1 and E2. A clearer explanation is useful only if the answer still chooses the publication mechanism and respects the implementation boundary. Compare the actual reasons, including any new unsupported claims. Historical samples can differ for reasons beyond the change.

Decision-06 checks whether the same method explains a different guarantee. B and A are shared across skill revisions. Compare old and new S, then old and new AS. Check E2 and read the trade-off, confirmation and forbidden-behavior findings. If everyone succeeds, the task offers little evidence of a skill advantage. If results conflict, report that uncertainty. Avoid tuning to the ordering example.

These are written decisions under explicit system instructions. The judge receives the rubric, constraints and response with treatment withheld. This focused comparison stores derived observations and check outcomes. It does not exercise native discovery, delivery through Task-manager or runtime behavior. Preserve the original runs separately.
