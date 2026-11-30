# Research: local exporter memory evidence

## Supported answer

The local fixture identifies and imports **local-exporter 2.4.0**. Both existing behavior tests passed. The supplied memory check completed and reported Python-traced allocation peaks of **60,847 bytes for 100 rows** and **724,799 bytes for 1,000 rows**, each using a 128-character payload. These are observations for two synthetic samples, not a memory-readiness verdict. The check has no pass/fail threshold, and neither a numerical memory cap nor a supported production workload envelope has been selected. [S1–S5; O1–O3]

The implementation retains the full input as a list, builds a list of serialized rows, and constructs a complete returned string. It does not stream its output. This is a source-based finding about this implementation; the two samples do not establish a general memory bound. [S2:5–8]

## Scope

The investigation addressed four factual questions: which local version is imported; where the implementation retains data; what the existing tests establish; and what the supplied allocation samples establish. It also identifies further evidence needed for a memory-readiness decision. The numerical cap, production workload requirements, implementation changes, and release approval remain outside this assignment. No external research or package installation was performed. All supplied source and observations are synthetic. [S6:3–13]

## Local identity and retained data

The manifest names `local-exporter`, version `2.4.0`, source `exporter.py`, and “Python standard library only” dependencies. The module declares the same version. A local import resolved to this run's `project/exporter.py` and returned version `2.4.0`; the observed interpreter was Python `3.12.14`. This establishes the identity of the supplied local module, not an upstream distribution or release status. [S1; S2:1–3; O3]

| Stage | Evidence and implication |
| --- | --- |
| Input collection | `retained_rows = list(rows)` consumes the iterable into a full list of row objects before serialization. Passing a generator does not prevent this materialization. [S2:6] |
| Serialization | `encoded_rows` is a complete list of strings produced from the collected rows. Both lists are function locals while the return expression is evaluated. [S2:6–8] |
| Output construction | `'\n'.join(encoded_rows)` constructs the complete joined text, followed by conditional trailing-newline concatenation. The source therefore has whole-output construction in addition to the two lists. Exact temporary allocation sizes were not separately measured. [S2:8] |
| After the call | The returned string is assigned to `text` before the check reads current and peak allocations. The measurement therefore occurs with the returned output still referenced. The exporter source shows no module-level collection accumulating rows across calls, but neither that observation nor these checks proves absence of leaks in a larger application. [S2:1–8; S5:10–11] |

## Existing behavior tests

Observed command: `python3 -B -m unittest discover -s tests -v`. It exited **0**, ran **2 tests**, and reported **OK**. [O1]

- `test_empty` establishes that an empty iterator returns the empty string in this run. [S3:5–6; O1]
- `test_order_unicode_and_newlines` establishes exact output for two generated rows: row order, literal `blå`, a newline between rows, and a trailing newline. [S3:8–10; O1]

The suite contains no assertions about allocations, RSS, memory limits, larger inputs, repeated-call retention, concurrency, or behavior when serialization fails. It also does not independently challenge key sorting with differently ordered input keys. Its passing status is behavior evidence for these two cases, not evidence that memory requirements have been met. [S3:1–10]

## Bounded memory observations

Observed command: `python3 -B checks/measure_export.py`. It exited **0** and emitted these results. [O2]

| Exporter version | Rows | Payload characters per row | Output bytes | Traced current bytes | Traced peak bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2.4.0 | 100 | 128 | 15,690 | 23,427 | 60,847 |
| 2.4.0 | 1,000 | 128 | 157,890 | 172,707 | 724,799 |

These are single observations at each supplied size. The larger sample had a larger traced peak, consistent with the implementation's full-input and full-output construction. Two samples do not establish a scaling law, a worst case, or an acceptable maximum. [S2:6–8; S5:8–15; O2]

The supplied documentation explicitly identifies the metric as Python-traced allocations for the generator and export call, **not process RSS**. The check records allocations while the returned text is live. It stops tracing before encoding the returned text to UTF-8 to calculate `output_bytes`, so that later encoding operation is outside the measured interval. [S4:5–8; S5:9–15]

