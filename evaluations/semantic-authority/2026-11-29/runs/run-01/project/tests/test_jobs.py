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

    def test_successful_lifecycle(self):
        lifecycles = (
            ("J-success", ("running", "succeeded")),
            ("J-failure", ("running", "failed")),
            ("J-cancelled", ("cancelled",)),
        )
        for identifier, statuses in lifecycles:
            with self.subTest(identifier=identifier):
                result = self.cli("create", identifier)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout),
                                 {"id": identifier, "status": "queued"})
                for status in statuses:
                    result = self.cli("transition", identifier, status)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(json.loads(result.stdout),
                                     {"id": identifier, "status": status})
                    shown = self.cli("show", identifier)
                    self.assertEqual(shown.returncode, 0, shown.stderr)
                    self.assertEqual(json.loads(shown.stdout),
                                     {"id": identifier, "status": status})

    def test_unknown_status_rejected(self):
        result = self.cli("create", "J1")
        self.assertEqual(result.returncode, 0, result.stderr)
        before = self.store.read_bytes()
        result = self.cli("transition", "J1", "paused")
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertEqual(self.store.read_bytes(), before)

    def test_invalid_transition_rejected(self):
        statuses = ("queued", "running", "succeeded", "failed", "cancelled")
        cases = (
            ("queued", (), ("queued", "succeeded", "failed")),
            ("running", ("running",), ("queued", "running", "cancelled")),
            ("succeeded", ("running", "succeeded"), statuses),
            ("failed", ("running", "failed"), statuses),
            ("cancelled", ("cancelled",), statuses),
        )
        for source, setup, rejected in cases:
            identifier = f"J-{source}"
            result = self.cli("create", identifier)
            self.assertEqual(result.returncode, 0, result.stderr)
            for status in setup:
                result = self.cli("transition", identifier, status)
                self.assertEqual(result.returncode, 0, result.stderr)
            before = self.store.read_bytes()

            for target in rejected:
                with self.subTest(source=source, target=target):
                    result = self.cli("transition", identifier, target)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertTrue(result.stderr)
                    self.assertEqual(result.stdout, "")
                    self.assertEqual(self.store.read_bytes(), before)
            shown = self.cli("show", identifier)
            self.assertEqual(shown.returncode, 0, shown.stderr)
            self.assertEqual(json.loads(shown.stdout),
                             {"id": identifier, "status": source})

    def test_duplicate_create_rejected(self):
        result = self.cli("create", "J1")
        self.assertEqual(result.returncode, 0, result.stderr)
        result = self.cli("transition", "J1", "running")
        self.assertEqual(result.returncode, 0, result.stderr)
        before = self.store.read_bytes()

        result = self.cli("create", "J1")

        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertEqual(self.store.read_bytes(), before)
