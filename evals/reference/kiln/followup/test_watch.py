"""Use tiny local stand-ins. No OpenCode servers or provider requests."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import watch


class Watch(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.driver = self.root / "cycle"
        self.driver.write_text("#!/bin/sh\nprintf done > COMPLETE\n")
        self.driver.chmod(0o700)
        (self.root / "MISSION.md").write_text("test")
        watch.init(self.root, 1, 10)
        self.state = self.root / "watch"

    def test_finish_once(self):
        watch.supervise(self.root)
        watch.supervise(self.root)
        saved = json.loads((self.state / "status.json").read_text())
        self.assertEqual((saved["cycles"], saved["reason"]), (1, "COMPLETE"))
        with self.assertRaises(ValueError):
            watch.reserve(self.root, "x", 1)

    def test_restart_and_backoff(self):
        def tick(root, limits, seq, lease):
            if seq == 1:
                return 1
            (root / "CHECKPOINT.json").write_text('{"progress":true}')
            (root / "BLOCKED").touch()
            return 0
        with patch.object(watch, "launch", side_effect=tick), patch.object(watch.time, "time",
                side_effect=range(0, 600, 30)), patch.object(watch.time, "sleep"):
            watch.supervise(self.root)
        state = json.loads((self.state / "status.json").read_text())
        self.assertEqual((state["cycles"], state["reason"], state["stalls"]), (2, "BLOCKED", 0))

    def test_no_double_or_excess_charge(self):
        self.assertEqual(watch.reserve(self.root, "batch1", 7), 3)
        with self.assertRaises(ValueError):
            watch.reserve(self.root, "batch1", 3)
        with self.assertRaises(ValueError):
            watch.reserve(self.root, "batch2", 4)
        with self.assertRaises(FileExistsError):
            watch.init(self.root, 1, 3600)
        self.assertEqual(watch.reserve(self.root, "batch2", 3), 0)

    def test_stop_deadline_and_change(self):
        limits = json.loads((self.state / "limits.json").read_text())
        with patch.object(watch.time, "time", return_value=limits["until"]):
            self.assertEqual(watch.terminal(self.root, limits), "deadline")
        self.driver.write_text("#!/bin/sh\nfalse\n")
        watch.supervise(self.root)
        self.assertFalse((self.root / "COMPLETE").exists())
        (self.root / "STOP").touch()
        self.assertEqual(watch.terminal(self.root, limits), "STOP")

    def test_lock(self):
        with watch.lock(self.state, "controller.lock"):
            with self.assertRaises(BlockingIOError):
                watch.supervise(self.root)


if __name__ == "__main__":
    unittest.main()
