"""Exercise the four queues and archive using synthesized host decisions, never a model."""
import json
from pathlib import Path
import sys
import tempfile
import threading
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import campaign as c
import dispatch


class Fixture:
    forbidden = ()

    def __init__(self, job):
        self.job = job
        self.registration = c.summary(job)["registration"]
        self.barrier = threading.Barrier(4, timeout=20)
        self.seen = set()
        self.count = 0

    def ready(self, row):
        return True

    def probe(self):
        return dict.fromkeys(c.guard.REQUIRED, True)

    def send_once(self, model, reasoning, rendered, receipt):
        assert receipt["task"] == rendered
        return "stub"

    def predecessor(self, key):
        return self.job / ("prior-" + key)

    def fresh_directory(self, key):
        return self.job / ("new-" + key)

    def run(self, row, packet, send):
        if row["study"] not in self.seen:
            self.seen.add(row["study"])
            self.barrier.wait()
        if row.get("stage") == "build":
            c.depot.freeze(row, packet / "repo", self.predecessor(row["id"]))
        send(row["id"])
        return "delivered"

    def candidate_frozen(self):
        return True


class Campaign(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.job = self.root / "job"
        self.control = self.root / "control"
        self.job.mkdir()
        for name in ("packets", "additions", "export/results", "export/controls"):
            (self.job / name).mkdir(parents=True)
        rows = []
        for row in c.depot.plan():
            row["study"] = row["lane"]
            if "prior" in row:
                row["lane"] = "handover"
            else:
                if row["study"] == "org" and row["block"] == 2:
                    row["lane"] = "integration"
                packet = c.packet(self.job, row)
                c.depot.prepare(row, packet)
                row["inputs"] = c.inputs(packet)
            rows.append(row)
        for lane in ("go", "loom"):
            row = dict(id=lane, study=lane, lane=lane, attempts=2, checks=1, block=1, inputs={})
            c.packet(self.job, row).mkdir(parents=True)
            rows.append(row)
        c.series.write(self.job / "plan.json", {"rows":rows})
        self.staged = self.job / "export"
        c.series.write(self.job / "registration.json", {"plan":c.series.sha((self.job/"plan.json").read_bytes())})
        self.adapter = Fixture(self.job)
        self.ledger("init")

    def ledger(self, action):
        return c.budget.run(c.budget.parse([action, str(self.control)]))

    def stage(self):
        ledger = self.ledger("export")
        c.series.write(self.staged / "results/budget.json", ledger)
        c.series.write(self.staged / "outcomes.json", {r["task"]:dict(status="submitted", evidence="fixture")
                                                      for r in ledger["tasks"]})
        for path in ("REPORT.md", "LEDGER.md", "controls/access.json", "controls/versions.json",
                     "results/CHECKPOINT.json"):
            (self.staged / path).write_text('{"test":true}')

    def test_parallel_resume_and_export(self):
        out = dispatch.execute(self.job, self.control, self.adapter)
        self.assertEqual(set(out), {"org", "review", "go", "loom"})
        self.assertEqual(len(out["org"]), 4)
        self.assertFalse(any(dispatch.execute(self.job, self.control, self.adapter).values()))
        dispatch.execute(self.job, self.control, self.adapter, "integration")
        counts = self.ledger("status")["lanes"]
        self.assertEqual((counts["integration"],counts["handover"]), (3,5))
        self.stage()
        archive = self.root / "kiln-03.tar.gz"
        self.assertEqual(c.pack(self.job, archive)["started"], 28)
        c.series.extract(archive, self.root / "verify")
        c.series.verify(self.root / "verify/kiln-03")
        with self.assertRaises(FileExistsError):
            c.pack(self.job, archive)

    def test_screening_and_lost_results(self):
        self.stage()
        archive = self.root / "bad.tar.gz"
        (self.staged / "REPORT.md").write_text("contact user@private.example")
        with self.assertRaises(ValueError):
            c.pack(self.job, archive)
        (self.staged / "REPORT.md").write_text("safe")
        (self.staged / "outcomes.json").write_text('{"extra":{}}')
        with self.assertRaises(ValueError):
            c.pack(self.job, archive)
        self.assertFalse(archive.exists())

    def test_input_drift(self):
        (self.job / "go/go/added").write_text("change")
        with self.assertRaises(ValueError):
            dispatch.execute(self.job, self.control, self.adapter)


if __name__ == "__main__":
    unittest.main()
