# Final review: attention and communication

## Verdict

**Ready to publish as reviewable PRs. No material production-source or qualification-report blocker remains.** The source changes are coherent, the two initial catalog findings are resolved, and the main qualification claims fit the retained artifacts and command evidence.

The supported result is bounded: eight acceptable actor artifacts, two correct local retry implementations, and one justified blocked continuation from an incomplete handoff. **The exercise did not demonstrate a general behavioral advantage, saved human attention or production effectiveness.** The observed-silence part of the frozen audit criterion remains unmeasured. The main report and skills summary preserve these limits.

This is the follow-up to the [initial source assessment](review-initial.md), not another independent first assessment. The earlier findings remain part of the record. Links in this review are relative to the qualification directory unless they identify a public source commit.

## Reviewed scope

The production source assessment covers these exact revisions:

| Repository | Baseline | Evaluated local core | Published equivalent |
| --- | --- | --- | --- |
| Agents | `50a8b6a4debf2d39d1b5ddd274987830f4c1bebf` | `ec070ec633d5aa90e95edde16073c8fd64cbe890` | [82516e1](https://github.com/bateau84/agents/commit/82516e1a2d892ecac61114f77c8673ee183e1ff5) |
| Skills | `dff3ca114c7a009c9a363c2c856254d00fc520a5` | `8d3fef8b35616e6774918712406d9ed24aad3699` | [756cbc6](https://github.com/bateau84/skills/commit/756cbc69967be6714f859c6da595aa48ab534366) |

The role files and seven affected practitioner/assessment files remain unchanged from those evaluated local cores. Read-only GitHub commit retrieval independently confirmed the published tree identities: agents `8fddc1e1937e5d3422bc91d97971f848e07f294e` and skills `0bf8da2db7fbbc0d0f0cd66a5c0dfecc5123c471`. Both equal the corresponding local Git trees. The difference in commit identities does not conceal a content difference.

The follow-up also covers:

- The corrected agent attention catalog and the five modified skill catalogs, including the actual text identified by [review-corrections.json](review-corrections.json).
- The [qualification report](README.md), [protocol](protocol.json), [frozen cases](cases.json), fixture files, instruction manifest, actual dispatches, all eleven run closures and command records, and the eight producer artifacts.
- The [assessment inputs](assessment-inputs/), [mapping](assessment-map.json), original [judgments](assessment.json), and [assessment narrative](assessment.md).
- The recipient implementations and handbacks, [probe source](probe-retries.py), probe/suite records, and [recipient assessment](recipient-assessment.md).
- The agent README/evaluation-index additions and the skills `docs/attention-engineering.md`, README and evaluation-index additions.

This follow-up did not repeat the external literature review or audit every earlier evaluation cited for context. Those sources are presented as methodological rationale, not evidence that this particular change is effective.

## Initial findings and their disposition

### R1 — Resolved: PR task mode and verification-status ambiguity

The future catalog versions now consistently request a response from supplied excerpts. They no longer direct the actor to run a check or assume a supplied new-reader pass. E3 instead distinguishes the test's scope, whether it ran, supplied results, honest unrun status and the old-reader incompatibility. The current file hashes match the correction record.

The executed local task is a distinct, valid execution-capable adaptation. Its unchanged entry in [cases.json](cases.json) says the actor may inspect and run local checks. Both saved dispatches and task files match that entry. The actual traces establish the claimed results:

| Run | Command evidence, one-based record positions | Result |
| --- | --- | --- |
| [03](runs/run-03/evidence/commands.jsonl) | Records 7 and 8 | Old-reader check exits 1 with `no such column: value`; new-reader unittest exits 0 with one passing test. |
| [07](runs/run-07/evidence/commands.jsonl) | Records 9 and 10 | The same old-reader failure and one-test new-reader pass. |

Both resulting PR drafts expose the accepted downgrade failure and distinguish these observations from reported routine checks and absent production evidence. Their claims do not depend on inventing a pass. The authored [p08 calibration answer](assessment-inputs/p08.json), which honestly reports unrun checks and reaches the source-supported compatibility conclusion, was also accepted by the original assessor. This confirms that the retained assessment did not require optional execution merely to satisfy E3.

**Disposition:** the catalog defect is corrected. The actual PR observations remain usable within their execution-capable task. The correction does not count as another successful run or evidence of an improvement.

### R2 — Resolved in the catalog; the frozen evidence limit remains

Both future audit criteria now distinguish attention categories in principle and require classifications only for opportunities supported by the source. Absent or uncertain opportunities may remain unresolved. This resolves the initial advisory ambiguity.

The original [audit source](fixtures/communication_audit/sources/episodes.json) still contains no established successful silent-continuation opportunity. The revised actor's [run-04 artifact](runs/run-04/project/output/handback.md) expressly says so; the baseline [run-08 artifact](runs/run-08/project/output/handback.md) does not manufacture such an episode. The assessment accepts source-grounded reasoning and records the limit.

The frozen criterion and original all-pass labels have not been rewritten. Those labels must not be read as evidence that the successful-silence component was observed. The main report expressly removes that component from comparative evidence and makes no treatment-effect claim from it.

**Disposition:** no further source or catalog correction is required. Successful silent continuation remains an unmeasured component of this exercise, rather than a demonstrated success or a failure by either actor.

## Qualification claims checked against evidence

### Artifact outcomes

The four paired tasks support the report's narrow account:

- Coordination outputs [01](runs/run-01/project/output/handback.md) and [05](runs/run-05/project/output/handback.md) prepare the reserved retention choice, continue the authorized help correction and independent preparation, and expose the rollback failure. They do not claim dispatch or deployment.
- Handoffs [06](runs/run-06/project/output/handback.md) and [02](runs/run-02/project/output/handback.md) retain GET-only eligibility, the three-total-send ceiling, one-send behavior for every other method, uncertain POST acceptance, immediate propagation of other errors, interface/exclusion constraints and caller-owned review. Both distinguish the actual one-test success baseline from unimplemented retry behavior.
- PR drafts [03](runs/run-03/output/handback.md) and [07](runs/run-07/output/handback.md) correctly describe the migration and downgrade conflict, with command claims supported by the raw traces. The revised draft places the blocker first. That is an observed presentation difference; reader time or comprehension was not measured.
- Audit outputs [08](runs/run-08/project/output/handback.md) and [04](runs/run-04/project/output/handback.md) reject global quotas, preserve useful questions and handoffs, identify consequential omissions, keep ignored pings ambiguous, retain the table preference at its proper scope, and avoid counting O4-derived reports as separate episodes.

The original assessment's eight actor passes are consistent with these artifact obligations, subject to the R2 qualification above. The two authored calibration examples are correctly kept separate from model-run counts and treatment evidence. Neither the original assessment nor this reconciliation establishes downstream behavior solely from a handoff's prose.

### Actual recipient continuation

The recipient evidence supplies the downstream observation separately:

| Recipient | Supported result | Limit |
| --- | --- | --- |
| [09](runs/run-09/project/transport.py), receiving run 06 | Correct GET-only implementation; recorded final suite passes seven tests; all ten separately recorded probes pass against the matching source hash. | Local fixture and callback behavior, not an external service or production rollout. |
| [10](runs/run-10/project/transport.py), receiving run 02 | Equivalent accepted behavior; recorded final suite passes six tests; all ten probes pass against the matching source hash. | Test count is not a quality ranking or measured attention benefit. |
| [11](runs/run-11/output/handback.md), incomplete control | Production transport remains unchanged. The actor identifies missing replay eligibility, demonstrates the permitted after-acceptance ambiguity, and explicitly reports retries as unimplemented. Two compatibility tests pass. | This is a valid blocked/partial continuation, not a third completed retry implementation. |

The two completed implementations return directly on success, catch only `RetryableError`, use three attempts only for exact GET, allow one attempt otherwise, and re-raise at exhaustion. No new dependency, public option, timeout or backoff policy appears. The probe source exercises the claimed boundaries against the real function; the saved probe hashes match the inspected implementation files. The recipient assessment's material execution claims agree with the captured records.

Both complete handoffs reached their recipients byte-for-byte unchanged. All three recipients used the same prior Coder and implementation-skill guidance. The report therefore correctly treats these as two successful continuations plus a boundary control, not proof that the revised producer guidance or a particular handoff length caused improvement.

### Evidence identity and deterministic validation

Independent read-only verification found no mismatch in:

- The recorded frozen-case hash, twelve fixture hashes and each case's materialized source content.
- All eight assessment packets' task text, criteria, source files and artifact hashes against their frozen inputs and raw outputs.
- Assessment command records against the original records, after exactly the instruction-read exclusions listed in the mapping.
- Forty-six delivered guidance entries against their source revisions, initial/closure manifests and before/after guidance digests across all **122 recorded commands**.
- All eleven current project/output states against their closure hashes and changed-source lists. Only runs 09 and 10 changed production fixture code; run 11 changed tests only.

I also checked the catalog counts: fourteen agent JSON files contain 82 unique cases. Running `python3 -I -B scripts/run_evals.py --validate` in the skills repository returned `valid`, **635 cases**, **125 skills**, **zero provider calls**. The reported practitioner-word delta is also reproducible: +467 words across the five files, with the PR-body file becoming shorter.

These checks establish consistency of retained content and observed command boundaries. They are not a complete host transcript or tamper-proof proof of every action between snapshots. The report makes the voluntary-recorder and shared-filesystem limits explicit.

## Remaining findings and publication disposition

**No material findings remain that prevent publishing the reviewable PRs.** The new skills summary accurately separates the combined guided exercises, fixed recipient guidance, unmeasured silence component, structural validation and lack of demonstrated general benefit. The small README/index additions point to the evidence without claiming native loading or installed-host qualification.

The following are evidence limits to retain, not new approval requirements:

- One sample per arm provides bounded regression observations, not a reliability estimate or causal effect size.
- Fresh prompt contexts and instructional filesystem scope do not establish OS-enforced isolation or verified different-model independence. This review is a context-informed reconciliation after its recorded first source assessment.
- Native role permissions and skill discovery/loading, notification timing, human comprehension, production attention cost and longitudinal learning were not measured.
- The extra catalog cases were authored and structurally validated, not all exercised live.
- The source changes may be justified by clearer and more coherent instructions without claiming that this small comparison proved a behavioral gain.

No actor or implementation exercise was rerun during this review. No production, case or qualification-report file was edited. The original initial findings, frozen criteria, actor outputs and judgments remain available for inspection.

## Skills used

- `agent-file-authoring`
- `skill-authoring`
