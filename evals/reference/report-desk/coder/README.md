# Can Coder proceed from the handoff?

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
