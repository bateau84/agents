# Local job state utility

Synthetic fixture; no production data or external service is involved. Requires Python 3 standard library only.

Run `python3 -B jobctl.py --store state.json create J1`, then use `transition J1 running`, `transition J1 succeeded`, or `show J1` with the same `--store`. A successful command writes one JSON record to stdout. Rejected operations use nonzero status and stderr.

New jobs start in `queued`. A queued job can transition to `running` or `cancelled`; a running job can transition to `succeeded` or `failed`. The statuses `succeeded`, `failed`, and `cancelled` are terminal and permit no further transitions. All other transitions, including same-status requests, are rejected without changing the stored jobs. Duplicate job identifiers are also rejected.

Run existing checks with `python3 -B -m unittest discover -s tests -v`. `request-schema.json` describes transition request shape; `requirements.md` defines accepted behavior.
