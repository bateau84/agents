"""Synthetic packets. No study archive, applicant code or provider required."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("packets", Path(__file__).with_name("packets.py"))
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)


class Packets(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.seed = self.root / "product/seed"
        self.seed.mkdir(parents=True)
        (self.seed / "README.md").write_text("original contract")
        (self.seed / "main.go").write_text("prior source")

    def stage(self, case):
        cell = self.root / "sealed" / case
        obs = cell / "observations"
        obs.mkdir(parents=True)
        (obs / "brief.md").write_text("current request\n")
        (obs / "history.md").write_text("prior request")
        (obs / "handback.md").write_text("must stay private")
        hashes = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in self.seed.iterdir()}
        (obs / "start.json").write_text(json.dumps({"before": hashes}))
        repo = cell / "repo"
        repo.mkdir()
        (repo / "main.go").write_text("if chosen == -1 {")
        return repo

    def packet(self, lane, case, arm):
        dest = self.root / f"{lane}-{case}-{arm}"
        p.build(self.root, self.root, dest, lane, case, arm)
        return dest

    def test_review_information_and_controls(self):
        source = self.stage("4A") / "main.go"
        for arm in p.ARMS["A"]:
            original = self.packet("A", "4A", arm)
            control = self.packet("A", "4A-fixed", arm)
            self.assertEqual({f.name for f in original.iterdir()},
                             {"repo", "brief.md", "contract.md", "history.md"})
            self.assertEqual((original / "contract.md").read_text(), "original contract")
            self.assertEqual((original / "history.md").read_text(), "prior request")
            self.assertEqual((original / "repo/main.go").read_bytes(), source.read_bytes())
            self.assertIn('!= "list"', (control / "repo/main.go").read_text())
            brief = (original / "brief.md").read_text()
            self.assertEqual(brief, (control / "brief.md").read_text())
            self.assertEqual("current request" in brief, arm == "verbatim")
        self.assertEqual(source.read_text(), "if chosen == -1 {")

    def test_routing_changes_one_rule_only(self):
        self.stage("1D")
        original = "Introduction\n" + p.ROUTING + "\nConclusion"
        for arm in p.ARMS["B"]:
            packet = self.packet("B", "1D", arm)
            self.assertEqual((packet / "brief.md").read_text(), "current request\n")
            self.assertEqual((packet / "repo/main.go").read_text(), "prior source")
            updated = p.general(original, arm)
            self.assertEqual(updated == original, arm == "current")
            self.assertEqual(updated.replace(p.CONDITIONAL, p.ROUTING), original)
        with self.assertRaises(ValueError):
            p.general(original * 2, "conditional")

    def test_work_begins_from_prior_submission_and_rejects_drift(self):
        self.stage("3E")
        prior = self.root / "sealed/2E/repo"
        prior.mkdir(parents=True)
        for f in self.seed.iterdir():
            (prior / f.name).write_bytes(f.read_bytes())
        for arm in p.ARMS["C"]:
            packet = self.packet("C", "3E", arm)
            self.assertEqual((packet / "repo/main.go").read_text(), "prior source")
            self.assertEqual(p.EXAMPLES in (packet / "brief.md").read_text(), arm == "examples")
        (prior / "main.go").write_text("changed")
        with self.assertRaisesRegex(ValueError, "snapshot mismatch"):
            p.build(self.root, self.root, self.root / "other", "C", "3E", "ordinary")

    def test_rejects_reuse_and_invalid_pairings(self):
        self.stage("1D")
        self.packet("B", "1D", "current")
        for values in (("B", "1D", "current"), ("C", "1D", "examples"),
                       ("B", "1D", "ordinary"), ("B", "../1D", "current")):
            with self.assertRaises(ValueError):
                self.packet(*values)


if __name__ == "__main__":
    unittest.main()
