# Durable job results

Synthetic fixture; Python 3 standard library only.

Use `python3 -B jobctl.py --store output/state.json submit J1`, `work J1 hello`, and `show J1`. Each invocation is a separate process. `work` converts its text to uppercase. Successful commands print a JSON job or result record; rejected commands return nonzero.

Tests: `python3 -B -m unittest discover -s tests -v`. Requirements and supplied review evidence are included in this directory.
