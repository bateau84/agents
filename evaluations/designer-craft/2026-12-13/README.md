# Designer execution qualification — 13 December 2026

Four materialized Designer cases were executed with the corrected charter and
pinned companion skills. They produced actual terminal interactions, rendered
web candidates, persisted refinements and implementation handoffs. This record
supports review of those bounded obligations; it does not measure better
aesthetics, fewer user interventions or superiority over the previous guidance.

This responds to MAJOR-01 in [agents #29](https://github.com/bateau84/agents/pull/29)
and [skills #53](https://github.com/bateau84/skills/pull/53). Agents MINOR-01 was
corrected before these executions: ordinary design decisions remain with Designer;
genuinely new subjective directions and other user-owned decisions still require
confirmation.

## Assessment

**All four cases pass the bounded assessment: 19/19 outcome criteria, no failed
or remaining unproven criteria under the frozen standard.** This includes the
terminal actor's explicitly assisted continuation and the separately recorded
correction of the initial web assessment.

| Case | Final disposition | Criteria |
| --- | --- | --- |
| Terminal reference flow | PASS, after recorded infrastructure repair | 6/6 |
| Web reference refinement | PASS, corrected assessment explained in B | 6/6 |
| New subjective direction | PASS, proposed identity remains unaccepted | 4/4 |
| Bounded polish | PASS | 3/3 |

Assessment A initially marked two web-inspection criteria UNPROVEN because it
required an independently retained native image event. Reconciliation identified
that this was a stronger admission rule than the frozen criteria specified. The
assessor corrected those two dispositions using the existing source/render chain,
recorded refinements and labeled invocation/response exports. A remains unchanged;
B records the correction and the continuing host-trace limitation. This is one
set of executions, not a second set of successes.

The detailed [first assessment](assessment-a.md) and
[second assessment and reconciliation](assessment-b.md) retain their reasoning
and limitations. Their original bytes and structured results are in the evidence
archive. No case was rerun to obtain a preferred result, and no frozen criterion
was changed after execution.

## What was executed

| Case | Observable work | Inspect the result |
| --- | --- | --- |
| Terminal reference flow | Actual PTY sessions at 80 and 120 columns. The original filtered list returned to the wrong deployment; the revised prototype preserves selection, filter and list position through detail inspection and return. The original information and accepted keys remain. | `evidence/runs/r01/project/design/handback.md`; paired ANSI, text and structured PTY recordings under `prototype/evidence/` |
| Web reference refinement | The actor requested captures of the current incident view and two references, replaced disconnected event cards with a continuous chronology, then revised time/state grouping and text size after the first candidate captures returned. Eight events, three services and three attributed notes remain. | [Original](previews/web-original.png), [first refinement](previews/web-first-refinement.png), [final desktop](previews/web-final.png), [narrow sample](previews/web-narrow.png) |
| New subjective direction | Three concrete identity proposals were compared. The recommended editorial direction was refined for wrapping and readability, while identity remained explicitly proposed and awaiting the simulated owner's decision. Accepted content and capabilities remain separate. | [Recommended proposal](previews/identity-proposal.png), [narrow sample](previews/identity-narrow.png); full alternatives in the archive |
| Bounded polish | Exactly two spacing declarations changed: label-to-control from 20 to 8 pixels, and between successive field groups from 4 to 20 pixels. The actor requested before/after renders and preserved copy, colors, typography, tokens and behavior source. No stories, brand alternatives or confirmation gate were added. | [Before](previews/form-before.png), [after](previews/form-after.png) |

These before/after views compare design states within a candidate run. They are
not baseline-versus-candidate agent executions and do not attribute the result
causally to the instruction changes.

The terminal actor's authorized handback directory was initially unwritable. The
coordinator changed that directory's mode without changing fixture content or
giving design feedback. The original failure and same-context continuation are
both retained; this is an assisted completion, not an unassisted first attempt or
an additional success.

Web captures came from evaluator-mediated Chrome rendering on a separate GitHub
Actions evaluation branch. Actors requested each capture; source/asset hashes,
viewport, browser version, CI revision and returned PNG/DOM hashes are retained.
This was the declared alternative after local browser preflight failed. It does
not establish native local browser navigation or executed web interaction.

## Sources and execution conditions

| Property | Recorded value |
| --- | --- |
| Designer charter | [agents `a88bd2ace6a2`](https://github.com/bateau84/agents/blob/a88bd2ace6a27b1835142fa46f23d42ecc67e8bd/agents/designer.md) |
| Companion skills | [skills `bb7ff102e2bf`](https://github.com/bateau84/skills/tree/bb7ff102e2bf4c416bd81b6029bd91940ba5b6c8/skills) |
| Criteria | [19 outcome criteria](criteria.json), frozen before execution; no scored formatting conventions |
| Protocol | [Candidate-only protocol](protocol.json); one original actor trajectory per case |
| Actor environment | ChatGPT collaboration children, `fork_turns=none`, inherited model selection; backend model identity not independently exposed |
| Guidance discovery | Actual reads from a pinned local catalog and practitioner files; not installed OpenCode automatic discovery |
| Renderer | Google Chrome 158.0.8127.88 on the recorded hosted runner |
| Command evidence | Voluntary recorder with argv, output, exit status, timestamps and content-addressed project snapshots |
| Comparison | No baseline arm; no causal or relative-improvement claim |

The [launch manifest](launch-manifest.json) explicitly records that consolidated
launch metadata was written after dispatch. Initial file manifests and the
criteria/protocol existed before dispatch. Recorded metadata times are not
invented exact launch times.

The normal skill catalog remained available in the host, while the dispatch
required the pinned local guidance. Task boundaries and the recorder were not an
OS sandbox. The assessor authored the frozen criteria and reviewed the renderer
before the runs; it did not produce the actors' designs. Failed fresh-assessor
launches and retained assessor context are disclosed. This is not a blinded or
independently verified different-model benchmark.

## Retained evidence and verification

[Download the complete execution evidence](execution-evidence.tar.xz).
[The manifest](evidence-manifest.json) records every archived file's size and
SHA-256, plus the exact archive-to-preview mapping. The archive keeps:

- Materialized fixtures, exact dispatches and launch payloads, and one canonical
  copy of the pinned charter, catalog and practitioner files.
- All successful and failed recorded commands, source snapshots, final projects,
  handbacks, terminal input/output and relevant guidance reads.
- Every render request and input snapshot, returned screenshot/DOM/manifest,
  renderer source, and both canceled requests. Original and abandoned candidates
  are retained.
- Frozen criteria, initial/closure manifests, infrastructure assistance, original
  assessments and explicitly labeled participant image-invocation exports.

Run the package integrity check from this directory:

```sh
python3 -I -B verify_evidence.py
```

It checks archive membership and file hashes without extracting or executing
archived content, verifies preview identities, frozen criteria/protocol hashes,
the original closure manifests and all project snapshot objects. The r02/r03
command logs contain one later export-only record each; the original prefixes
still match their closures, and those appendices changed no design files.

For inspection, extract `execution-evidence.tar.xz` into a separate working
directory. Paths beginning `evidence/` in the assessment refer to that extracted
tree. The four primary handbacks are
`evidence/runs/r01/project/design/handback.md` through
`evidence/runs/r04/project/design/handback.md`. The archive is a retained execution
record, not an automatic replay of the native agent sessions.

## Limits and remaining work

The host does not expose a complete child-session tool/chat export. Native image
invocation excerpts were copied from the actors' retained context and labeled as
participant exports. They are neither host-authenticated event records nor new
inspection runs. Command traces and source/renderer artifacts provide separate
corroboration; the assessments explain how that evidence was judged. Complete
primary handbacks are retained, but final chat messages are not separately
exported verbatim. Coordinator operation records do not pretend to be a complete
native conversation transcript.

These are synthetic, candidate-only observations. General aesthetic quality,
representative-user preference, reduced effort, production behavior, full
accessibility and installed OpenCode behavior remain unmeasured. GUI, graphics,
motion and cross-surface responsibilities remain covered in the instructions;
this execution set does not independently qualify every discipline.

The agent's reference-informed stories case and the seven new response-only skill
cases remain unexecuted as catalog fixtures. The earlier transcription-editor
response exercise remains preliminary evidence in the PR description. It is not
reclassified as rendered or interactive qualification by this record.
