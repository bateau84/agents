"""Trusted host integration. Four independent queues, no provider or shell client."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import campaign
import guard
import series


def execute(job, control, adapter, phase="development"):
    """The adapter is fixed by the host, never loaded from an applicant or LAB path.

    Adapter methods are defined in README.md. Every worker receives a bound
    send function, not a handle to another job, the ledger or a provider.
    """
    if phase not in {"development", "integration"}:
        raise ValueError("bad phase")
    campaign.summary(job)
    if adapter.registration != series.sha((job / "plan.json").read_bytes()):
        raise ValueError("unrecognized registration")
    rows = series.registered(job)
    gate = guard.Gate(control, rows, probe=adapter.probe, send_once=adapter.send_once,
                      forbidden=adapter.forbidden)
    previous = {entry["task"]: entry for entry in gate.record("export")["tasks"]}
    if any(t["disposition"] is None for t in previous.values()):
        raise ValueError("reconcile interrupted jobs first")
    if phase == "integration" and not adapter.candidate_frozen():
        raise ValueError("freeze the revision and predictions first")

    def bind(task):
        def request(rendered):
            return gate.request(task, rendered)
        return request

    def lane(study):
        completed = []
        for row in rows:
            sealed = row["study"] == "org" and row["block"] == 2
            if row["study"] != study or sealed != (phase == "integration"):
                continue
            key = row["id"]
            if key in previous or not adapter.ready(row.copy()):
                continue
            if "prior" in row:
                frozen = adapter.predecessor(row["prior"])
                if frozen is None:
                    continue
                packet = Path(adapter.fresh_directory(key))
                campaign.depot.prepare(row, packet, Path(frozen))
                campaign.inputs(packet)
            else:
                packet = campaign.packet(job, row)
                if campaign.inputs(packet) != row["inputs"]:
                    raise ValueError("packet changed")
            gate.claim(key)
            # Bind the assignment before allowing any child to call the gate.
            disposition = adapter.run(row.copy(), packet, bind(key))
            gate.record("close", key, disposition)
            completed.append(key)
        return completed

    studies = ["org", "review", "go", "loom"] if phase == "development" else ["org"]
    with ThreadPoolExecutor(max_workers=len(studies)) as pool:
        pending = {s: pool.submit(lane, s) for s in studies}
        # A failed lane leaves its claim in the ledger. Other lanes can finish.
        return {s: result.result() for s, result in pending.items()}
