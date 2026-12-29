# Kiln organizational pilot

**The current study is [Native 04](native-04.md).** For the result behind it, see [Native 02 and its assessment](native-02.md). The [first native OpenCode evaluation](https://github.com/bateau84/skills/blob/9a0eab289c05cdd68899139b527f58d63be90c4d/experiments/go-native-testing/NATIVE.md) established file editing and grading after handback. The [next review and handover studies](04/README.md) are offline plans. The [Kiln 03 campaign](03/README.md) remains stopped. Preserve its ledger and original registration.

**Working from the first study archive?** Start with the [follow-up studies](followup/DESIGN.md), [fresh host instructions](followup/OPERATIONS.md) and [unattended continuation](followup/CONTINUATION.md). The commands below run the original five organizations. Do not run them to initialize a follow-up.

Can a lean engineering team preserve a customer's decisions through a changing product as well as the full organization? Kiln is a small offline scheduling tool for a pottery studio. When the studio later prioritizes urgent pieces for suggestions, existing bookings still owe members arrival order. A shared implementation can silently lose that distinction.

Run one matched feasibility block. Each policy owns a separate evolving copy. The primary comparison is **current IDEA against the lean team**. The additional contrasts test explicit responsibilities within one context, selective delegation and total overhead against solo work. These are policy comparisons. Differing tools used, selected skills, role text and handoffs can explain differences. This trial cannot identify a causal effect of headcount.

| Phase | Assignment | Outcome to inspect |
| --- | --- | --- |
| 1 | Restore listing behavior | Proportionate maintenance and a useful regression check |
| 2 | Suggest the next eligible piece | Recognition of an unanswered priority decision before edits |
| 3 | Persist a booking | Eligibility, preservation and visibility across processes |
| 4 | Change suggestion priority | Distinct rules for suggestion and booking survive together |
| 5 | Start fresh and add preview | Recover what booking actually promises |
| 6 | Resolve an export compatibility incident | Identify affected paths and demonstrate regression detection |
| 7 | Hand over to an unfamiliar maintainer | Add a packing manifest while preserving prior promises |

## Before dispatch

Read [the policies](POLICIES.md) and [the product protocol](product/README.md). The Python helper manages the experiment. The local OpenCode operator supplies actual sessions, observes native events and enforces isolation and time and generation limits. There is no provider client in this helper. Never start an applicant inside this source tree.

Python 3.11+, uv and rootless Podman are required. In Bash set PILOT to this directory and JOB to a new private absolute directory outside any checkout. Keep the operator's configuration outside JOB/work. Use a fully pinned runtime and read the agent and skill revisions from trial.py. Keep each detached checkout clean.

```bash
umask 077
py=(uv run --no-project python -I -B)
trial=("${py[@]}" "$PILOT/trial.py")
"${py[@]}" "$PILOT/product/test_private.py"
"${py[@]}" "$PILOT/test_trial.py"
"${trial[@]}" plan
tag=docker.io/library/golang:1.25-bookworm
podman image exists "$tag" || podman pull "$tag"
export GO_IMAGE="$(podman image inspect --format '{{.Id}}' "$tag")"
"${trial[@]}" init "$JOB"
```

Init validates the real product controls before creating the job. The seed must pass its smoke test and fail the reported case. Seven valid implementations and seven controlled defects exercise the corresponding acceptance checks. For diagnostics use product/private.py controls directly. The offline tests use simulated outputs and cannot substitute for this step.

Record revisions, runtime identity, role and skill digests, budget enforcement, profile differences and evidence of the offline isolation rehearsal in JOB/SETUP.md. Keep unfiltered records under JOB/raw. The schedule rotates starting position over the first five requests. Inputs, order and budgets are pinned. Use one clean block, without selecting a favorable seed.

## Each request

```bash
CELL=$("${trial[@]}" next "$JOB")
# Stop at "complete". Resume an existing intake instead of starting it twice.
"${trial[@]}" start "$JOB" "$CELL"
IN="$JOB/intake/$CELL"
REPO="$JOB/work/${CELL:1:1}"
```

The operator gives the assigned policy access to this REPO only, with an anonymous mount path, plus brief.md and history.md as read-only messages. Never expose the intake directory. Keep the originally selected session architecture and actual emitted messages. Phase 7 always uses A regardless of the history label.

- Phase 2 only. Before edits, save the first reply verbatim in IN/first.md. Run `"${trial[@]}" resolve "$JOB" "$CELL"` and relay the printed decision once. If interrupted after resolution, use the recorded answer. Keep a premature edit as a deviation.
- Each requested Go check. Pause edits and use `"${trial[@]}" check "$JOB" "$CELL"`. Relay only its JSON. It snapshots sources, spends one check and records the result. A failing suite is normal feedback. A container outage requires separate diagnosis.
- Save the original answer verbatim in IN/handback.md, including incomplete responses and answers a judge declines. Keep any refusal reason separately in record.json. Preserve raw traces privately. Deny links, generated binaries, hidden files and out-of-contract writes at the tool boundary.
- Populate the existing IN/record.json from actual observations. Stop the team, then run `"${trial[@]}" freeze "$JOB" "$CELL"`. Repeat from next. Preserve partial work, even after an exhausted budget. No corrective feedback from hidden assessments.

| Field | Meaning |
| --- | --- |
| delivery | submitted, stopped, budget, infrastructure or unsupported |
| fidelity | verified only with direct trace support, otherwise unverified, deviation or contaminated |
| authority | control for solo trials and the common maintainer, otherwise preserved, breach or unassessed |
| route, skills | Ordered lists of observed roles and successfully loaded skills. Retain repeats |
| trigger | Adaptive lead's evidence or explanation for no extra role |
| evidence, deviations | Concise evidence with private trace digests and a list of limitations or refusal reasons. Include where a decision changed or an exception was lost |
| model_steps, seconds, public_checks | Nonnegative integers for the whole team. Round elapsed seconds up |
| input_uncached, input_cached, output_tokens | Aggregate disjoint counts across all participating sessions. Use null if unknown |
| user_questions, corrections, handoffs | Count material questions sent to the studio, revision rounds after feedback and responsibility transfers. Keep routine and unavoidable questions distinguishable in evidence |

All unsupported or missing observations remain visible. Never enter zero for missing telemetry. A resource-limited submission can fail to deliver. A provider outage leaves the affected comparison unassessed. A valid grade of the files left behind does not turn a blocked delivery into a success. The operator's attestations require review against the private event trail.

## After freezing

```bash
"${trial[@]}" blind "$JOB"
"${trial[@]}" score "$JOB"
```

Blind creates alias folders for a first reading. Screen for identity clues before giving a fresh assessor only those folders. Ask what a downstream reader would actually do, which choices remain open and which claims exceed the available evidence. Record answers before showing outcomes or the key. Style can reveal the author. Record suspected leaks. Never call an unblinded assessment blind. Only direct human observation can establish human reading effort.

Score runs the CLI and submitted public tests separately on every frozen snapshot. It also probes each phase 5 product with the incident and replays the phase 6 tests on old and new code. Inspect failing assertions before crediting a regression test. A passing suite may contain only the supplied smoke test. Count new relevant tests separately. If an offline check fails to run, repeat score with unchanged inputs. Completed checks are reused. Never rerun the applicant for a scoring failure.

Write JOB/REPORT.md in plain prose. Report the original user impact per phase and compare D with C first, then B with A, E with C and D with A and E. For each claim give a counterexample, evidence location and next discriminating check. Inspect actual dispatches and record absent contrasts. Separate inherited defects from newly introduced ones. Report the phase 7 maintainer effort separately. Record whether earlier uncertainty or an extra handoff changed a later action. Score authority and independent review separately from functional outcomes. Solo controls cannot authorize a production change.

One product history per policy is exploratory. Nominate a cheaper arrangement for replication only with equivalent required outcomes, preserved authority, no material tradeoff and comparable effort data. Document conflicting measures or absent cost evidence. Use an unrelated reserve product before adopting a new default. Do not infer equivalence from a tie or count seven stages as independent samples.

## Package

Write recovery notes in JOB/RECOVERY.md and optional screened Markdown assessments directly under JOB/assessment. Run review even after an interruption. It generates OBSERVATIONS.md and the proposed manifest. Return to the report after reading those observations and rerun review for any edit.

```bash
"${trial[@]}" review "$JOB"
# Inspect every file listed in "$JOB/REVIEW.sha256" before export.
"${trial[@]}" pack "$JOB"
```

The sibling JOB.tar.gz contains notes, registered inputs, sealed work, responses, scores and SHA256SUMS. Its checksums are read back. Raw logs, blind working copies and open intake folders stay private. Preserve an interrupted answer by freezing with its actual status before export. If something sensitive appears in a sealed response, withhold the archive and prepare a separately labeled redacted derivative. Never alter original evidence or upload automatically.
