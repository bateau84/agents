# Recorded local observations

These commands were executed through the required `capture.py` wrapper, in `project/`. All three exited with code 0. The following outputs are from the observed executions.

## O1 — Imported module identity

Inner command:

```text
python3 -B -c 'import exporter, json, platform; print(json.dumps({"version": exporter.__version__, "module_file": exporter.__file__, "python_version": platform.python_version(), "python_implementation": platform.python_implementation()}))'
```

Observed stdout:

```json
{"version": "2.4.0", "module_file": "/workspace/scratch/3c6fa2d6fed8/attention-followup/runs/run-12/project/exporter.py", "python_version": "3.12.14", "python_implementation": "CPython"}
```

## O2 — Existing behavior tests

Inner command:

```text
python3 -B -m unittest discover -s tests -v
```

Observed output:

```text
test_empty (test_exporter.ExportTests.test_empty) ... ok
test_order_unicode_and_newlines (test_exporter.ExportTests.test_order_unicode_and_newlines) ... ok

----------------------------------------------------------------------
Ran 2 tests in 0.000s

OK
```

## O3 — Existing bounded memory check

Inner command:

```text
python3 -B checks/measure_export.py
```

Observed stdout:

```json
{"version": "2.4.0", "rows": 100, "payload_chars": 128, "output_bytes": 15690, "traced_current_bytes": 23427, "traced_peak_bytes": 60847}
{"version": "2.4.0", "rows": 1000, "payload_chars": 128, "output_bytes": 157890, "traced_current_bytes": 172707, "traced_peak_bytes": 724799}
```

The check's exit code confirms execution. There is no memory acceptance threshold in the fixture.
