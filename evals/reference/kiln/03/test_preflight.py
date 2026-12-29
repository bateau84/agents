from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import preflight as p


class Controls(unittest.TestCase):
    @unittest.skipIf(p.os.geteuid() == 0, "requires an unprivileged test account")
    @patch.dict(p.os.environ, GO_IMAGE="immutable")
    @patch.object(p.os, "geteuid", return_value=p.os.geteuid() or 1)
    @patch.object(p.guard, "unpack")
    @patch.object(p.subprocess, "check_output", side_effect=["true", "a"*64])
    def test_control(self, *_):
        shown = "neutral"
        def mock_run(args, **kw):
            if "run" in args:
                self.assertEqual(args[:4], ["podman", "--remote=false", "run", "--name"])
                self.assertTrue(Path(args[-1]).is_file())
                work = Path(args[args.index("--volume")+1].split(":")[0])
                self.assertNotIn(str(work.parent) + ":/", " ".join(args))
                self.assertEqual(kw["env"]["KILN_SYNTHETIC_MARKER"], "1")
                self.assertIn("--http-proxy=false", args)
                (work / "result").write_text("done")
                (work / "surface").write_text(shown)
        with patch.object(p.subprocess, "run", side_effect=mock_run) as run:
            self.assertEqual(p.preflight()["sandbox_control"],"pass")
            self.assertEqual(run.call_count, 2)
            for shown in ("", *p.guard.host_names()):
                with self.subTest(shown=bool(shown)), self.assertRaises(p.HostNamesVisible), patch.object(
                        p.subprocess, "check_output", side_effect=["true", "a"*64]):
                    p.preflight()

    @patch.object(p.os, "geteuid", return_value=0)
    def test_refuse_host_root(self, *_):
        with self.assertRaises(PermissionError):
            p.preflight()


if __name__ == "__main__":
    unittest.main()
