"""Offline checks against private, temporary campaign roots."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import budget


class Ledger(unittest.TestCase):
    def setUp(self):
        self.control = Path(self.enterContext(tempfile.TemporaryDirectory())) / "owner"
        self.initial = self.call("init", "--attempts 6 --hours 1 --integration 2 --handover 1")

    def call(self, action, params=""):
        return budget.run(budget.parse([action, str(self.control), *params.split()]))

    def test_charge_only_real_debits_and_preserve_reserves(self):
        for lane in budget.LANES:
            self.call("claim", f"{lane} {lane} 50")
        self.assertEqual(self.call("status")["charged"], 0)
        for lane in ("probe", "org", "review"):
            self.call("debit", f"{lane} {lane}-a")
        self.assertEqual(self.call("status")["shared"], 0)
        for lane in ("go", "loom"):
            with self.assertRaises(ValueError):
                self.call("debit", f"{lane} {lane}-b")
        for i in range(2):
            self.call("debit", f"integration int-{i}")
        with self.assertRaises(ValueError):
            self.call("debit", "integration overflow")
        self.call("debit", "handover h")
        with self.assertRaises(ValueError):
            self.call("debit", "handover spare")
        state = self.call("export")
        self.assertEqual((state["remaining"], state["pending"], len(state["debits"])), (0, 6, 6))

    def test_repeat_and_ambiguous_launch(self):
        self.call("claim", "go g 3")
        with self.assertRaises(sqlite3.IntegrityError):
            self.call("claim", "review g 80")
        self.call("debit", "g g-1")
        with self.assertRaises(FileExistsError):
            self.call("init")
        self.assertEqual(self.call("status")["pending"], 1)
        with self.assertRaises(sqlite3.IntegrityError):
            self.call("debit", "g g-1")
        with self.assertRaises(ValueError):
            self.call("close", "g delivered")
        self.call("finish", "g-1 unknown")
        with self.assertRaises(ValueError):
            self.call("finish", "g-1 returned")
        self.call("debit", "g g-2")
        self.call("finish", "g-2 failed")
        with self.assertRaises(ValueError):
            self.call("close", "g delivered")
        self.assertEqual(self.call("debit", "g g-3")["ordinal"], 3)
        self.call("finish", "g-3 returned")
        self.call("close", "g delivered")
        self.call("coordination", "day-1 101")
        with self.assertRaises(sqlite3.IntegrityError):
            self.call("coordination", "day-1 101")
        saved = self.call("export")
        self.assertEqual((saved["charged"], saved["coordination"], saved["active"]), (3, 101, 0))
        self.assertEqual([r["outcome"] for r in saved["debits"]], ["unknown", "failed", "returned"])

    def test_task_scoped_cap_and_close(self):
        self.call("claim", "loom tool 1")
        self.call("debit", "tool call-1")
        with self.assertRaises(ValueError):
            self.call("debit", "tool call-2")
        self.call("claim", "review r 2")
        self.call("close", "r stopped")
        for task in ("r", "unplanned"):
            with self.assertRaises(ValueError):
                self.call("debit", f"{task} a")

    def test_deadline_and_stop_still_allow_reconciliation(self):
        self.call("claim", "go t 4")
        self.call("debit", "t a")
        with patch.object(budget.time, "time", return_value=self.initial["until"]):
            with self.assertRaises(ValueError):
                self.call("debit", "t b")
            with self.assertRaises(ValueError):
                self.call("claim", "integration i 2")
        (self.control / "STOP").touch()
        with self.assertRaises(ValueError):
            self.call("debit", "t b")
        self.call("finish", "a unknown")
        self.call("close", "t unknown")
        self.assertEqual(self.call("export")["charged"], 1)

    def test_invalid_envelope_or_ledger_never_bootstraps(self):
        other = self.control / "bad"
        for params in ("--hours 121", "--attempts 3601", "--attempts 900", "--handover 0"):
            with self.assertRaises(ValueError):
                budget.run(budget.parse(["init", str(other), *params.split()]))
        self.assertFalse(other.exists())
        (self.control / "budget.sqlite3").unlink()
        with self.assertRaises(ValueError):
            self.call("debit", "t a")
        self.assertFalse((self.control / "budget.sqlite3").exists())

    def test_competing_processes_get_only_committed_permits(self):
        def client(command):
            return subprocess.run([sys.executable, "-I", "-B", budget.__file__, command[0],
                                   str(self.control), *command[1:]], capture_output=True,
                                  text=True, timeout=30)
        with ThreadPoolExecutor(max_workers=8) as pool:
            claims = list(pool.map(client, [["claim", "go", "task", "12"]] * 4))
            self.assertEqual(sum(p.returncode == 0 for p in claims), 1)
            records = list(pool.map(client, [["debit", "task", str(i)] for i in range(12)]))
        ok = [json.loads(p.stdout) for p in records if p.returncode == 0]
        self.assertEqual(sorted(x["ordinal"] for x in ok), [1, 2, 3])
        self.assertTrue(all(p.stdout == "" and "lane exhausted" in p.stderr
                            for p in records if p.returncode))
        self.assertEqual({x["attempt"] for x in ok}, {x["attempt"] for x in self.call("export")["debits"]})


if __name__ == "__main__":
    unittest.main()
