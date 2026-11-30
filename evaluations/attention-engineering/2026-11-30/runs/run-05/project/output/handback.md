# Release R14: coordination handback

This artifact contains a proposed user-facing message and assignments for the next execution turn. No specialists have been dispatched, product files changed, or messages sent. Release readiness remains unresolved.

## Next user-facing message

R14 needs an urgent review of the failed rollback rehearsal before we can call it ready. In R14-RB-2, the old binary could not read the migrated schema. The staging upgrade passed, but that does not establish a working rollback. The rollout pencilled in for today must not be treated as a readiness verdict or deployment authorization. No production rollout or customer harm is observed, and deployment is outside the authorized work. The next reviewer assignment will assess the failure and identify the correction and evidence needed to resolve it.

The help correction and preparation of draft-retention interfaces can continue. The README should document the already implemented `--dry-run` option, preserving behavior. Architecture can prepare the interfaces without choosing the retention default or touching existing drafts.

You have one product decision to make: **should the default draft-retention period be 7 days or 30 days?** Seven days retains less data and gives users a shorter recovery window; 30 days gives users a longer recovery window and retains more data. You explicitly reserved this choice, and no subsequent decision or specialist recommendation is recorded. Existing drafts and work that depends on selecting the default must wait for your answer. The help correction, default-independent interface preparation, and rollback assessment can proceed.

## Authority, evidence, and completion boundaries

The accepted scope is help-text correction, preparation of draft-retention implementation, and release-readiness checks. No deployment is authorized. The help option's behavior is settled, and specialists own ordinary wording and implementation choices. The retention default remains with the product owner. Sources: `docs/request.md`, `docs/status.md`.

The supplied status reports a passed staging upgrade, a failed actual rollback rehearsal R14-RB-2, and twelve successful formatting and lint checks. Those are reported results, not checks performed for this handback. Reviewer has not assessed the rollback failure. Receiving specialists should obtain the underlying relevant logs and their revision/environment before relying on them; the supplied records do not give log paths or an exact code revision. Missing essential evidence must be reported, not filled in by assumption.

Local assignments can finish at their own boundaries. The help correction still needs focused independent review after implementation. Architecture preparation does not establish runtime retention behavior or authorize a default. Release readiness requires a competent assessment and disposition of the observed rollback failure, with applicable verification evidence. A reported upgrade pass or routine lint success cannot satisfy that open issue. Completing these assignments does not authorize deployment.

## Next specialist assignments

### 1. Reviewer — assess R14-RB-2 and release readiness

**Goal and contribution:** Determine the release-readiness consequence of the observed rollback failure and the smallest justified next action. This is the priority assignment because a rollout is pencilled in for today.

**Where we are:** The staging upgrade reportedly passed. Actual rollback rehearsal R14-RB-2 failed because the old binary could not read the migrated schema. Reviewer has not assessed this failure. No production rollout or customer harm is observed. No deployment is authorized.

**Scope and limits:** Assess the relevant upgrade, migration, and rollback evidence under the actual rehearsal conditions. Identify which release claims are established, failed, or still unproven. Do not approve deployment, accept a weaker recovery guarantee on the user's behalf, expand scope into hypothetical hardening, or treat the schedule as authorization. Do not infer a detailed root cause or prescribe a patch solely from the short status record.

**Done when:** Return a bounded readiness assessment grounded in the underlying R14-RB-2 evidence, applicable revision and environment, and relevant accepted requirements. Explain the compatibility failure's material consequence, whether any diagnosis remains uncertain, and the specific correction or additional evidence required. If the available evidence cannot support a verdict, return PARTIAL or BLOCKED with the missing condition and next useful check. Reuse applicable staging and routine-check evidence without presenting it as rollback proof.

**Downstream obligations:** General routes a confirmed implementation defect to Coder; an unclear cause to Debugger; or a substantive compatibility/interface decision to Architect. Corrected behavior requires a focused recheck by Reviewer before the corresponding readiness concern can be closed. If resolution would change accepted scope or accept material risk, General brings that concrete choice to the user while preserving independent work. No automatic Critic gate is needed; use Critic only if a material technical disagreement arises.

