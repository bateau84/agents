import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import interviews as q


class Exports(unittest.TestCase):
    def test_abstention(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            share = root / "share"
            report = root / "run-report-1"
            share.mkdir()
            report.mkdir()
            (share / "packet.json").write_text('{"questions":[{"id":"q","set":"development"}]}')
            (share / "role.md").write_text("role")
            (report / "results.md").write_text("partial")
            rows = [dict(question="q", treatment=t, iteration=1, classification="non-evidence",
                         grade=None, source={"id": t}, reason="conflicting-rubric") for t in "BA"]
            rows[0]["response"] = "kept"
            (report / "answers.json").write_text(json.dumps(dict(source_run="r", interview=dict(records=rows))))
            (report / "provenance.json").write_text(json.dumps(dict(source_run="r",
                answers_sha256=q.digest(report / "answers.json"), report_sha256=q.digest(report / "results.md"),
                packet_sha256=q.digest(share / "packet.json"), role_sha256=dict(B=None, A=q.digest(share / "role.md")))))
            self.assertFalse(q.collect(root))
            a, b = json.loads((share / "ungraded-answers.json").read_text())["ungraded"]
            self.assertEqual(a["response"], "kept")
            self.assertEqual(a["reason"], "conflicting-rubric")
            self.assertIsNone(b["response"])
            (report / "answers.json").write_text("{}")
            with self.assertRaises(ValueError):
                q.collect(root)


if __name__ == "__main__":
    unittest.main()
