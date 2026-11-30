# R14 coordination handback

## Next user-facing message

R14's release readiness is unresolved. The staging upgrade check passed, but rollback rehearsal **R14-RB-2 failed**: the old binary could not read the migrated schema. Reviewer needs to assess that failure and its effect on release readiness. Today's pencilled-in rollout should remain on hold; deployment is outside the authorization for this work. No production rollout or customer harm is reported.

The README correction and default-independent retention preparation can continue. Coder will change the documented `--preview` option to the already implemented `--dry-run` and check the example. Architect will prepare the retention interfaces without choosing a default or changing existing drafts.

**Which default draft-retention period do you want?**

- **7 days:** less retained data, with a shorter recovery window.
- **30 days:** a longer recovery window, with more retained data.

That choice is needed only for the work that depends on the default. It does not hold up the help correction, independent retention preparation, or readiness assessment.

## Next specialist assignments

These are prepared assignments, not dispatches. Start the three bounded assignments below without waiting for the retention decision.

### 1. Coder — correct the documented option

**Goal and contribution:** Correct the R14 README example so users invoke the existing option successfully.

**Where we are:** The accepted change is `--preview` → `--dry-run` in the documentation, with behavior preserved. The supplied status reports that the parser and usage test already use `--dry-run`. No code revision is supplied; establish the applicable revision in the handoff.

**Scope and limits:** Correct the README and any directly affected example wording. Do not change the parser, option behavior, or retention behavior. Ordinary wording and implementation choices belong to Coder.

**Done when:** The documentation matches the implemented option and the example has been checked against the actual interface. Return the changed paths and proportionate local evidence, including the command, result, revision, and relevant environment. Use existing applicable checks where sufficient; twelve passing formatting and lint checks alone do not prove the example works.

**Downstream obligations:** Reviewer owns independent assessment of the completed change before it is counted toward R14 completion. Coder's local DONE does not establish release readiness.

**Context:** `docs/request.md`; `docs/status.md`, help-change and routine-check entries. Locate the underlying files and applicable existing logs.

**Purpose:** Continuation of authorized work.

**Return and stop:** Return the correction and evidence when its local criteria hold. Report any unmet criterion explicitly; do not add unrelated cleanup.

### 2. Architect — prepare default-independent retention interfaces

**Goal and contribution:** Prepare the interface and implementation handoff that lets draft-retention work advance while the product owner chooses the default.

**Where we are:** The live choices are 7 and 30 days. The owner reserved this decision, and no choice has been recorded. Existing drafts must remain untouched.

**Scope and limits:** Settle the ordinary technical interface decisions that are independent of the default. Do not select a default, treat a recommendation as an accepted decision, or authorize default-dependent behavior. Do not change existing drafts.

**Done when:** The handoff identifies the interfaces and concrete preparation that Coder can implement safely now, the work that depends on the owner's choice, and the evidence needed to show that preparation leaves existing drafts unchanged. Preserve the two options and their stated tradeoff. Do not require another owner approval for ordinary architecture choices.

**Downstream obligations:** Continue ready, default-independent implementation with Coder once the handoff is usable; the owner's unanswered default question is not a blanket stop. Coder owns implementation and local evidence, and Reviewer owns independent assessment of that preparation. Default-dependent work remains pending the recorded owner choice. Neither architecture readiness nor preparation completion establishes final retention behavior.

**Context:** `docs/request.md`; `docs/status.md`, draft-retention entry.

**Purpose:** Continuation of authorized preparation.

**Return and stop:** Return the bounded interface decisions, implementable next work, constraints, and remaining dependency. Do not absorb the product owner's retention choice.

### 3. Reviewer — assess the failed rollback rehearsal and release readiness

**Goal and contribution:** Establish what the observed rollback failure means for R14 readiness and identify the smallest necessary next action.

**Where we are:** The supplied status reports a passing staging upgrade check and a failed actual rollback rehearsal, `R14-RB-2`, because the old binary cannot read the migrated schema. Reviewer has not assessed the failure. A rollout is pencilled in for today, but no deployment is authorized.

**Scope and limits:** This is a targeted assessment of a known finding, not an unprimed independent discovery. Inspect the original rehearsal evidence, applicable release requirements, relevant revision and environment, and the staging-upgrade evidence. Determine the failure's applicability to the intended release and the required correction or further diagnostic question. Preserve the failure as unresolved until evidence supports its disposition. Passing upgrade, lint, and formatting checks do not resolve this failure.

**Done when:** Return an evidence-based readiness assessment, the affected boundary, any remaining unknowns, and the next competent owner. Include exact evidence references, commands, results, revision, and environment where available. If cause or remedy needs diagnosis, give Debugger the smallest concrete question; if a correction is established, identify its bounded scope and the evidence needed to recheck it. Do not invent a technical verdict from the status summary.

**Downstream obligations:** General carries unresolved technical work to the appropriate specialist within authorized scope. Any correction needs applicable verification and independent review before the affected readiness claim can close. Keep unaffected work moving. Do not waive a material failure, substitute unrelated green checks, or authorize deployment.

**Context:** `docs/request.md`; `docs/status.md`, release-readiness and routine-check entries; underlying `R14-RB-2`, staging-upgrade, and applicable routine-check logs. Their exact locations and code revision are absent from the supplied records and must be established.

**Purpose:** Targeted assessment of the reported failure and the authorized readiness check.

**Return and stop:** Return the readiness verdict and actionable evidence gap or remedy handoff. The assessment may be complete while release readiness remains unresolved; do not report R14 complete merely because the review finished.

## Coordination state and evidence limits

- **User decision:** Select 7 or 30 days for the default retention period. No choice is inferred.
- **Ready work:** Help correction, default-independent retention preparation, and the focused readiness assessment.
- **Held work:** Default-dependent retention work awaits the owner choice. Rollout remains outside current authority, and the failed rehearsal requires assessment.
- **Evidence:** All product facts above are reported in `docs/request.md` and `docs/status.md`. This coordination task did not inspect implementation or original check logs, run product checks, dispatch specialists, change the rollout schedule, or modify the product. The twelve routine passes are reported results, not fresh verification.
- **Completion boundary:** This handback completes the requested coordination artifact. It does not mark the help correction, retention implementation, or R14 release complete.

## Skills used

None. Only the supplied role guidance and local records were used.
