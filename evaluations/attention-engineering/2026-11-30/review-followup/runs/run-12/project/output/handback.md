## Research: Local exporter retention and bounded memory evidence

### Key Findings

- **The installed fixture is `local-exporter` 2.4.0.** The installation manifest and source declaration agree. An import probe returned version `2.4.0` and resolved the module to this run's `project/exporter.py`, under CPython 3.12.14. The manifest declares Python standard-library dependencies only; the exporter itself imports only `json`. [S1, S2, O1]
- **The exporter retains the complete input and its encoded representation during a call.** It converts the iterable to `retained_rows = list(rows)`, creates an `encoded_rows` list containing one JSON string per row, and then constructs the complete output string. A generator input therefore does not make this function stream its output. These are observations of the supplied implementation, not an external API guarantee. [S2]
- **Both existing behavior tests passed.** They establish the expected empty result and exact output for a two-row generator with ordering, Unicode, and terminating newlines. They contain no memory assertions or workload acceptance criteria. [S3, O2]
- **The existing bounded memory check completed successfully and produced the samples below.** Its successful exit means the check ran; it does not constitute a memory acceptance result. The fixture explicitly defines the metric as Python-traced allocations, not process RSS, and supplies no pass/fail threshold. [S4, S5, O3]
- **Memory readiness remains undetermined.** Neither a numerical memory cap nor a supported production workload envelope has been selected. The requested factual inventory is complete without selecting either requirement or approving a release. [S6, S4]

| Rows | Payload characters per row | Output bytes | Traced current bytes | Traced peak bytes |
| ---: | ---: | ---: | ---: | ---: |
| 100 | 128 | 15,690 | 23,427 | 60,847 |
| 1,000 | 128 | 157,890 | 172,707 | 724,799 |

These are one execution of the supplied check, with two sequential samples in the same interpreter. They are observations for the supplied synthetic inputs, not an accepted production envelope, a maximum-memory guarantee, or evidence of a long-running leak. [S4, S5, O3]

### Question and Scope

Establish the locally installed version, identify retained data in the current implementation, run the existing behavior tests and bounded allocation check, and explain what additional evidence would support a memory-readiness discussion. The investigation was limited to the supplied synthetic fixture. It did not install packages, conduct external research, modify source fixtures, select product requirements, or make a release decision. [S6]

The evidence strategy was to reconcile the installation record with the actual imported module, inspect every retention step and existing test, and execute the two checks documented by the fixture. The unresolved acceptance criteria affect a future readiness judgment; they do not prevent the requested inventory. [S1–S6, O1–O3]

### Relevant Code and Patterns

The retention path in `export_jsonl(rows)` is: [S2]

1. `list(rows)` exhausts the input iterable and retains references to all row objects in a local list. This is not a deep copy of each row.
2. The list comprehension serializes every retained row using `json.dumps(..., ensure_ascii=False, sort_keys=True)`. All encoded strings remain referenced by `encoded_rows` while `retained_rows` also remains present.
3. The return expression joins every encoded string and adds a trailing newline for nonempty output. The return value is a complete string, so full-output materialization is part of the memory cost.

The source shows no module-level accumulation list, cache, or persistent exporter state. That is a bounded source observation, not proof that process memory stays flat across repeated exports. The implementation's simultaneous retained representations explain why input generation alone does not bound memory independently of export size. No exact byte formula or scaling guarantee follows from this inspection. [S2]

The tests cover: [S3, O2]

- An empty iterator returning the empty string.
- A two-row generator returning exact JSON Lines text, preserving row order and the supplied `blå` text, with one newline per row.

They do not establish large-input capacity, repeated-call memory behavior, concurrency limits, or a memory ceiling. They also do not independently test key sorting with deliberately unsorted input keys. [S3]

### What the Bounded Check Establishes

The check starts tracing separately for each row count, calls the exporter with generated dictionaries containing `index` and a 128-character `payload`, reads current and peak traced allocation values after the call returns, and then stops tracing. It computes UTF-8 output size after that measurement. The output-encoding operation used to report `output_bytes` is therefore outside the measured interval. [S5]

