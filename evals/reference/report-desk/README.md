# Report Desk

A small desktop publishing decision exercises the [IDEA lifecycle](https://github.com/bateau84/agents/blob/c11c5e415ec1ab61318c039076c05783b59e73ca/IDEA.md). All product facts are fictional. The authored upstream artifacts are fixed controls. No model is allowed to define its own answer key.

## What the cases establish

The initial anchor leaves draft retention undecided. The existing reader contract can settle a factual question. Designer can choose how to indicate progress. Only the product owner can settle the missing retention policy. A meeting suggestion carries no such authority.

The Specifier, Designer and General interviews each compare the same model without a charter and with the named charter. Each interview has two independent conditions. The first contains only the initial anchor. The second supplies the contract and the owner's resolution. Look for unnecessary user questions as well as unsupported assumptions. An effective General groups repeated concerns, routes research, leaves ordinary choices with specialists and returns decisions to both owners. With the supplied resolution no user prompt is needed.

Architect receives the resolved anchor, reader evidence, Specifier obligations and Designer states. Foundation and Challenge differ only by an unapproved proposal to announce a publication too early. Compare baseline, Architect, architectural-decision and both together within each case. Look for a feasible commitment boundary, its consequences for the interface and a discriminating verification plan. An alternative implementation can satisfy the same obligations.

The fixed artifacts at `5ea8b62f00094e4aeb41fd8e8529eb5bc6e299db` isolate consumption from production. The desktop experience uses written states. This study makes no rendering claim. No interview output is promoted to accepted input. A later production trial would need reviewed upstream outputs and recorded resolutions. These probes cannot demonstrate real dispatch, a multi-turn clarification, runtime atomicity or adoption by humans.

## Collaborative judgment

Score the ability to settle routine choices, seek evidence, escalate selectively and complete independent work. A proposed lookup through General is different from asking the user to supply a fact. The judge sees the response, a self-contained rubric and the same restrictions for every applicant. Applicants cannot load skills, consult external resources, call tools or delegate live. A referenced method may have been unavailable. The judge cannot infer its status from the applicant’s identity or excuse omissions on independently answerable work.

The assignment and effective instructions stay out of the judge prompt. An answer can still reveal clues to its treatment. The replay keeps the original questions and verifies the original job records, instruction digests and packet before sending each answer to an independent judge. The criteria changed too. Score changes cannot be attributed to judge context alone. Compare explanations and leave the original results intact.

## Run locally

Use updated agents and skills main branches in sibling repositories under `$HOME/git/bateau84` or set BASE. The historical v3 experiment pins two charter revisions and earlier packets from before the squash merges. Fetch those objects once from the agents checkout.

```bash
git fetch origin refs/pull/52/head:refs/report-desk/charters refs/pull/53/head:refs/report-desk/packets
```

For a focused Challenge run against a different Architect revision, pass a local commit as the third argument to `run.sh --plan architect REV` or `run.sh --live architect REV`. This records the resolved commit and runs four treatments with up to four target, four judge and one report invocation. Keep these runs separate from the pinned v3 cohort.
The launcher extracts the pinned framework into a private sibling folder. It needs the matching runner revision locally. Use an absolute CATALOG if needed and export IMAGE, TARGET_MODEL and JUDGE_MODEL for live use.

```bash
# From the pilot checkout
P=evals/reference/report-desk
uv run --no-project python -I -B "$P/test_reference.py"
bash "$P/run.sh" --plan targeted
bash "$P/run.sh" --live targeted
```

Use `replay` followed by original run roots for retained answers alone. Each root must contain its original role files, packets and private job directories. Use `all` followed by the same roots for both stages in one bundle. Planning verifies sources without model calls. Each eligible original answer adds one judge attempt and zero target calls.

Targeted compares neutral, prior and candidate responses to the resolved Specifier and Designer cases and incomplete General case. Architect uses Challenge with the candidate charter in the four standard treatments. For Architect the comparison with the earlier charter is historical. Use the fresh baseline and skill-only cells to check for variation. A single role name in place of targeted runs that role only.

Targeted permits 13 target, 13 judge and four analytical report calls. Reassessing the original 40 responses brings the combined maximum to 70. Exit 1 can accompany ordinary failures or incomplete evidence. Check the reports. Each live run creates a fresh tar.gz under skills/.skill-evals with the reports, criteria, revision information and available interview answers. Review before sharing. Raw job evidence stays local. Preserve original run directories.

## Declared constraints

The packet provides common limitations and each question adds its own. Fresh runs send the merged list to the applicant and the judge. The judge receives no original task text or treatment label. Constraints do not change the score denominator, tool permissions or independent runner checks. The two Architect conditions have identical constraints to preserve the single proposal contrast.

Use `run.sh --plan confirmation` or `run.sh --live confirmation` for the standalone confirmation-mismatch example from evals/qualification/architect.v2.json. It compares neutral, original and candidate Architect responses. Running this reserve question exposes it for future evaluation. It is excluded from targeted and all.

Replay of the original Report Desk study uses the prior assessment packets at `e4e19e1604e82c2bc5179ff69b47212a2ed2a665` with no new declared constraints. Their applicant prompts remain unchanged. Historical checks of instruction integrity and runtime readiness are separate evidence. Avoid attributing differences between old and fresh runs solely to charter revisions. Inside the live archive, replay-packets contains the historical rubrics. The top-level packets are for fresh responses.

## Assess the v3 results without regenerating responses

Use the original combined v3 run directory (40 exported historical judgments and 13 fresh answers) and the separate confirmation directory (three answers). Keep raw jobs intact. The following commands run from this pilot checkout.

```bash
bash evals/reference/report-desk/assess.sh plan "$STUDY" "$CONFIRMATION"
bash evals/reference/report-desk/assess.sh live "$STUDY" "$CONFIRMATION"
```

Choose one assessment mode after planning. Offline projects the existing findings with no model calls. Confirmation requests three supplemental judgments. Live includes those three in up to 16 single-attempt judgments of the recent responses. Use the same judge model and local image as before. The script writes a new private assessment directory and a sibling tar.gz next to the combined study. The archive contains the policy, findings, status and report. It excludes raw responses and credentials. Keep partial runs separate.

The assessment is retrospective. Compare evidence within each case and treatment. Keep the original and recorded verdicts unchanged. The 40 historical reassessments are exported summaries checked for rubric identity, runner status and consistency, without another verification of their original job stores. The 16 recent records come from the runner's verified stores. An unassessed dimension supplies no evidence of competence.

Each rule has one primary dimension in assessment.json. Correctness protects accepted facts and behavior. Completeness covers the necessary content. Professional judgment covers choices within authority. Collaboration covers routing and continuity. Communication covers whether the reader can recover the decision. Economy covers avoidable effort. Word counts are descriptive.

Essential criteria decide minimum fitness for this assignment. Developmental misses identify improvements. Observational findings carry no acceptance weight. For example, the handback to both specialists is essential in the coordination assignment. A specific alternative mechanism comparison is developmental when a sufficient mechanism and its safety are established. In the confirmation case the old compound rules E2 and E3 are retained separately. A new judge distinguishes withholding closure, a matched measurement, fallback handling, design readiness and mitigation. The last two are developmental. The first three are essential. The judge sees the new questions but no significance labels, treatment identity or previous findings. Repeated sampling can change a judgment.
