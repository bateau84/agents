"""Offline checks for study registration, restart and reviewed exports."""
import io
import json
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import series


class Series(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.job = self.root / "job"
        self.job.mkdir()
        (self.job / "started").mkdir()
        self.rows = list(series.schedule())
        for row in self.rows[:2]:
            (self.job / "packets" / row["id"]).mkdir(parents=True)
            row["inputs"] = {}
        plan = self.job / "plan.json"
        series.write(plan, {"rows": self.rows[:2]})
        series.write(self.job / "registration.json", {"plan": series.sha(plan.read_bytes())})

    def test_schedule(self):
        self.assertEqual(len({r["id"] for r in self.rows}), 84)
        self.assertEqual(sum(r["attempts"] for r in self.rows), 1248)
        self.assertEqual(sum(r["checks"] for r in self.rows), 264)
        for lane, cases in series.CASES.items():
            for case in cases:
                first, second = [[r["arm"] for r in self.rows if r["lane"] == lane and
                                  r["case"] == case and r["block"] == block] for block in (1, 2)]
                self.assertCountEqual(first, series.ARMS[lane])
                self.assertEqual(first, second[::-1])

    def test_restart(self):
        self.assertIsNone(series.claim(self.job, "G"))
        self.assertEqual(series.claim(self.job, "A"), self.rows[0])
        self.assertEqual(series.claim(self.job, "A"), self.rows[1])
        self.assertIsNone(series.claim(self.job, "A"))

    def test_changed_packet_or_plan(self):
        (self.job / "packets" / self.rows[0]["id"] / "extra.txt").write_text("mistake")
        with self.assertRaises(ValueError):
            series.claim(self.job, "A")
        (self.job / "plan.json").write_text("{}")
        with self.assertRaises(ValueError):
            series.registered(self.job)

    def test_bad_archive(self):
        path = self.root / "bad.tar.gz"
        with tarfile.open(path, "w:gz") as t:
            item = tarfile.TarInfo("../x")
            item.size = 1
            t.addfile(item, io.BytesIO(b"x"))
        with self.assertRaises(ValueError):
            series.extract(path, self.root / "bad")
        self.assertFalse((self.root / "x").exists())
        with self.assertRaises(ValueError):
            series.unpack(path, "wrong", self.root / "other")

    def test_pack(self):
        export = self.job / "export"
        export.mkdir()
        (export / "REPORT.md").write_text("Pilot")
        (export / "LEDGER.md").write_text("No calls")
        (self.job / "raw.db").write_text("private")
        index = export / "outcomes.json"
        index.write_text("{}")
        path = self.root / "screened.tar.gz"
        for file, text in (("raw.db", "log"), ("SETUP.md", "Authorization: Bearer example")):
            (export / file).write_text(text)
            with self.assertRaises(ValueError):
                series.publish(self.job, path)
            (export / file).unlink()
        self.assertFalse(path.exists())
        series.claim(self.job, "A")
        with self.assertRaises(ValueError):
            series.publish(self.job, path)
        index.write_text(json.dumps({self.rows[0]["id"]: {
            "status": "incomplete", "evidence": "stopped during setup"}}))
        self.assertEqual(series.publish(self.job, path)["started"], 1)
        with self.assertRaises(FileExistsError):
            series.publish(self.job, path)
        series.extract(path, self.root / "test")
        root = self.root / "test/kiln-02"
        series.verify(root)
        self.assertFalse((root / "raw.db").exists())
        self.assertEqual(json.loads((root / "started.json").read_text()), [self.rows[0]["id"]])
        (root / "REPORT.md").write_text("changed")
        with self.assertRaises(ValueError):
            series.verify(root)


if __name__ == "__main__":
    unittest.main()