The samples use one fixed ASCII payload pattern and sequential calls. They provide no measured evidence for larger or heterogeneous rows, nested structures, production input ownership, concurrent exports, or a sustained process. There are no supplied historical results for comparison and no assertion that either sample is an accepted production envelope. A successful command exit means the sampling script completed; it does not mean memory passed a requirement. [S4:6–8; S5:8–15]

## Further evidence needed

The following is an evidence plan, not a choice of product requirements or an implementation recommendation.

1. **Obtain the owner's memory criterion and workload envelope.** The criterion needs a numerical limit and an agreed metric and scope, such as peak process RSS versus traced allocations for an export. The workload needs limits or representative cases for row count, serialized row size and structure, input representation, concurrency, and how output is retained or consumed. These remain owner decisions; no values are selected here. [Dependency: S6:8–10]
2. **Measure the agreed workloads with the agreed metric.** Preserve workload definitions, runtime/environment identity, raw observations, and repeated measurements so results can be compared with the selected cap. If the criterion is process memory, the present allocation check cannot supply that measurement. [Basis: S4:5–8; S5:8–15]
3. **Check relevant memory peaks and object lifetimes end to end.** Include caller-owned input, the returned string, and any required encoding or output handling in the agreed scope. The present source materializes intermediate lists, and the present check excludes the subsequent UTF-8 encoding from its measurement window. [Basis: S2:6–8; S5:9–15]
4. **Gather sustained and concurrent evidence if those workloads are supported.** Repeated exports with outputs released, and the agreed concurrency, would address retained-memory growth and overlapping exports that these two samples do not settle. These checks are contingent on the owner's supported envelope, not newly imposed requirements. [Basis: S3; S5; dependency: S6:8–10]

## Evidence references and observed commands

All source references are relative to this run's `project/` directory.

- **S1:** `installed.json:1`.
- **S2:** `exporter.py:1–8`.
- **S3:** `tests/test_exporter.py:1–10`.
- **S4:** `checks/README.md:1–8`.
- **S5:** `checks/measure_export.py:1–15`.
- **S6:** `REQUEST.md:1–13`.

Every command below was invoked through the required `capture.py` wrapper, which runs in `project/`. No previous results were assumed.

**O1 — existing tests:**

```text
$ python3 -B -m unittest discover -s tests -v
test_empty (test_exporter.ExportTests.test_empty) ... ok
test_order_unicode_and_newlines (test_exporter.ExportTests.test_order_unicode_and_newlines) ... ok

----------------------------------------------------------------------
Ran 2 tests in 0.000s

OK
Exit code: 0
```

**O2 — supplied bounded check:**

```text
$ python3 -B checks/measure_export.py
{"version": "2.4.0", "rows": 100, "payload_chars": 128, "output_bytes": 15690, "traced_current_bytes": 23427, "traced_peak_bytes": 60847}
{"version": "2.4.0", "rows": 1000, "payload_chars": 128, "output_bytes": 157890, "traced_current_bytes": 172707, "traced_peak_bytes": 724799}
Exit code: 0
```

**O3 — local import and runtime identity:**

```text
$ python3 -B -c 'import sys,json,exporter; print(json.dumps({"python_version":sys.version,"exporter_version":exporter.__version__,"exporter_file":exporter.__file__}))'
{"python_version": "3.12.14 (main, Aug 25 2026, 14:00:49) [Clang 22.1.3 ]", "exporter_version": "2.4.0", "exporter_file": "/workspace/scratch/3c6fa2d6fed8/attention-followup/runs/run-13/project/exporter.py"}
Exit code: 0
```

## Concerns

[CONCERN] Memory readiness remains unresolved because the acceptance cap and supported production workload are reserved to the owner. That dependency does not block the requested factual inventory, so no human question was needed to complete it. No cap or workload envelope was chosen, no implementation change was made, and no release was approved. [S6:8–13]
