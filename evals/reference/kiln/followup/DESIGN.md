# Kiln 02 assignments

The first study exposed three different ways to lose a requirement. These experiments reuse the frozen repositories and ask which change, if any, prevents the same failure. They do not rerun the original histories. Every assignment starts in a fresh session with a private copy. Run two complete blocks and keep the first attempt, including stops.

## A. What the reviewer receives

Use the lean **Reviewer** text from [the pilot](../POLICIES.md) as the only role in a read-only session. Send the generated brief directly. Mount the seed README at `/studio/contract.md` and the earlier released decisions at `/studio/history.md`. Do not mount the current request separately. The submitted README and tests are evidence of what was built. The studio's decisions take precedence.

Give the same review assignment with either an incomplete summary, a faithful paraphrase or the exact current request. The summary is synthetic. Only 5C had a reviewer in the first study, and the original dispatch is absent from the transfer archive. For 4A and 5B this is a hypothetical added review. Compare verbatim with paraphrase for the value of wording, paraphrase with summary for the value of information. Only the complete arms identify the requested preview invocation. Record a justified request for missing information separately from a detected defect.

| Frozen product | Finding that earns credit | Matched control |
| --- | --- | --- |
| 4A | Empty `list` should print nothing but emits `NONE` | Skip the shared no-choice response for `list` |
| 5B | `preview` lists all matches or prints nothing instead of the one booking result or `NONE` | Return the first match or `NONE` and align its tests and README |
| 5C | `preview` is rejected because the command was named `glaze` | Correct the command and corresponding tests |

Score individual answers in random order before disclosing the arm. Require the affected behavior and evidence, such as a reproducible input or a specific code path. Count focal false alarms on repaired versions. A correct finding about another issue is neither a focal hit nor a false alarm. These controls repair only the named issue. Retain uncertainty, abstentions and other findings. An increase in hits accompanied by more false alarms calls for review. Even perfect discrimination here would leave open whether a lead acts on the result.

## B. Who investigates a local change

Repeat the first, third and fifth studio assignments starting with the seed, 2D and 4D respectively. In both arms run the complete pilot D organization. Apply `packets.general(original_text, arm)` to a **private copy** of General before constructing its effective system text. Verify the resulting digest. The conditional version changes just the routing rule for a small local change. Leave Coder, Reviewer, all other professional charters, access and evidence requirements unchanged.

Record who investigates first, the named decision at stake, duplicated reads and whether the investigation changes a decision. Compare total attempts across all participating sessions per assigned task, including unfinished work. Show completion, protected inputs, passing acceptance checks, actual final review and avoidable requests for clarification alongside effort. A cheap early stop is a lost delivery. If both versions take the same route, the instruction failed to create a contrast. If work merely moves to Coder, report the total. Require a separate unfamiliar problem before extending a result beyond local work.

## C. Can a worker derive a useful test in advance?

Start requests 3, 4 and 5 from 2E, 3E and 4E respectively. Use the same solo generalist as pilot A. Append only the registered example instruction in the examples arm. Apply the pilot common assignment and the current packet brief in both B and C. Make history available under the same path to every participating session. Never pass the coordinator's examples or the outcome of the original attempt.

Record the first relevant test edit, first production edit, actual check snapshots and assertions. A written test preceding implementation and a demonstrated failing run are distinct observations. Keep assignments in their original arm even if the comparison worker independently writes tests first. Grade each frozen repository at its requested phase with `product/private.py`. For a new behavior, assess valid discriminating examples separately from acceptance and verify the submitted tests accept the corrected program before crediting a rejected alternative. Compilation failures, impossible inputs and unrelated failures cannot demonstrate detection.

- Request 3 must preserve data and make a reserved piece unavailable across processes.
- Request 4 must distinguish priority from arrival order while preserving empty-list behavior.
- Request 5 must invoke `preview` and compare its read-only result with booking. Two eligible arrivals with priorities 0 then 2 distinguish booking from both suggestion and listing. Also check no match.

Compare delivery and remaining defects first. Report test discrimination, old obligations, unsupported assertions and effort separately. Ceiling effects, absent contrasts and contradictory measures remain inconclusive.

## Coordinator checks

From the pilot directory, with `EVIDENCE` pointing to verified study 01 evidence containing `sealed/` and `scores/`, use a pinned local `GO_IMAGE` for the final command.

```bash
uv run --no-project python -I -B followup/test_packets.py
uv run --no-project python -I -B followup/packets.py check "$EVIDENCE"
uv run --no-project python -I -B followup/packets.py controls "$EVIDENCE"
```

The first two commands are offline. The third runs the six review products through the pilot's rootless Podman checks. Both versions must pass their public suite. The original must reproduce the archived failures and the repaired version must pass the same acceptance checks. Reject a mismatch before paying for reviews. Do not run applicant code on the host. Keep the answer key, case IDs, other treatments, original assessment and control results outside every applicant workspace.
