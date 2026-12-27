from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import receipt as r


class Receipts(unittest.TestCase):
    def test_balanced_identical_inputs(self):
        rows = list(r.schedule())
        self.assertEqual(len({row["id"] for row in rows}), 48)
        for i in range(0, 48, 3):
            group = rows[i:i+3]
            self.assertEqual({row["arm"] for row in group}, set(r.ARMS))
            items = [r.fixture(row) for row in group]
            for files, brief, fact in items:
                self.assertEqual(files, items[0][0])
                self.assertEqual(brief, items[0][1])
                self.assertEqual(fact, items[0][2])
                state = group[0]["case"]
                self.assertIn("— " + ("unknown" if state in ("missing", "stale") else state) + ".", fact)

    def test_outside_scope_and_missing_evidence(self):
        prior = {"snapshot":"mine", "files":{"file": r.digest(b"before")}}
        for snapshot, baseline, current in [
            ("mine", {"snapshot": "mine", "files": {"file": "z" * 64}}, {"file": b"text"}),
            ("other", prior, {"file": b"after"}),
            ("mine", prior, {"foreign": b"secret"}),
            ("mine", {"snapshot":"mine", "files":{"foreign": "secret"}}, {"file": b"x"}),
        ]:
            msg = r.compare(snapshot, baseline, ["file"], current)
            self.assertIn("unknown", msg)
            self.assertNotIn("foreign", msg)
            self.assertNotIn("secret", msg)


if __name__ == "__main__":
    unittest.main()
