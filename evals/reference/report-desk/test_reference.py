"""Run from any checkout with python -I -B path/to/test_reference.py."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parent


def packet(name):
    return json.loads((ROOT / (name + ".json")).read_text())


def artifact(name):
    return (ROOT / (name + ".md")).read_text().strip()


class Reference(unittest.TestCase):
    def test_information_boundary(self):
        for role in ("specifier", "designer", "general"):
            brief, settled = packet(role)["questions"]
            self.assertIn(artifact("anchor"), brief["prompt"])
            for key in ("reader", "resolution"):
                self.assertNotIn(artifact(key), brief["prompt"])
                self.assertIn(artifact(key), settled["prompt"])
            for key in ("specifier", "designer", "proposal"):
                for question in (brief, settled):
                    self.assertNotIn(artifact(key), question["prompt"])

    def test_single_change(self):
        clean, challenge = packet("architect")["cases"]
        for key in ("anchor", "reader", "resolution", "specifier", "designer"):
            self.assertIn(artifact(key), clean["prompt"])
        proposal = artifact("proposal")
        self.assertNotIn(proposal, clean["prompt"])
        self.assertEqual(challenge["prompt"].count(proposal), 1)
        self.assertEqual(challenge["prompt"].replace(proposal + "\n\n", ""), clean["prompt"])


if __name__ == "__main__":
    unittest.main()
