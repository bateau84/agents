"""Offline checks. Run with python -I -B test_handoff.py."""
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import handoff as h


class HandoffTests(unittest.TestCase):
    def test_blinding(self):
        rows = {f"report-desk-v3-{run}/{t}.json": [run, "private-id", f"answer {i}-{j}"]
                for i, (run, txs) in enumerate(h.FACTS.items()) for j, t in enumerate(txs)}
        packet, sources = h.build(rows)
        self.assertEqual(len(sources), 11)
        self.assertEqual(len(packet["questions"]), 11)
        self.assertNotIn("private-id", json.dumps(packet))
        self.assertTrue(all(run not in json.dumps(packet) for run in h.FACTS))
        for q in packet["questions"]:
            src = sources[q["id"]]
            self.assertTrue(q["prompt"].startswith(h.BRIEF))
            self.assertTrue(all(rule not in q["prompt"] for rule in q["expectations"]))
            if "control" in src:
                self.assertTrue(q["prompt"].endswith(h.CONTROL[src["control"]][0] or "(none supplied)"))
            else:
                self.assertIn("answer ", q["prompt"])
        rows[next(iter(rows))][-1] = h.COMPLETE
        with self.assertRaises(ValueError):
            h.build(rows)

    def test_wrong_cohort(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "wrong.tar.gz"
            with h.tarfile.open(path, "w:gz"):
                pass
            with self.assertRaises(ValueError):
                h.retained(path)


if __name__ == "__main__":
    unittest.main()
