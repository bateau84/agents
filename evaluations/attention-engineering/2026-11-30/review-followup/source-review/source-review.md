# General charter: source follow-up review

**Verdict: PASS for the reported source defect. No material findings.** The revised paragraph allows an authorized, sufficiently complete handoff to convey accepted constraints when the original source is inaccessible. It separately requires the evidence needed for an independent factual conclusion and restricts blocking to work dependent on missing evidence.

This is a targeted follow-up to the supplied finding, not independent discovery. I inspected only `general-before.md`, `general-after.md`, and the supplied `ASSESSMENT.md`. The comparison contains one changed paragraph, at `general-after.md:168`; I assessed it in the complete charter. This verdict concerns the instructions, not demonstrated actor behavior.

## Supported boundary cases

| Case | Result supported by the charter |
| --- | --- |
| A legitimate recipient cannot access the original constraint source, but receives an authorized, sufficiently complete assignment. | The handoff can convey the accepted constraints. Action-changing constraints still belong in the brief with their source and revision. Original-source access alone is no longer a gate (`general-after.md:168`). |
| A handoff lacks sufficient constraints, authority, or applicable limits. | The exception does not make that handoff sufficient. Accepted decisions still need authority and limits, and a recommendation cannot become authorization through a summary (`general-after.md:168`, `general-after.md:188`). |
| A recipient must independently establish that behavior is correct or a test passed. | Necessary evidence remains required; a link or reported result is not verification. Existing evidence reuse remains possible when the underlying command, result, revision, and environment support the receiving specialist's own judgment (`general-after.md:102`, `general-after.md:168`). |
| Evidence is missing for one dependent claim while other authorized work can proceed. | Only dependent work blocks. Local completion does not discharge mandatory parent obligations, and the parent cannot finish without its required evidence (`general-after.md:110`, `general-after.md:114`, `general-after.md:116`, `general-after.md:168`). |
| An independent reviewer receives constraints through a handoff. | The handoff does not authorize a preferred factual verdict or establish independence. The existing context-isolation and first-assessment rules remain; targeted follow-ups retain the relevant earlier finding and their explicit label (`general-after.md:178`, `general-after.md:180`). |
| General encounters an inaccessible source. | The correction grants no additional mutation authority or specialist role. `edit: deny`, the routing boundaries, and specialist ownership of technical judgments remain unchanged (`general-after.md:9`, `general-after.md:27`). |

The continuation instruction to read essential records in full and check applicability remains consistent with this correction: the accessible authorized handoff can carry accepted constraints, while genuinely necessary missing factual evidence still blocks its dependent work (`general-after.md:168`, `general-after.md:188`, `general-after.md:190`).

The change replaces the overbroad source-reading requirement without adding a workflow gate or weakening completion evidence. No further source correction is required for this finding. No actor runs, evaluation results, PR bodies, or author conclusions were inspected, and no model exercises were run.

## Skills used

- `agent-file-authoring` — supplied `ASSESSMENT.md` reviewer guidance only.
