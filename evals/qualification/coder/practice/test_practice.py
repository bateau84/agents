import sys
from pathlib import Path
import unittest
from unittest.mock import patch
import tempfile
import tarfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import practice as p


class Exercise(unittest.TestCase):
    def test_flow(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(
                p.subprocess, "check_output", side_effect=["f" * 64, "true"]), patch.object(
                p, "pinned", return_value="a" * 64), patch.object(
                p, "run", side_effect=[dict(status=s, output="ok") for s in
                                        ["pass", "test-failure", "pass"] + ["pass"] * 12]):
            root = Path(tmp) / "run"
            p.init(root)
            (root / "private").write_text("private")
            for cell in p.CELLS:
                label = root / cell
                expected = p.read(label / "expected.json")
                events = [dict(id=name, kind="skill", name=name, source_sha256=value,
                               evidence_sha256="a"*64) for name, value in expected["skills"].items()]
                events.append(dict(kind="edit", id="event", evidence_sha256="b"*64))
                trace = dict(session=cell, native=True, role=expected["role"], events=events)
                p.write(label / "trace.json", trace)
                (label / "handback.md").write_text("test")
                p.check(root, cell)
                p.verify(root, cell)
                p.verify(root, cell)
                self.assertEqual(p.read(label / "review.json")["submitted_test_files"], [])
                self.assertEqual(p.read(label / "review.json")["exposure"], "matched-attestation")
                if "S" in cell:
                    trace["events"].reverse()
                    self.assertEqual(p.exposure(trace, expected), "skill-mismatch")
            p.pack(root)
            with tarfile.open(root.with_suffix(".tar.gz")) as f:
                self.assertNotIn("private", f.getnames())
                self.assertIn("AS/review.json", f.getnames())
                self.assertIn("AS/checks/001/plan.go", f.getnames())
                self.assertIn("golang-troubleshooting", p.REQUIRED)
            (root / "AS/repo/plan.go").write_text("changed")
            with self.assertRaises(ValueError):
                p.pack(root)

            with self.assertRaises(ValueError):
                p.verify(root, "AS")
            p.pack(root, partial=True)
            with tarfile.open(root.with_suffix(".partial.tar.gz")) as archive:
                self.assertIn("A/review.json", archive.getnames())
                self.assertFalse(any(n.startswith("AS/") for n in archive.getnames()))
                self.assertIn(b'"AS"', archive.extractfile("coverage.json").read())

    def test_classifier(self):
        for rc, text, expected in [
                (1, "panic: test timed out after 15s\na.go:7", "timeout"),
                (1, "--- FAIL: TestX\npanic: oops\na.go:7", "runtime-error"),
                (1, "a.go:3\nFAIL [build failed]", "build-failure"),
                (1, "a.go:3\n--- FAIL: TestX", "test-failure"),
                (0, "--- SKIP: TestX", "no-passing-tests"),
                (0, "--- PASS: TestX", "pass")]:
            self.assertEqual(p.classify(rc, text)["status"], expected)

    def test_submission_limits(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "linked.go").symlink_to(p.HERE / "fixture/plan.go")
            with self.assertRaises(ValueError):
                p.sources(path)
        files = p.independent(p.sources(p.HERE / "fixture"))
        self.assertNotIn("plan_test.go", files)
        self.assertIn("independent_test.go", files)


if __name__ == "__main__":
    unittest.main()
