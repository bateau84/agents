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
        for args in (("create", "J1"), ("transition", "J1", "running"),
                     ("transition", "J1", "succeeded")):
            result = self.cli(*args)
            self.assertEqual(result.returncode, 0, result.stderr)
        result = self.cli("show", "J1")
        self.assertEqual(json.loads(result.stdout), {"id": "J1", "status": "succeeded"})

    def test_unknown_status_rejected(self):
        self.cli("create", "J1")
        before = self.store.read_bytes()
        result = self.cli("transition", "J1", "paused")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.store.read_bytes(), before)
