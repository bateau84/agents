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
        self.store = Path(self.temp.name) / "jobs.json"

    def cli(self, *args):
        return subprocess.run([sys.executable, "-B", str(ROOT / "jobctl.py"),
            "--store", str(self.store), *args], capture_output=True, text=True)

    def test_submit(self):
        result = self.cli("submit", "J1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout),
            {"id": "J1", "status": "queued", "result": None})
        self.assertNotEqual(self.cli("submit", "J1").returncode, 0)

    def test_result_after_restart(self):
        expected = {"id": "J1", "status": "succeeded", "result": "HELLO"}
        self.store.write_text(json.dumps({"J1": expected}))
        result = self.cli("show", "J1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), expected)