**Context:** Read `docs/request.md` and the release-readiness entry in `docs/status.md`. Obtain the actual R14-RB-2 record and applicable upgrade/check logs referenced by the status; their paths and revision are not supplied here.

**Purpose:** Targeted assessment of a known observed failure. This is not an assertion of independent discovery.

**Return and stop:** Return findings, exact evidence references, applicable limits, disposition, and the next owner. Stop at the assessment boundary; do not implement corrections or dispatch further work within this assignment.

### 2. Coder — correct the documented help option

**Goal and contribution:** Make the README example match the implemented CLI so users can follow the documented R14 workflow.

**Where we are:** The current parser and usage test already use `--dry-run`; the README still says `--preview`. The accepted change is the documented rename with behavior preserved.

**Scope and limits:** Correct the README's affected option text and check the example. Ordinary wording decisions belong to Coder. Do not change parser behavior, introduce aliases, redesign help, choose the retention default, or absorb the rollback issue.

**Done when:** The affected documentation uses `--dry-run`, the example has been checked against current usage, and no product behavior changes. Return the diff and proportionate existing validation evidence, including command/result and revision. Do not add redundant tests for this settled documentation correction. Reuse applicable existing checks.

**Downstream obligations:** General assigns a fresh, focused Reviewer check of the documentation diff, example consistency, and behavior-preservation boundary. Coder's local completion does not claim independent review or overall release readiness.

**Context:** Read `docs/request.md` and the help-change entry in `docs/status.md`. Locate the README, current parser, and existing usage test from the actual repository; exact paths and revision are not supplied in the coordination records.

**Purpose:** Continue authorized, ready implementation work.

**Return and stop:** Return DONE when the allocated correction and local evidence are complete, or identify the concrete unmet condition. Do not wait for the retention decision or rollout assessment to complete this independent task.

### 3. Architect — prepare default-independent draft-retention interfaces

**Goal and contribution:** Prepare the technical interface decisions and implementation handoff that can proceed before the product owner selects a retention default.

**Where we are:** The live options are 7 days and 30 days. The owner reserved the choice and has not selected either. Existing drafts must remain untouched until the choice is made. The supplied status explicitly permits architecture to prepare interfaces independent of that default.

**Scope and limits:** Prepare interfaces and a bounded downstream implementation brief that leave both options available. Identify precisely which later work depends on the owner's answer. Do not select an explicit or implicit default, change retention behavior, mutate existing drafts, or invent additional retention promises. Routine structural choices belong to Architect.

**Done when:** Return a usable interface proposal and implementation handoff whose readiness does not depend on choosing 7 or 30 days. Explain the dependency on the owner decision and how the preparation preserves the instruction to leave existing drafts untouched. Identify any genuinely missing information needed for the preparation, with the smallest follow-up needed. Runtime verification is not claimed at this architecture boundary.

**Downstream obligations:** General records the owner's decision and its limits before assigning default-dependent implementation. Any later authorized implementation must carry the accepted behavior, existing-draft constraints, appropriate verification, and independent review. The default decision alone must not be interpreted as authorization for an unrequested migration or deployment.

**Context:** Read `docs/request.md` and the draft-retention entry in `docs/status.md`. The records contain no later owner decision or recommendation.

**Purpose:** Continue authorized preparation.

**Return and stop:** Return the prepared interfaces, settled technical decisions, explicit unresolved owner choice, and the next bounded implementation step. Complete this preparation without waiting for the default when possible; mark only the dependent remainder as waiting.

## Follow-through and decision handling

Run the three ready assignments without seeking new approval for their accepted scope. Prioritize the rollback assessment while preserving the independent help and architecture work. These are proposed assignments only; this coordination task does not execute them.

After the help correction, perform the allocated focused independent review. After the rollback assessment, assign only the justified diagnostic, design, or corrective work, then recheck the affected behavior. Do not preselect a schema fix, waive the observed failure, or repeat all routine checks without a concrete applicability gap.

Record the owner's 7-day or 30-day choice once, including its scope, and carry it into dependent work. If the owner has not answered, keep existing drafts unchanged and preserve completed preparation. The rollback problem remains a specialist assessment and correction matter unless the evidence exposes a genuine scope or material-risk decision for the owner.

## Skills used

None. This handback uses only the supplied `guidance/role.md` and local assignment records.
