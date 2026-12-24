import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check


class Reports(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "share").mkdir()
        self.report = self.root / "sample-report-abc"
        self.report.mkdir()
        for name in ("results.md", "provenance.json", "private.txt"):
            (self.report / name).write_text("fixture")
        self.rows = [dict(iteration=1, treatment=t, classification="fail", response="source")
                     for t in sorted(check.CELLS)]

    def collect(self):
        (self.report / "matrix-answers.json").write_text(json.dumps(self.rows))
        return check.collect("sample", self.root)

    @patch.object(check, "execute", return_value="passed")
    def test_grade_stays_separate(self, execute):
        self.assertTrue(self.collect())
        self.assertEqual(execute.call_count, 8)
        out = self.root / "share/sample"
        self.assertFalse((out / "private.txt").exists())
        self.assertIn("judge fail. Go check passed", (out / "observations.md").read_text())

    @patch.object(check, "execute", return_value="passed")
    def test_missing_grade(self, execute):
        self.rows[0]["classification"] = "non-evidence"
        self.assertFalse(self.collect())
        self.assertEqual(execute.call_count, 7)

    def test_duplicate(self):
        self.rows[0] = self.rows[1]
        with self.assertRaises(ValueError):
            self.collect()


if __name__ == "__main__":
    unittest.main()
