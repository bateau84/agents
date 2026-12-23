"""Exercise the sharing boundary without provider or repository access."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from collect import collect


class CollectTest(unittest.TestCase):
    def fixture(self, name):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        report = root / (name + "-report-test")
        report.mkdir()
        (root / "share").mkdir()
        (report / "private.log").write_text("omit")
        return root, report

    def test_interview_includes_behavioral_failures(self):
        root, report = self.fixture("professional")
        records = [dict(treatment=t, question=q, classification="fail")
                   for t in "BAC" for q in ("one", "two")]
        (report / "answers.json").write_text(json.dumps(dict(interview=dict(records=records))))
        collect(root, "professional", 6)
        self.assertEqual([p.name for p in (root / "share/professional").iterdir()], ["answers.json"])

    def test_incomplete_matrix_retains_diagnostics(self):
        root, report = self.fixture("sample")
        rows = [dict(treatment=t, case="a", classification="pass") for t in ("B", "A", "S", "AS")]
        rows[-1]["classification"] = "non-evidence"
        (report / "matrix-answers.json").write_text(json.dumps(rows))
        (report / "diagnostics.json").write_text("[]")
        with self.assertRaises(ValueError):
            collect(root, "sample", 4)
        self.assertTrue((root / "share/sample/diagnostics.json").exists())

    def test_duplicate_does_not_complete_comparison(self):
        root, report = self.fixture("candidate")
        rows = [dict(treatment=t, case="a", classification="pass") for t in ("B", "A", "S", "S")]
        (report / "matrix-answers.json").write_text(json.dumps(rows))
        with self.assertRaises(ValueError):
            collect(root, "candidate", 4)


if __name__ == "__main__":
    unittest.main()
