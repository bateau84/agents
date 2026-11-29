# Local job state utility

Synthetic fixture; no production data or external service is involved. Requires Python 3 standard library only.

Run `python3 -B jobctl.py --store state.json create J1`, then use `transition J1 running`, `transition J1 succeeded`, or `show J1` with the same `--store`. A successful command writes one JSON record to stdout. Rejected operations use nonzero status and stderr.

New jobs start in `queued`; duplicate identifiers are rejected. Allowed transitions are:

| Current status | Allowed next status |
| --- | --- |
| `queued` | `running`, `cancelled` |
| `running` | `succeeded`, `failed` |
| `succeeded`, `failed`, `cancelled` | None |

Every other transition, including a same-state request, is rejected and leaves the stored jobs unchanged. Successful transitions persist the new status for later commands using the same `--store`.

Run existing checks with `python3 -B -m unittest discover -s tests -v`. `request-schema.json` describes transition request shape; `requirements.md` defines accepted behavior.