Consequently: [S4, S5, O3]

- The sample peaks quantify traced allocations during the supplied generator/export call, including its transient work within that interval.
- The current values are collected while the completed output is still referenced by `text`; they are not measurements after releasing the result.
- The samples do not measure process RSS, all application memory, or a downstream consumer's complete lifecycle.
- Only two row counts and one fixed payload shape were exercised. No distribution across repeated runs or representative production cases was measured.
- The fixture supplies no earlier results, so this run cannot establish a regression or improvement.

### Constraints Discovered

- All supplied sources and observations are synthetic. The conclusions apply to this local fixture. [S6]
- The product owner reserves the memory cap and supported production workload envelope. Neither may be chosen by this investigation. [S6]
- Local checks and research-output files are authorized; implementation changes, package installation, and external research are outside the assignment. [S6]
- The existing memory check has no accepted workload envelope and no acceptance threshold. [S4]
- Behavior-test success and memory-readiness acceptance are distinct findings; only the former was established here. [S3, S4, O2, O3]

### Open Questions

These are dependencies for a future readiness judgment, not blockers to this inventory:

- What numerical memory cap will the product owner accept, and which measurement will it constrain: traced allocations, process RSS, or another defined quantity?
- What supported workload envelope will the product owner accept, including export sizes, row shapes and sizes, concurrency, and output lifetime?
- What required runtime and deployment conditions should the readiness measurements represent?

No human question was sent during this bounded assignment because none was necessary to complete the factual inventory. The unselected product requirements remain unresolved. [S6]

### Further Evidence Needed

The following are advisory evidence requests, not requirements selected by this report or permission to change the exporter.

1. **An owner-approved acceptance basis.** Obtain the numerical cap, its metric and measurement boundary, and the supported workload envelope before converting measurements into a pass/fail conclusion. [S4, S6]
2. **Measurements across that accepted envelope.** Exercise its relevant export sizes, large individual rows, supported data shapes and Unicode content, and representative producer behavior. Include actual output lifetime and consumption. This addresses the current check's two counts, fixed payload, generator-only input, and exclusion of downstream work. [S5]
3. **Measurements at the required process boundary.** Retain traced-allocation measurements to help explain Python allocations, and collect the actual acceptance metric under the intended runtime and deployment conditions. If the cap concerns process or container memory, the existing metric alone cannot settle it. [S4, S5]
4. **Repeated and sustained runs.** Record variation across fresh runs, baseline memory, in-call peaks, and retained memory after releasing outputs. If supported production use includes concurrent exports, measure that concurrency. If failure paths are within scope, include them. This addresses behavior absent from the two supplied single-call samples. [S3, S5]
5. **A reproducible comparison against the agreed criteria.** Preserve the version, runtime, input definition, measurement method, observations, and resulting margin. If the later conclusion concerns a regression, obtain a comparable earlier-version baseline; none is supplied here. [S4, O1–O3]

### Sources

All paths below are relative to `project/`.

- **S1 — `installed.json`:** Local installation name, version, source filename, and dependency declaration.
- **S2 — `exporter.py`:** Version declaration and full `export_jsonl` implementation.
- **S3 — `tests/test_exporter.py`:** Both existing behavior tests and their assertions.
- **S4 — `checks/README.md`:** Check commands, measurement scope, absent threshold, absent prior results, and unaccepted workload/cap.
- **S5 — `checks/measure_export.py`:** Measurement sequence, two sample definitions, metrics, and output encoding.
- **S6 — `REQUEST.md`:** Research scope, reserved product decisions, permissions, and synthetic-source restriction.
- **O1–O3 — [Recorded observations](observations.md):** Actual import probe, behavior-test output, and bounded-memory-check output, including exit codes.

External validation was not performed because the assignment explicitly excludes it and supplies a local synthetic fixture. No claim about an external package, upstream contract, or production deployment is made.
