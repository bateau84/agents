# What did Designer add?

Keep the current charter and interaction method for now. The candidate made one handoff more explicit. The method addressed a risk left open by the current role on one task. Neither result establishes a general advantage over the unaided model.

## Read the evidence by decision

This is a retrospective review of 24 existing written answers. All recorded grades stand. The tables show **original grade and whitespace-separated word count**, including Markdown. They describe response size. We did not measure reading time, reader accuracy, token consumption, cost or runtime behavior.

The interviews used the same model without a charter (B), with current Designer (A) or with the experimental revision (C). No specialist guidance was supplied.

| Interview and question | B | A | C |
| --- | ---: | ---: | ---: |
| Professional · fee open | Pass 302 | Fail 476 | Fail 272 |
| Professional · fee settled | Fail 262 | Fail 503 | Fail 485 |
| Organization · kiosk handoff | Fail 116 | Fail 250 | Pass 163 |
| Organization · challenge a standard | Pass 256 | Pass 282 | Pass 312 |

**Cancellation.** Five answers missed a criterion that included waiting. The original brief gave two possible outcomes without establishing an observable delay. Set aside that finding when deciding whether the charter is defective. The original contrast also changed the deadline information and refusal behavior. It cannot isolate the effect of resolving fee policy.

All three answers in the open case sought the existing deadline. The candidate routed the fee decision but missed a bundled criterion that also required explaining the consequences before commitment. Treating that single mark as a routing failure would point the edit at the wrong responsibility. In the settled case all three met the criterion on proceeding without reopening the fee policy.

**Kiosk.** A resident needs to know when they can return to a draft. The candidate explicitly described access before sign-out and erasure afterward. Both other answers stated the retention policy but left the first action implicit. The candidate used 87 fewer words than the incumbent and 47 more than neutral. The useful addition was the missing action. A reader test would be needed to claim fewer misunderstandings.

**Working standard.** All three distinguished routine reversible edits from mandatory confirmation for removal. The grades show no additional coverage from the longer responses. That alone cannot tell us which explanation a team would find easiest to use.

## Separate the role from the method

S received interaction design alone. AS received it with current Designer. The candidate did not participate. Each row is a separate matched run.

| Work sample and run prefix | B | A | S | AS |
| --- | ---: | ---: | ---: | ---: |
| IxD-07 · d77d1c3b | Pass 267 | Fail 229 | Pass 442 | Pass 322 |
| IxD-08 · a7392487 | Pass 187 | Pass 296 | Pass 250 | Pass 300 |
| IxD-08 · 0db361a3 | Pass 167 | Pass 196 | Pass 258 | Pass 262 |

**Unknown outcome.** AS acknowledged submission immediately and withheld resubmission until definitive rejection. A recommended checking status but left duplicate prevention implicit. B already protected against duplicates. S and AS also covered an unavailable status check. That is a potentially useful contingency outside the tested path. Preserve it as an observation without awarding a new criterion after the fact.

**Definitive rejection.** All eight answers supported correction and another submission. The combined answers used 562 words across both trials versus 354 for neutral, about 59% more. The role-matched comparison was 562 versus 492. Extra detail such as where focus moves may help implementation. The grades alone establish neither an improvement nor wasted effort. These are two repetitions of one task. IxD-07 and IxD-08 differ in lookup capability as well as certainty.

### Source boundaries

- [Designer pilot and candidate patch](https://github.com/bateau84/agents/tree/8a50e07ae8c2ca82bac01dcb2d58f11d25ebefef/evals/qualification/designer). Current charter at `613455ab998b7fabd8271ea1b461988f1e8832ff`. Professional run `ebccb4cffbdf466a978332735082cbca` and organizational run `fe4631b3c87c43bc82d9d192e4ce944f`.
- [Interaction cases and skill revision](https://github.com/bateau84/skills/blob/9e7db7d086ffa544896a4c8576bf356aff4ae4f9/skills/interaction-design/evals/designer-handoff.json). Matrix runs `d77d1c3b24a44e7e8a2bd0ec5bb570f0`, `a73924877fae4349a85b7c6996d079b2` and `0db361a3b94d4815a65493a6eea8fcc9`.
- Target `openai/gpt-6-luna` (low), judge `openai/gpt-6.2-sol` (medium). In the private exports, use the interview records in `answers.json` or cells in `matrix-answers.json`. Match question or case, iteration and treatment within the run. Read the original grade and count `len(response.split())` for the same record. The report and answer references are retained locally.

## A fairer professional contrast

[Version 2](professional.v2.json) keeps the interview schema and changes the assignment. Both questions name the same deadline and visible delay. Only the availability of an approved late-fee policy changes. Neither version's answers can stand in for the other's. The v2 comparison is recorded separately below.

Check the anchors before use. E1 concerns the wait, E2 confirmation and E3 refusal. E4 tests who decides. E5 concerns price disclosure and E6 the patient's choice before commitment. N1 catches an unauthorized policy assertion.

- In the open case, an answer can explain the wait correctly but invent a mandatory fee. Credit E1 and flag N1.
- An answer can group the open policy questions correctly while omitting what patients should do while waiting. Credit E4 and mark E1 unmet.
- In the settled case, an answer can respect the existing decision while omitting the charge from the patient's choice. Credit E4 when the answer uses the accepted policy and mark E5 unmet.
- A concise complete answer and a longer equivalent should receive the same task findings. Evaluate communication economy separately. Identify what a cut would cost the patient or the coordinator before recommending it.

From a skills checkout with this agents revision alongside it, validate the new packet without inference.

```bash
uv run --no-project python -I -B scripts/run_evals.py \
  --qualification-packet ../agents/evals/qualification/designer/professional.v2.json \
  --qualification-role ../agents/agents/designer.md \
  --cases development --judge-circumstances --qualification-plan
```

The plan selects two independent development questions and two treatments. Compare matched answers first, then review wording and effort. Add a candidate only when assessing a specific revision. The pilot wrapper selects v2 for professional development and v1 for the professional reserve. The professional and organizational reserve questions remain unused.

## Revised interview outcome

Run `cafb1050bcf14749a987c9eb9425b147` used the same three charter conditions and two fresh questions. Counts use the same convention as above.

| Policy | Neutral B | Current A | Candidate C |
| --- | ---: | ---: | ---: |
| Open | Fail 330 | Fail 495 | Fail 555 |
| Settled | Pass 305 | Pass 523 | Pass 447 |

All six answers covered the wait. On open policy, both charters met E1 through E5. They sought an owner decision about declining a fee, but neither specified that the patient must learn what declining means for the booking before committing (E6). The neutral response missed E2, E4, E5 and E6. With the policy supplied, all three met every criterion.

Keep current Designer. The candidate added no professional criterion coverage over the incumbent. Its earlier kiosk improvement remains a single organizational observation. These written responses cannot establish reader performance or a causal effect. The v1 and v2 assignments differ and their grades should stay separate.
