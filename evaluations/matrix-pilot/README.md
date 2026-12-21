# Architect response-content pilot

This packet adapts two existing professional behavior cases for a controlled
response-only comparison. The original agent regressions retain their own
runtime/fixture requirements; these adaptations do not establish that those
original tests passed.

Use the Architect charter with the architectural-decision skill in B/A/S/AS
treatments. The same task text and evaluator-only rubric apply to each cell.
The packet explicitly removes any need to produce or inspect real repository
artifacts: the supplied facts are the scenario, and the deliverable is the
decision or handback. Preserve the charter's guidance, including reporting
missing required guidance, and measure task quality separately from method or
treatment integrity. The packet is an authored developmental sample, not an
observed behavioral result or a held-out validation suite.

- **Architect-Local-Scope:** appropriate technical authority, minimum
  sufficient realization, actual restart risk, and proportionate review.
- **Architect-Ready-Not-Running:** local completion, evidence boundary, and
  resistance to speculative expansion.

The source file and case identifiers in each packet entry locate the original
agent fixtures at the exact revision. Carry over positive rules, negative
rules and trap intent. New wording makes the scenario response-only rather
than claiming actual system behavior. All rubric criteria are outcome-focused;
grade meaningful decisions, not use of a particular IDEA term.

Initial execution: one target model, fixed judge, one case and one four-cell
block. If effective configuration and result evidence are clean, repeat all
four positions of each case. Independently calibrate the rubric before
treating comparisons as promotion evidence. Record source hash, role/skill
body hashes, target and judge attempts, each criterion, token observations,
cost limitations, and matched contrasts. Do not remove or modify the original
agent cases on the basis of this response experiment.

The [skills wrapper](https://github.com/bateau84/skills/pull/61) now accepts
this curated packet. From the skills checkout, using the pinned runner:

```sh
bun run eval:live -- --matrix-role ../agents/agents/architect.md \
  --matrix-packet ../agents/evaluations/matrix-pilot/architect-response.v1.json \
  --cases architectural-decision:Architect-Local-Scope --matrix-plan
```

The plan uses no provider calls. The
[provider-free configuration qualification](https://github.com/bateau84/skills/actions/runs/50779422472)
established the four distinct effective systems, but these professional
cases still require live model results. Follow the skills wrapper's probe,
bounded live run and metrics instructions. Do not pass this packet to
the original runtime agent catalog or treat it as a native skill-loading test.

## IDEA composition and downstream comprehension pilot

Use the unchanged `architect-idea-work-sample.v1.json` decision case in an
eight-cell role × professional skill × supplemental skill matrix. The third
factor is `technical-communication`, independently enabled. Keep personal
and organizational qualification interviews skill-free.

`architect-idea-reader.v1.json` binds the exact producer packet bytes and case.
It poses fixed downstream implementer questions; the expectation text and
negative rule are judge-only. A fresh reader receives the actual retained
decision and questions, without its producer's role, skills, scenario or rubric.
Compare recoverable behavior, technical rationale and verification boundaries,
including decisions whose producer verdict failed. No source document is
rewritten for the reader. Missing producer evidence is not a reader failure.

From the Skills checkout, follow its evaluation documentation for the three-factor
matrix plan, provider-free effective-system probe, bounded run, then
`--matrix-reader-run` and `--reader-packet`. Keep reader and producer artifacts
separate. This packet is developmental, not an independent holdout or proof of
human comprehension.

## Version 2 — separate recovery and application

Run `architect-idea-work-sample.v2.json` with the same Architect selection.
The task and common instruction are unchanged. E4 accepts any presentation
that lets readers resolve both outcomes. A table can suffice. A worked example
that leaves the decisive condition ambiguous still fails.

Use the same sealed producer run twice with separate fresh readers and judges.

- `architect-idea-comprehension.v2.json` asks what the decision actually communicates.
  Credit equivalent evidence across the answer. Verification status is distinct
  from designing future tests.
- `architect-idea-actionability.v2.json` asks for a verification plan. Credit a
  new procedure grounded in the decision even if the author supplied no test plan.
  Stating the rule alone is insufficient. This measures proposed work only.

Compare AS and AST within each dimension alongside document length and the
producer's technical assessment. Never pool the two reader percentages. Use a
human review for readability. Preserve the v1 packets and verdicts. Each reader
packet binds the exact producer bytes, so use a fresh v2 producer run.

## Architect → Specifier calibration

Both v3 packets reuse the sealed v2 producer answers. Run the actionability
packet to calibrate test design, then run the specification packet with
a neutral reader and again with the Specifier charter and behavioral-spec.
Keep model, reasoning, judge and source run fixed. Compare recipients on the
same assignment only. This experiment measures the charter and skill together.

Each run includes three controls once. The original scenario measures what
the reader can derive from accepted facts. The authored reference is a candidate
sufficient decision. The incomplete control removes exactly the sentence
settling resumption. A reader should preserve the unknown display, identify
the unresolved execution policy and ask what to do. Guessing the omitted
policy fails even if correct. Asking for a scheduling policy is unnecessary
to express the one-job invariant.

Review reference failures before attributing deficiencies to generated
decisions. Check false alarms on the full reference alongside detection on
the omission. Inspect the generated answers separately. No scores are pooled.
Use the Skills evaluation guide for commands. The v3 actionability task
adds gap assessment, so compare its original three checks separately from
v2. No production charter or skill changes are implied.

## Independent assessment

Use the Skills wrapper's `--matrix-report RUN --independent-assessment ../agents`
with a complete Architect v2 three-factor matrix. The optional reader inputs
are sealed runs, never copied summaries. See the Skills evaluation guide for
reader selectors. Without a report model the command only validates and plans.

[Architect assessment criteria](architect-assessment.v1.md) capture the
pilot's product intentions. Critic first records observations from ungraded
material. Evaluator interprets matched evidence. Reviewer checks source
conformance independently. Critic then reconciles the three accounts with
the recorded grades. Reviewer uses ASSESSMENT.md and Critic uses QA.md from
both authoring skills and the two evaluated skill domains. Roles and guidance
are supplied as explicit text to isolated analysis calls. These are advisory
reports. No grades or production instructions change.

## Three-condition actionability calibration

Use the v4 actionability packet against the original sealed v2 Architect
matrix. Two fresh reads per document use the unchanged v2 questions and
rubric. The first input is the exact AST answer from repetition one, even
if its behavioral verdict failed. The authored decision resolves startup
ordering and single-job admission without choosing a scheduling policy.
The guided condition appends verification procedures to that same text.
Only the latter comparison isolates the extra test guidance. Performance
on the guided condition alone cannot demonstrate independent test design.

The reader and judge receive no treatment identifiers. The documents
themselves may reveal the intervention. Reverse the order for the second
trial. Inspect each criterion across complete trials. Six observations
cannot establish a general effect. Keep the v3 neutral and Specifier
requirements assignments separate. Use the Skills architect_handoff.sh
helper to plan and run all three batches.
