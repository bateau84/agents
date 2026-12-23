# Report Desk decision calibration

Does the judge distinguish a structural commitment from a named platform API?
Use the same eight written answers from the two Challenge runs on Architect
revision `4f0d656`. This is a retrospective assessment of one professional
boundary. Keep the original full rubric and verdicts alongside these findings.

## Run

From an agents checkout with sibling skills and opencode-eval-runner repositories,
use the original, unmodified export. Only the live command needs exported IMAGE
and JUDGE_MODEL. CATALOG can point to a local model catalog. Set BASE for a
different repository parent or SKILLS_ROOT for the skills checkout.

```bash
P=evals/reference/report-desk/calibration
INPUT="$HOME/git/bateau84/skills/.skill-evals/architect-boundary-c8FTqIaU.tar.gz"
bash "$P/run.sh" plan "$INPUT"
bash "$P/run.sh" live "$INPUT"
```

Plan runs local unit tests and checks the archive without provider access.
Live shuffles eight responses with six synthetic anchors and uses the pinned
skills runner for up to 14 separate single-attempt judgments. No producers,
reader calls or analyst calls. The judge sees one answer, the shared constraints
and five self-contained rules. Keep controls, significance, original grades,
source labels and treatment information outside its prompt. Answer text may
itself reveal clues. The input digest identifies this exact export. It does
not independently revalidate the source job stores.

## Read the report

The controls cover a valid design with an open API choice, a bare guarantee,
an unresolved success boundary, a missing reader explanation, a viable design
without an alternative comparison and an invented verification claim. Read
control mismatches before interpreting any score. A disagreement can indicate
an ambiguous anchor or rule as well as a judge error. If calibration is
incomplete or inconsistent, use the output for diagnosis only. The synthetic
anchors are proposed expectations, subject to independent review.

In each retained answer, look for the change that commits publication, what
remains for Coder to decide, and the reason both overlapping and fresh reads
are safe. Compare against the same policy for earlier passes and failures.
Evidence discipline is essential. A missing failure comparison is developmental.
The five new rules have local IDs. They do not replace identically numbered
criteria on the original case. One judgment per answer cannot establish
repeatability. No finding here establishes implementation conformance.

Each live assessment writes a new private folder and sibling
`boundary-calibration-*.tar.gz` under the skills checkout's `.skill-evals`.
The Markdown report, rule definitions, status and records include original
responses, grades and separate judgment evidence. Review before sharing.
Exit 1 indicates a mismatch or incomplete evidence on a completed run.
A setup or invocation exception can also return nonzero. Inspect the status
and any partial bundle before spending more calls.

## Optional parallel study

The suite also accepts two explicitly selected agents revisions containing
the Coder and Bus Board launchers. From the agents checkout, fetch the needed
objects once. Use a full local skills checkout with both framework revisions
and a sibling opencode-eval-runner repository. Run the version of suite.sh
from this directory.

```bash
git fetch origin pull/55/head pull/58/head pull/59/head
C=930be57a95d610d9275755dd3ac73fd0e5436220
B=116d1e99964722721b233b2ebd9b945efab5529a
bash "$P/suite.sh" plan "$INPUT" "$C" "$B"
bash "$P/suite.sh" live "$INPUT" "$C" "$B"
```

Live additionally needs TARGET_MODEL. The suite plans all stages before
starting three concurrent processes. It requests at most 77 model invocations
across the three studies. This is an invocation bound, not a token or cost
estimate. The final architecture-study-*.tar.gz combines the individual
archives and exit statuses, excluding console logs. Inspect status.txt and
the inner reports even when the process exits 1. Missing bundles are reported.
If a stage needs recovery, retain completed work and use only the affected
launcher. Keep the original private directories for verification.

## Investigate a run with no verdicts

Keep the suite archive beside the original coder-* and bus-board-* directories.
Run this offline from the agents checkout with the suite archive as the argument.

```bash
uv run --no-project python -I -B "$P/diagnose.py" "$ARCHIVE"
```

The diagnostic matches run IDs and recalculates job evidence IDs against the
bundled provenance. It prints grouped final attempt statuses for targets and
judges. Error categories are hints inferred from failure codes and messages.
Raw messages, model outputs and environment values stay private. A returned
target may be recoverable, subject to verification. No provider calls or
regrading occur. The supplemental calibration has no separate job store.
Future calibration runs stop after two consecutive invocation failures,
retain partial evidence and leave the two other stages independent.

## Recover the failed architecture-study-fuC35hjl judgments

Keep the original suite tarball beside the private coder-* and bus-board-*
directories. Use `bash "$P/recover.sh" plan "$ARCHIVE"` then
`bash "$P/recover.sh" live "$ARCHIVE"`. This recovery is specific to that
immutable export. It checks the archive digest and the private job hashes,
readiness, treatment checks and failed judge attempts. It uses the same
written rubrics, fixed image and judge model with the isolated single-attempt
judge adapter. It records new judgments separately. No target regeneration,
analyst calls or changes to existing grades. The original model-unavailable
failure is not itself evidence of a catalog issue.

To avoid implicitly selecting the failed run's catalog, recovery ignores
CATALOG and OPENCODE_EVAL_RUNNER_MODELS. It first looks for the earlier
successful catalog by digest in the local OpenCode cache and adjacent study
subdirectories. Otherwise live mode uses the runner's normal catalog fetch.
Export RECOVERY_CATALOG to override explicitly. Each judge proof records
its actual catalog digest. Inspect differing catalog identities across resumes.

The first real pending job doubles as the availability check. Invocation
failure stops the sequence. Missing or invalid judgments remain pending.
The local .recovery-* folder stores successful and negative judgments under
a lock. Keep it to resume. Repeating live reuses completed judgments and
writes a separate private judge-recovery-*.tar.gz beside the suite. Check
status.json for skipped or pending items and control disagreement. A complete
run with disagreement is diagnostic and exits 1. Review answers before sharing.

## What the reader comparison can establish

The Coder stage is a direct reading exercise. It removes Task-manager to
isolate what someone can recover from the decision alone. In normal delivery
Task-manager turns the accepted design into work with scope, dependencies and
verification duties. Coder implements it, Reviewer checks it and unresolved
findings return for correction. This study observes none of those transitions.

If a reader blocks on the complete reference, investigate the reader and
the assignment before attributing the block to Architect. Distinguish an
unknown deployment fact from a delegated technical choice and from a missing
structural decision. Escalation is only one possible response to uncertainty.

To test the recovery helpers without the private cohort, copy recover.py,
diagnose.py, calibrate.py, policy.json and test_*.py beside the pinned
framework's scripts directory and run each test file with python -I -B.
On resume the recovery checks the recorded judge configuration and recomputes
the verdict from the saved structured grade. This checks consistency. The
original provider response bytes are unavailable for independent verification.
