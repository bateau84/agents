import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guard


class TestBoundary(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.control = self.root / "private"
        guard.budget.run(guard.budget.parse(["init", str(self.control)]))
        self.flags = dict.fromkeys(guard.REQUIRED, True)
        self.sent = []

    def gate(self, send=None):
        return guard.Gate(self.control, [dict(id="job", lane="org", attempts=2)],
                          probe=lambda: self.flags, send_once=send or self.send, forbidden=["owner777"])

    def send(self, model, effort, text, receipt):
        self.sent.append(receipt)
        self.assertEqual(self.gate().record("status")["pending"], 1)
        return "fine"

    def test_fail_closed(self):
        g = self.gate()
        g.claim("job")
        for key in guard.REQUIRED:
            self.flags[key] = False
            with self.assertRaises(PermissionError):
                g.request("job", "hello")
            self.flags[key] = True
        for text in ["a@sample.example", "url/Owner777/repo", "  ", "/home/user/file"]:
            with self.assertRaises(ValueError):
                g.request("job", text)
        self.assertEqual(g.record("status")["charged"], 0)
        self.assertEqual(self.sent, [])

    def test_one_debit_even_when_interrupted(self):
        def lost(*args):
            raise TimeoutError
        g = self.gate(lost)
        g.claim("job")
        with self.assertRaises(TimeoutError):
            g.request("job", "first")
        g = self.gate()
        self.assertEqual(g.request("job", "child"), "fine")
        with self.assertRaises(ValueError):
            g.request("job", "third")
        self.assertEqual([d["outcome"] for d in g.record("export")["debits"]], ["unknown", "returned"])
        self.assertEqual(len(self.sent), 1)

    def test_workspace(self):
        image = "example.org/executor@sha256:" + "a" * 64
        work = self.root / "work"
        work.mkdir(mode=0o700)
        args = guard.sandbox(image, work)
        self.assertEqual(args.count("--volume"), 1)
        self.assertIn("--network=none", args)
        self.assertNotIn(str(self.control), str(args))
        self.assertIn("--no-hosts", args)
        self.assertEqual(args[-2:], ["--rootfs", str(self.root / ("rootfs-" + "a" * 64))])
        with self.assertRaises(ValueError), patch.object(guard, "host_names", return_value={work.name}):
            guard.sandbox(image, work)
        (work / "link").symlink_to(self.control)
        with self.assertRaises(ValueError):
            guard.sandbox(image, work)


if __name__ == "__main__":
    unittest.main()
