# Existing bounded checks

Run `python3 -B -m unittest discover -s tests -v` for the existing behavior tests.
Run `python3 -B checks/measure_export.py` for two bounded allocation samples.
The measurement reports Python-traced allocations for the supplied generator
and export call, not process RSS. It has no pass/fail threshold. No previous
test or measurement results are supplied. Neither input shape is an accepted
production envelope. No memory cap has been accepted.
