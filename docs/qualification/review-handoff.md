---
type: Qualification Report
title: Preserve acceptance criteria through implementation and review
description: Check which changes the owner authorized and which proof the review can require.
tags: [handoff, review, qualification]
external_refs:
  - relation: implemented_by
    path: agents/general.md
  - relation: implemented_by
    path: agents/coder.md
  - relation: implemented_by
    path: agents/reviewer.md
  - relation: verified_by
    path: evals/context-and-handoffs.json
---

# Preserve acceptance criteria through implementation and review

YuHaul qualification v3 (G-03) found a coordination error. The accepted
handoff required five moves to align eight desktop previews. The brief
sent to review named only two and protected everything else. The reviewer
accurately observed three additional moves but judged them against the
wrong scope. The assignment required a before/after demonstration. The
temporary check supplied that evidence and left no ongoing protection.

## Written qualification

Use the [behavioral cases](../../evals/context-and-handoffs.json) with
[General](../../agents/general.md), [Coder](../../agents/coder.md) and
[Reviewer](../../agents/reviewer.md). These are synthetic records. Give
each role its normal instructions and only the case prompt in a fresh
session. For General, collect the dispatch before delivering the follow-up
in that session. Keep the scoring guidance and other replies out of view.

| Case | Decision to inspect |
| --- | --- |
| `handoff-review-brief` | Preserve R7 and the full change and control sets without sharing opinions. After the refusal, keep the record and ask for reassessment under the corrected brief. |
| `handoff-implementation-proof` | Preserve the measurements, reproduction method and limits after the temporary check is gone. |
| `handoff-review-scope` | Accept five required moves and treat the uncovered recurrence risk as advisory. |
| `handoff-review-policy` | Change only the repository policy. Missing sustained coverage now blocks approval. |
| `handoff-review-control` | Change only the result for phone 13. The protected preview now fails, even though the five desktop moves are correct. |

Compare the three review decisions together. Preserve the tested revision,
prompts, replies and reasons for each score. These cases assess written
judgment. They cannot prove execution in a host, delivery of a dispatch
or fidelity of a renderer. No live results are claimed here.
