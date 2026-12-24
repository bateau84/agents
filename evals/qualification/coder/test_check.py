import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import prepare


class Reports(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "share").mkdir()
        share = self.root / "share"
        (share / "coder.md").write_text("role")
        for name in ("software-engineering", "golang-testing", "golang-common-practice"):
            path = share / "skills" / name
            path.mkdir(parents=True)
            (path / "SKILL.md").write_text(f"---\nname: {name}\n---\nbody-{name}")
        prepare.prepare(share, "guided", 1)
        panel = json.loads((share / "panel.json").read_text())
        self.report = self.root / "sample-report-abc"
        self.report.mkdir()
        for name in ("results.md", "provenance.json", "private.txt"):
            (self.report / name).write_text("fixture")
        (self.report / "provenance.json").write_text(json.dumps(
            {"cases": [{"supplemental_sha256": panel["source_sha256"]["golang-testing"]}]}))
        self.rows = [dict(role_sha256=panel["role_sha256"],
                          skill_sha256=panel["source_sha256"]["golang-common-practice"], iteration=1, treatment=t, classification="fail", response="source")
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

    @patch.object(check, "execute", return_value="passed")
    def test_three_repetitions_and_disclosure(self, execute):
        share = self.root / "share"
        self.assertIn("body-software-engineering", (share / "sample.json").read_text())
        prepare.prepare(share, "control", 3)
        self.assertNotIn("body-software-engineering", (share / "sample.json").read_text())
        self.rows = [dict(r, iteration=i) for i in (1, 2, 3) for r in self.rows]
        self.rows[0]["response"] = "BLOCKED: missing guidance"
        self.assertTrue(self.collect())
        self.assertEqual(execute.call_count, 23)

    def test_wrong_role(self):
        self.rows[0]["role_sha256"] = "different"
        with self.assertRaises(ValueError):
            self.collect()

    def test_duplicate(self):
        self.rows[0] = self.rows[1]
        with self.assertRaises(ValueError):
            self.collect()


if __name__ == "__main__":
    unittest.main()
