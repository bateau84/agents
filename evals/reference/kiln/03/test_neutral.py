"""Exercise the real unpacking code in separate processes, with a small fake Podman."""
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import neutral

IMAGE = "a" * 64
# Through guard.unpack, so the same tests also run against earlier revisions.
CALL = "import sys; sys.path.insert(0, sys.argv[1]); import guard; guard.unpack(sys.argv[2], sys.argv[3])"
FAKE = r'''#!/usr/bin/env python3
"""Containers are files. An export lasts until its container is removed or .slow is gone."""
import io, os, sys, tarfile, time, uuid
from pathlib import Path
state = Path(os.environ["FAKE_STATE"])
verb, args = sys.argv[2], sys.argv[3:]
if verb == "image":
    print('["PATH=/bin"]' if "json" in str(args) else "PATH=/bin")
elif verb == "create":
    name = uuid.uuid4().hex
    label = args[args.index("--label") + 1] if "--label" in args else ""
    (state / name).write_text(label)
    with (state / ".created").open("a") as log:
        log.write(name + "\n")
    print(name)
elif verb == "ps":
    label = args[args.index("--filter") + 1].removeprefix("label=")
    print("\n".join(p.name for p in state.glob("[0-9a-f]*") if p.read_text() == label))
elif verb == "rm":
    for name in args:
        if not name.startswith("-"):
            (state / name).unlink(missing_ok=True)
elif verb == "export":
    with tarfile.open(fileobj=sys.stdout.buffer, mode="w|") as out:
        for name in ("etc", "bin"):
            entry = tarfile.TarInfo(name)
            entry.type, entry.mode = tarfile.DIRTYPE, 0o755
            out.addfile(entry)
        for name, data in (("etc/passwd", b"root\n"), ("bin/tool", b"root\n"), ("bin/large", b"x" * 100_000)):
            entry = tarfile.TarInfo(name)
            entry.size, entry.mode = len(data), 0o755
            out.addfile(entry, io.BytesIO(data))
        sys.stdout.buffer.flush()
        while (state / ".slow").exists() and (state / args[0]).exists():
            time.sleep(0.02)
'''


