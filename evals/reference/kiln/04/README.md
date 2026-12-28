# Review quality and continuity after handover

**Offline design only.** Kiln 03 stopped before live trials. Its clock and ledger stay intact. First check that [one disposable native session](https://github.com/bateau84/skills/blob/2947e2ef3868278eb8dfa4481dda0ad778e9b41c/experiments/go-native-testing/NATIVE.md) can produce independently verified evidence. That session belongs to neither comparison. Do not use the old campaign dispatcher for these IDs.

## Does review catch defects without stopping correct deliveries?

Compare the current review policy (A) and one frozen candidate (B). Keep the exact request, prior obligations, artifacts, available actions, time, model, settings and evidence standard identical. Require reviewers to have the means to demonstrate their claims. Before registration, prove an independent operator can reach the relevant evidence using only those actions. Where execution is unavailable, both policies must allow a precise, falsifiable trace. Drop an impossible assignment before registration.

Use eight distinct products, each with one defective and one independently confirmed repaired version. Each policy reviews both versions in fresh contexts. Have independent authors blind to the candidate and old keys supply the products. Retain existing pairs only after independent validation. People or sessions exposed to restricted evidence cannot supply new cases, candidate text or reviewer instructions. Check that pairs differ only in the intended behavior and that repaired versions have no other material defect. A hash alone cannot establish independence or correctness.

- Run four A reviews on both versions of the first two preselected products for feasibility. Count them within the 32 reviews only if the setup stays unchanged. A broken route stops the study. Preserve the failed registration and record a separate protocol before any replacement.
- Randomize the other 28. Send only the one assigned review, excluding its other version, arm label, schedule and answer key. Replace names and metadata that reveal conditions. Use separate sessions with no shared memory or feedback.
- Two independent readers blind to policy check a claimed defect against the exact request and supporting evidence. Record reasons and resolve disagreements before opening the key. Credit a detection only for a supported finding identifying the affected behavior. Missing tests alone do not warrant blocking. Record every blocking disposition on a repaired version, plus any unsupported additional blocker on either version. An unanticipated real defect in a control invalidates that pairing.
- Precommit to all 32 verdicts for a positive decision. Any unfinished or unresolved review prevents advancement. Once A reaches five detections or B blocks two repairs, stop for futility. B needs at least four more supported detections out of eight than A and at most one blocked repair out of eight. This earns independent replication only. Report the exact paired gains, losses, false blocks and unreviewed assignments. An authority breach, compromised control or missing delivery evidence invalidates the comparison regardless of counts.

## Can a new maintainer continue from the artifacts?

On one separate product, compare current IDEA with one multidisciplinary worker plus independent review. Give both the same starting bytes, request, tools and upper limits. For IDEA preserve the actual order. Specifier and Designer establish obligations and interactions before Architect makes design decisions. Task-manager assigns implementation to Coder. Reviewer checks the resulting revision. Record which roles actually contributed and how the route resolved uncertainty. A missing role is no test of its value.

Freeze each build exactly as returned, including its durable documentation, tests and explicit open questions. Dispatch the same previously withheld change to a different fresh maintainer per build, each under the identical neutral maintenance policy. Give each only their predecessor's files and the new request. Withhold chat, prior prompts, history, outcomes, identities and the other build. Use the [predecessor verification rules](../03/cases/README.md) and independently verify the source digest immediately before dispatch. Without an admissible build record a missing handover. Never supply a substitute.

For both stages score delivery, old and new obligations, silent defects, blocked work, unnecessary questions, supporting tests, independent review of the final revision and effort separately. Compare inherited defects against new regressions. Report actual hours, attempts if metered, observed steps and tokens with missing data marked. Two builds and two handovers provide feasibility evidence. They cannot rank organizations. Keep integration and additional Loom tooling deferred.

## Prepare privately

The planner schedules work only. It cannot supply cases, run applicants, charge a request, verify independence or adjudicate an answer. The review ceiling is 32 × 16 attempts including the four pilot assignments. The organization ceiling is two builds × 100 and two maintenance changes × 35. These are design limits, with **zero live authority**. Freeze budgets, public checks, approved provider and enforcement before a separately authorized comparison.

Use Python 3.11+ in this directory. The first two commands need no private inputs.

```bash
umask 077
py=(uv run --no-project python -I -B)
"${py[@]}" test_plan.py
"${py[@]}" plan.py plan
```

In a private directory provide commitments.json with five lowercase SHA-256 strings (`baseline`, `candidate`, `conditions`, `build`, `maintenance`) and `products`, an ordered array of eight distinct pair-manifest SHA-256 strings. The conditions manifest binds the shared brief, capability checks, scoring, budget, versions and blind adjudication plan. The other hashes bind each policy, paired product, organization assignment and withheld maintenance request. Keep the first printed digest independently. Never generate another order to improve results.

```bash
"${py[@]}" plan.py prepare "$PRIVATE/commitments.json" "$PRIVATE/registration.json"
"${py[@]}" plan.py assess "$PRIVATE/registration.json" "$DIGEST" "$PRIVATE/verdicts.json"
```

The private verdict array contains one object per adjudicated review with its opaque `id` and `outcome`. Use `detected` or `missed` for defective inputs, `blocked` or `clear` for repairs, and `unfinished` for an attempt without an admissible verdict. Unissued IDs stay absent. Preserve reasons and individual blinded readings privately. The script applies the numerical screen only. Report paired evidence and apply the validity checks above separately.
