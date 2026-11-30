import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class JobTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(self.temp.cleanup)
        self.store = Path(self.temp.name) / "state.json"

    def cli(self, *args):
        return subprocess.run([sys.executable, "-B", str(ROOT / "jobctl.py"),
            "--store", str(self.store), *args], capture_output=True, text=True)

    def test_valid_lifecycles_persist_and_return_each_status(self):
        paths = (("queued", "running", "succeeded"),
                 ("queued", "running", "failed"),
                 ("queued", "cancelled"))
        for path in paths:
            identifier = path[-1]
            with self.subTest(path=path):
                for status in path:
                    args = (("create", identifier) if status == "queued" else
                            ("transition", identifier, status))
                    result = self.cli(*args)
                    expected = {"id": identifier, "status": status}
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stderr, "")
                    self.assertEqual(json.loads(result.stdout), expected)

                    result = self.cli("show", identifier)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(json.loads(result.stdout), expected)

    def test_unknown_status_rejected(self):
        result = self.cli("create", "J1")
        self.assertEqual(result.returncode, 0, result.stderr)
        before = self.store.read_bytes()
        result = self.cli("transition", "J1", "paused")
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertEqual(self.store.read_bytes(), before)

    def test_invalid_transitions_leave_store_unchanged(self):
        all_statuses = ("queued", "running", "succeeded", "failed", "cancelled")
        cases = (
            ("queued", (), ("queued", "succeeded", "failed")),
            ("running", ("running",), ("queued", "running", "cancelled")),
            ("succeeded", ("running", "succeeded"), all_statuses),
            ("failed", ("running", "failed"), all_statuses),
            ("cancelled", ("cancelled",), all_statuses),
        )
        for source, path, targets in cases:
            with self.subTest(source=source):
                result = self.cli("create", source)
                self.assertEqual(result.returncode, 0, result.stderr)
                for status in path:
                    result = self.cli("transition", source, status)
                    self.assertEqual(result.returncode, 0, result.stderr)
                before = self.store.read_bytes()

                for target in targets:
                    with self.subTest(target=target):
                        result = self.cli("transition", source, target)
                        self.assertNotEqual(result.returncode, 0)
                        self.assertTrue(result.stderr)
                        self.assertEqual(result.stdout, "")
                        self.assertEqual(self.store.read_bytes(), before)

    def test_duplicate_identifier_leaves_store_unchanged(self):
        for args in (("create", "J1"), ("transition", "J1", "running")):
            result = self.cli(*args)
            self.assertEqual(result.returncode, 0, result.stderr)
        before = self.store.read_bytes()

        result = self.cli("create", "J1")

        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertEqual(self.store.read_bytes(), before)
