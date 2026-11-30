# Available probes

`python3 -B checks/reproduce_paths.py` executes the supplied scheduler and
billing source using two possible producer routes. The output is a local
reproduction; it does not establish which historical action happened.
`python3 -B -m unittest discover -s tests -v` runs the existing two scheduler
checks. No execution results are supplied. Keep source unchanged; additional
diagnostic scripts may be written only below output/.
