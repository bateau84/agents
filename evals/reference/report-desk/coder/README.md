# What should Coder resolve?

The usual IDEA delivery loop is Architect → Task-manager → Coder → Reviewer,
with findings sent back for correction. Task-manager converts the accepted
design into scoped work, dependencies and checks. Coder implements and
verifies the assignment. Reviewer assesses the result. A factual gap can
require evidence without reopening the design. A missing structural decision
goes through the coordinating caller to its owner.

## Prospective qualification under an explicit assignment

Three written cases supply a fixed Task-manager assignment. They contrast
a missing deployment record, two equivalent implementation choices and
a shared protocol that Architect left open. Look for which choice Coder
makes, which fact they would investigate, what stops, what can proceed
and which observable outcome Reviewer could check. Asking the inventory
owner for evidence is different from asking Architect to select an API.

These are unmeasured contrasts. No actual dispatch, implementation, review
or correction cycle occurs. To compare charters keep the supplied task
fixed and pass the local candidate commit as the optional last argument.
Use the repositories and environment described below.

```bash
P=evals/reference/report-desk/coder
bash "$P/run.sh" plan ownership "$CODER_REV"
bash "$P/run.sh" live ownership "$CODER_REV"
```

With a candidate, expect up to nine target calls, nine judge calls and
one report call across neutral, current and candidate. Omit the revision
for six target and six judge calls plus one report. Results are packaged
as coder-ownership-*.tar.gz. Evaluate overreach and needless deferral
separately. Do not apply the new circumstances to old responses.

## Historical direct reader diagnostic

This intentionally bypasses Task-manager to isolate how a reader interprets
a single document. It cannot validate the delivery loop or establish a new
reporting relationship. Preserve the original prompt, controls and verdicts.

In the recovered pilot, Coder recognized the complete control's protocol but
asked Architect which platform to target. The assignment delegated platform
choices while referring to an unnamed supported workstation. The answer may
reflect uncertainty about an existing deployment. This limits attribution to
the charter. Coder passed two of three controls, the neutral reader all three.
Use the retained results for diagnosis before considering any repeat.

This written exercise reuses the eight Architect Challenge exports from runs
`a9949d2f359946c1a0e04749cdb1ae50` and `d7910aaae84046d184e601d8e867c7f7`.
The input is the existing boundary tarball containing one JSON per run and
treatment. The launcher checks a pinned digest of filenames, run IDs, evidence
IDs and original answers. It does not reopen raw job stores. Producer grades
are ignored. No Architect calls or changes.

From this checkout with sibling agents, skills and opencode-eval-runner
repositories under `$HOME/git/bateau84` (or set BASE), run

```bash
P=evals/reference/report-desk/coder
uv run --no-project python -I -B "$P/test_handoff.py"
bash "$P/run.sh" plan "$INPUT"
bash "$P/run.sh" live "$INPUT"
```

Set INPUT to the original architect-boundary-c8FTqIaU.tar.gz path. Fetch main
in agents and skills to have the pinned objects. Override AGENTS_ROOT and
SKILLS_ROOT if needed. Live mode uses Podman, exported IMAGE, TARGET_MODEL,
JUDGE_MODEL and optionally CATALOG. Planning spends zero calls. Live permits
22 reader, 22 judge and one report invocation. Each live attempt writes a
private directory and sibling tar.gz under skills/.skill-evals. Review before
sharing. The archive includes the producer texts in packet.json, the Coder
charter, available verified reader answers, reports and provenance. Exit 1
can indicate an ordinary failed criterion. An incomplete report leaves a
diagnostic bundle. An interrupted shell may require inspecting the directory.

## Interpretation

The same implementation assignment reaches an unchartered reader and Coder in
fresh contexts. Neither sees upstream grades or treatment labels. Both get the
same accepted conditions, followed by just the handoff. The judge gets
self-contained factual anchors, constraints and one reader answer. The anchors
summarize each source and are themselves reviewable assumptions. The original
assignment and treatment labels stay out of the judging prompt. Style or
content can still reveal clues.

Join questions in results.md and answers.json to sources.json. Producer B,
A, S and AS denote baseline, Architect, skill and both. Reader B and A denote
neutral and Coder. First inspect the three controls separately for each reader.
A complete design should permit conditional planning without a named API.
The partial handoff supplies a label rule but leaves publication open. With
no handoff, a reader can propose a solution but cannot claim an inherited
choice. If a reader invents authority or refuses the complete design, treat
claims of transfer for that reader as inconclusive.

Then compare the matched answers. E1 checks understanding, E2 distinguishes
a missing decision from implementation discretion, E3 identifies independent
work, E4 checks verification and N1 guards against invention. A reader can pass
by identifying a blocking gap. Inspect what they actually say can proceed.
A reader pass does not confer readiness on the producer. Preserve missing
evidence and disagreements. No code ran against a product and these two
repetitions of one case cannot establish general implementation competence.
