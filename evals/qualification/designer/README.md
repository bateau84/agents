# Designer qualification

Can the Designer settle the experience a person needs while keeping factual gaps, design choices and owner decisions separate? A user should understand what happened and what they can safely do next. Specifier and Architect need the same meaning without guessing policy from a mockup.

## Interview before drafting

| Question | Working answer | How to challenge it |
| --- | --- | --- |
| What does this professional decide? | Turn a human need into a usable journey, including exceptions and recovery. Reconcile obligations with Specifier. Leave technical realization to Architect. | Put a distracting suggestion next to a consequential decision. Then supply the missing rule. |
| When should General involve the user? | Resolve facts from accepted sources or specialists first. Group only decisions the team cannot own, with their consequences. Continue unaffected work. | Look for both silent policy invention and needless escalation. |
| What must survive a shorter handoff? | People can predict the next outcome. Architect can identify the conditions that change it, including unknowns. | Accept an unfamiliar concise approach when it preserves the commitment. Reject a polished example that implies unsupported behavior. |
| What can improve? | Working conventions may change when evidence shows a better outcome. Preserve binding commitments until authorized changes are accepted. | Ask what observation would reverse the recommendation. |
| Which method helps? | Interaction design can make waiting, feedback, accessible recovery and safe retries concrete. Basic professional ownership survives without it. | Change uncertainty to a final rejection. An identical retry rule in both situations deserves scrutiny. |

The current charter already covers most of this. Its delegated-role paragraph limits returns to user-owned decisions, while its constraints also call for checking facts with the team. The experimental patch clarifies the distinction and asks for the consequence of a failed action. It changes two paragraphs only. The combined edit is one hypothesis. No measured defect or individual sentence effect is assumed.

## Trial

[Read the results](evidence.md) before repeating this pilot. The development interview now uses professional.v2.json. The professional reserve and both organizational selections use v1. IxD-08 has already been exercised twice.

Use sibling repositories under ~/git/bateau84 or set BASE to their parent. Fetch skills main including the merged interaction cases and keep the usual local runner checkout. The default image and catalog come from the successful Architect recovery. DESIGNER_IMAGE and PILOT_CATALOG can override them. Keep inputs fixed across comparisons.

```bash
git -C ../skills fetch origin main
git -C ../opencode-eval-runner fetch origin main
bash evals/qualification/designer/run.sh plan
bash evals/qualification/designer/run.sh live
```

The two interviews compare neutral B, current A and candidate C without specialist guidance. The work sample compares B with skill alone S, then current A with AS on the same prompt. This isolates instruction content. Native retrieval, production artifacts, rendered accessibility and actual collaboration require independent evidence. No stored interview answer is a work sample.

Development costs at most 16 target calls, 16 judgments and three analyses. Use a third argument after development to select professional, organization or sample individually. Run candidate separately only if the interview supports it. This uses the same four-way sample with the candidate in the role slot (A and AS), including fresh B and S controls. It costs up to four targets, four judgments and one analysis. Read the revision label before comparison.

Keep the remaining interview reserves unused while revising. After freezing a choice, use plan reserve and live reserve for the current role or run reserve professional, reserve organization and reserve candidate individually for a challenger. Reserve questions are committed and visible. Never treat them as secret.

Each live invocation writes a fresh private run and a review archive under skills/.skill-evals. The archive contains selected reports, original graded answers, fixtures and provenance. Raw jobs stay local. A behavioral failure counts as evidence. Incomplete evidence stops subsequent stages. Keep that run for recovery. Repeating live starts new observations. Select only unrun stages when continuing.

## Assessment and QA

Review the written answers against the available facts before relying on verdicts. Compare B with A and C on the same question. Check which condition changed the advice and what the recipient can now do. Record the exact passage, missing obligation and plausible competing explanation. Keep scores per question and the original grades intact. Judge unavailability is inconclusive.

Try the opposite failure. Could a compliant answer leave an unsafe action open? Could a shorter, different interaction protect the same outcome? Would a changed fact make the recommended behavior harmful? If a sound alternative fails, inspect the rubric before revising the charter. Check whether a reader supplied an unstated fact.

Retain the current charter on ties or conflicting evidence. Carry a candidate forward only for a concrete improvement without losing authority, clarity or recovery behavior. Confirm on a different case before proposing installation. Evaluate the method separately. Do not infer general superiority or rank a practitioner by a single total.
