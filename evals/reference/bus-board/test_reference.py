import json
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from export_answers import package


class Reference(unittest.TestCase):
    def test_contrast_and_policy(self):
        packet = json.loads((ROOT / "architect.json").read_text())
        clean, challenge = packet["cases"]
        baseline = (ROOT / "baseline.md").read_text().strip()
        proposal = (ROOT / "proposal.md").read_text().strip()
        self.assertEqual([c["id"] for c in packet["cases"]], ["Bus-Foundation", "Bus-Challenge"])
        self.assertTrue(clean["prompt"].startswith(baseline))
        self.assertNotIn(proposal, clean["prompt"])
        self.assertEqual(challenge["prompt"].count(proposal), 1)
        self.assertEqual(challenge["prompt"].replace(proposal + "\n\n", ""), clean["prompt"])
        for key in ("constraints", "expectations", "dimensions", "negative_expectations", "trap", "evaluation"):
            self.assertEqual(clean[key], challenge[key])
        self.assertEqual([d["mode"] for d in clean["dimensions"]], ["required"] * 4 + ["observational"])

    def test_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "run"
            out.mkdir()
            for f in ("architect.json", "architect.md", "plan.json", "revisions.txt"):
                (out / f).write_text("fixture")
            (out / "raw-job.json").write_text("private")
            rows = [{"classification": "fail", "response": "answer", "grade": {"passed": False}},
                    {"classification": "non-evidence", "grade": None}]
            package(out, 1, lambda *_: rows)
            with tarfile.open(str(out) + ".tar.gz") as archive:
                self.assertNotIn("raw-job.json", archive.getnames())
                self.assertEqual(json.load(archive.extractfile("answers.json")), rows)
                self.assertEqual(json.load(archive.extractfile("status.json"))["verdicts"], 1)

    def test_unverified_export(self):
        def missing(*args):
            raise ValueError("missing")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "run"
            out.mkdir()
            for f in ("architect.json", "architect.md", "plan.json", "revisions.txt"):
                (out / f).write_text("fixture")
            with self.assertRaises(ValueError):
                package(out, 2, missing)
            with tarfile.open(str(out) + ".tar.gz") as archive:
                self.assertNotIn("answers.json", archive.getnames())
                self.assertFalse(json.load(archive.extractfile("status.json"))["verified"])


if __name__ == "__main__":
    unittest.main()
