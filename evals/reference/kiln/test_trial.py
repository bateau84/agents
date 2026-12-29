"""Offline study lifecycle. No sessions, Go code or containers are run here."""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import tarfile
import tempfile
import unittest
from unittest.mock import patch


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


t = load(Path(__file__).with_name("trial.py"))
lab = load(t.LAB / "private.py")


def stub(action, *args, assessment=False):
    if action == "controls":
        return '{"status":"pass","positive":7,"negative":7}'
    if action == "brief":
        return lab.BRIEFS[args[0]]
    if action == "answer":
        return lab.ANSWER
    return {"status": "pass"}


class Study(unittest.TestCase):
    def setUp(self):
        self.job = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve() / "job"
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.enterContext(patch.dict(os.environ, GO_IMAGE="a" * 64))
        self.enterContext(patch.object(t, "lab", side_effect=stub))
        t.init(self.job, 23)
        (self.job / "SETUP.md").write_text("fixture")
        self.plan = t.verify(self.job)
        self.cell = t.pending(self.job, self.plan)

    def begin(self, cell):
        t.start(self.job, self.plan, cell)
        path = self.job / "intake" / cell
        (path / "handback.md").write_text("original")
        row = dict(t.ROW, delivery="submitted", evidence="test", trigger="none")
        (path / "record.json").write_text(json.dumps(row))
        if cell.startswith("2"):
            (path / "first.md").write_text("Which ordering?")
            t.resolve(self.job, cell)
        return path

    def test_schedule(self):
        order = self.plan["order"]
        self.assertEqual(len(set(order)), 35)
        for i in range(5):
            self.assertEqual(set(c[1] for c in order[i:25:5]), set(t.ARMS))

    def test_history_and_export(self):
        with self.assertRaises(ValueError):
            t.score(self.job, self.plan)
        for cell in self.plan["order"]:
            path = self.begin(cell)
            if cell.startswith("3"):
                self.assertIn(lab.ANSWER, (path / "history.md").read_text())
            if cell.startswith("1"):
                self.assertNotIn(lab.ANSWER, (path / "brief.md").read_text())
            t.freeze(self.job, self.plan, cell)
        t.verify(self.job)
        t.blind(self.job, self.plan)
        t.score(self.job, self.plan)
        self.assertEqual(len(list((self.job / "scores").iterdir())), 80)
        t.lab.reset_mock()
        t.score(self.job, self.plan)
        t.lab.assert_not_called()
        (self.job / "REPORT.md").write_text("provisional")
        (self.job / "raw" / "private.log").write_text("exclude")
        manifest = self.job / "REVIEW.sha256"
        manifest.write_text(t.index(self.job))
        (self.job / "REPORT.md").write_text("changed")
        with self.assertRaises(ValueError):
            t.pack(self.job)
        manifest.write_text(t.index(self.job))
        t.pack(self.job)
        with tarfile.open(self.job.with_suffix(".tar.gz")) as archive:
            self.assertFalse(any("private.log" in n for n in archive.getnames()))
            self.assertEqual(archive.extractfile(f"sealed/{self.cell}/observations/handback.md").read(), b"original")
            for row in archive.extractfile("SHA256SUMS").read().decode().splitlines():
                digest, name = row.split("  ", 1)
                self.assertEqual(hashlib.sha256(archive.extractfile(name).read()).hexdigest(), digest)

    def test_limits_and_tampering(self):
        self.begin(self.cell)
        for _ in range(4):
            t.check(self.job, self.cell)
        with self.assertRaises(ValueError):
            t.check(self.job, self.cell)
        t.freeze(self.job, self.plan, self.cell)
        (self.job / "sealed" / self.cell / "repo" / "main.go").write_text("changed")
        with self.assertRaises(ValueError):
            t.verify(self.job)

    def test_stray_files(self):
        path = self.begin(self.cell)
        (path / "raw.log").touch()
        with self.assertRaises(ValueError):
            t.freeze(self.job, self.plan, self.cell)
        (path / "raw.log").unlink()
        (self.job / "work" / self.cell[1] / ".opencode.md").touch()
        with self.assertRaises(ValueError):
            t.freeze(self.job, self.plan, self.cell)

    def test_ungraded_answer_and_explicit_unknowns(self):
        path = self.begin(self.cell)
        entry = t.read(path / "record.json")
        entry["delivery"] = "infrastructure"
        (path / "record.json").write_text(json.dumps(entry))
        t.freeze(self.job, self.plan, self.cell)
        self.assertIn("handback.md", t.index(self.job))
        t.summary(self.job, self.plan)
        self.assertIn("unknown", (self.job / "OBSERVATIONS.md").read_text())

    def test_go_event_stream(self):
        def events(code, *items):
            p = subprocess.CompletedProcess([], code, b"\n".join(json.dumps(d).encode() for d in items), b"")
            return lab.test_result(p)["status"]
        output = {"Action": "output", "Output": "--- PASS: TestMessage"}
        self.assertEqual(events(0, output), "no-passing-test")
        self.assertEqual(events(0, output, {"Test": "TestX", "Action": "pass"}), "pass")
        self.assertEqual(events(1, {"Test": "TestX", "Action": "fail"}), "failing-test")
        self.assertEqual(events(1, {"Action": "fail"}), "build-or-runtime-error")


if __name__ == "__main__":
    unittest.main()