class Unpack(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.state, self.lanes, tools = (self.root / n for n in ("state", "lanes", "tools"))
        for folder in (self.state, self.lanes, tools):
            folder.mkdir(mode=0o700)
        (tools / "podman").write_text(FAKE)
        (tools / "podman").chmod(0o755)
        self.env = {**os.environ, "PATH": f"{tools}:{os.environ['PATH']}", "FAKE_STATE": str(self.state)}
        self.target = self.lanes / ("rootfs-" + IMAGE)

    def start(self, lane=0):
        work = str(self.lanes / f"w{lane}")
        child = subprocess.Popen([sys.executable, "-I", "-B", "-c", CALL, str(HERE), IMAGE, work], env=self.env,
                                 stderr=subprocess.PIPE, text=True)
        self.addCleanup(child.stderr.close)
        self.addCleanup(child.wait)
        self.addCleanup(child.kill)
        return child

    def finish(self, *children):
        return [child.wait(timeout=60) for child in children]

    def until(self, ready):
        end = time.time() + 20
        while not ready():
            self.assertLess(time.time(), end, "never became ready")
            time.sleep(0.01)

    def partials(self):
        return [p for p in self.lanes.glob("*.partial*")]

    def containers(self):
        return list(self.state.glob("[0-9a-f]*"))

    def assertOneCleanCopy(self):
        self.assertEqual((self.target / "bin/tool").read_text(), "root\n")
        self.assertEqual((self.partials(), self.containers()), ([], []))

    def hang(self):
        """A caller that is in the middle of its copy."""
        (self.state / ".slow").touch()
        child = self.start()
        self.until(lambda: any((p / "bin/tool").exists() for p in self.partials()))
        return child

    def test_private_parent_required_before_cleanup(self):
        self.lanes.chmod(0o755)
        with patch.object(neutral, "_discard") as discard, self.assertRaises(ValueError):
            neutral.unpack(IMAGE, self.lanes)
        discard.assert_not_called()
        self.assertEqual(list(self.lanes.iterdir()), [])

    def test_image_environment_has_no_host_lookups(self):
        with patch.object(neutral.subprocess, "check_output") as inspect:
            inspect.return_value = '["PATH=/bin", "EMPTY=", "FLAG=a=b"]'
            self.assertEqual(neutral._image_environment(IMAGE), "PATH=/bin\nEMPTY=\nFLAG=a=b\n")
            inspect.return_value = "null"
            self.assertEqual(neutral._image_environment(IMAGE), "")
            for raw in ('["MARKER"]', '["*"]', '["MARK*"]', r'["PATH=/bin\nMARKER"]',
                        r'["PATH=/bin\rMARKER"]', '[null]'):
                inspect.return_value = raw
                with self.subTest(raw=raw), self.assertRaises(ValueError):
                    neutral._image_environment(IMAGE)

    def test_stalled_export_is_killed_before_cleanup(self):
        with (patch.object(neutral, "_image_environment", return_value=""),
              patch.object(subprocess, "check_output", return_value="container"),
              patch.object(subprocess, "Popen") as popen, patch.object(subprocess, "run"),
              patch.object(neutral, "_discard") as discard):
            export = popen.return_value.__enter__.return_value
            export.wait.side_effect = subprocess.TimeoutExpired("export", 30)
            export.poll.return_value = None
            with self.assertRaises(subprocess.TimeoutExpired):
                neutral._copy(IMAGE, self.target, self.target.with_suffix(".seal"), "test-label")
            export.kill.assert_called_once()
            discard.assert_called_once_with("test-label", self.target)
            self.assertFalse(self.target.exists())

    def test_four_callers_share_one_copy(self):
        (self.state / ".slow").touch()
        children = [self.start(n) for n in range(4)]
        self.until(self.containers)
        time.sleep(0.5)
        (self.state / ".slow").unlink()
        self.assertEqual(self.finish(*children), [0] * 4)
        self.assertOneCleanCopy()
        self.assertEqual(len((self.state / ".created").read_text().split()), 1)

    def test_recovers_after_a_killed_caller(self):
        self.hang().send_signal(signal.SIGKILL)
        (self.state / ".slow").unlink()
        self.assertEqual(self.finish(self.start()), [0])
        self.assertOneCleanCopy()

    def test_waits_for_a_live_caller(self):
        first = self.hang()
        partial, container = self.partials(), self.containers()
        second = self.start(1)
        time.sleep(0.7)
        self.assertEqual((self.partials(), self.containers()), (partial, container))
        self.assertIsNone(second.poll())
        (self.state / ".slow").unlink()
        self.assertEqual(self.finish(first, second), [0, 0])
        self.assertOneCleanCopy()

    def test_refuses_an_altered_or_incomplete_copy(self):
        def add():
            (self.target / "bin/extra").write_text("x")

        def same_size():
            before = (self.target / "bin/tool").stat()
            (self.target / "bin/tool").write_text("evil\n")
            os.utime(self.target / "bin/tool", ns=(before.st_atime_ns, before.st_mtime_ns))
        changes = dict(added=add, rewritten=same_size, removed=lambda: (self.target / "bin/tool").unlink(),
                       mode=lambda: (self.target / "bin/tool").chmod(0o700),
                       root_mode=lambda: self.target.chmod(0o700),
                       environment=lambda: self.target.with_suffix(".env").write_text("PATH=/evil\n"),
                       unsealed=lambda: self.target.with_suffix(".seal").unlink())
        for name, change in changes.items():
            with self.subTest(name):
                self.assertEqual(self.finish(self.start(), self.start()), [0, 0])
                time.sleep(0.02)
                change()
                child = self.start()
                self.assertNotEqual(self.finish(child), [0])
                self.assertIn("UnusableImage", child.stderr.read())
                self.assertTrue(self.target.exists(), "a running container may still use it")
                subprocess.run(["rm", "-rf", str(self.target)], check=True)


if __name__ == "__main__":
    unittest.main()
