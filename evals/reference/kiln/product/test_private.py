"""Offline contract checks. Live controls still require rootless Podman."""
import importlib.util
import io
import json
from pathlib import Path, PurePosixPath
import tarfile
import unittest
from unittest.mock import patch
from subprocess import CompletedProcess

spec = importlib.util.spec_from_file_location("kiln", Path(__file__).with_name("private.py"))
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)


class TestCases(unittest.TestCase):
    def test_control_anchors(self):
        seen = []
        def grade(phase, files, image):
            seen.append(files["main.go"])
            if len(seen) == 1:
                return {"checks": [{"name": "list", "status": "fail", "step": 1, "reason": "exit-or-output"},
                                   {"name": "invalid", "status": "pass"}]}
            key = ["list", "suggest", "book", "suggest", "preview", "legacy", "manifest"][phase-1]
            return {"status": "pass" if len(seen) % 2 == 0 else "fail",
                    "checks": [{"name": key, "status": "fail"}]}
        with patch.object(lab, "grade", grade), patch.object(lab, "check_tests", return_value={"status": "pass"}):
            lab.controls("fixture")
        self.assertEqual(len(seen), 15)
        for i in range(1, 15, 2):
            self.assertNotEqual(seen[i], seen[i+1])

    def test_temp_root_is_created_outside_module_root(self):
        calls = []
        def fake(*args, data=None, **kw):
            calls.append((args, data))
            return b""
        with patch.object(lab, "require", fake), patch.object(lab.neutral, "unpack") as unpack, lab.sandbox(
                {"go.mod": b"module x\n"}, "a" * 64):
            pass
        run = calls[0][0]
        unpack.assert_called_once()
        self.assertIn("--no-hosts", run)
        self.assertEqual(run[-4], "--rootfs")
        module = next(a.split("=", 1)[1] for a in run if a.startswith("--workdir="))
        temp = next(a.split("=", 1)[1] for a in run if a.startswith("TMPDIR="))
        self.assertNotEqual(temp, module)
        with tarfile.open(fileobj=io.BytesIO(calls[1][1])) as archive:
            self.assertTrue(archive.getmember(str(PurePosixPath(temp).relative_to(module))).isdir())
            self.assertTrue(archive.getmember("go.mod").isfile())

    def test_scenarios(self):
        for phase in lab.BRIEFS:
            for key, queue, steps in lab.cases(phase):
                with self.subTest(phase=phase, key=key):
                    self.assertEqual(self.simulate(phase, key, queue, steps)["status"], "pass")
                    self.assertEqual(self.simulate(phase, key, queue, steps, lose=True)["status"], "fail")

    def simulate(self, phase, key, queue, steps, lose=False):
        data = json.loads(json.dumps(queue))
        def fake(*args, **kw):
            if "cat" in args:
                actual = data if isinstance(data, str) else json.dumps(data)
                return CompletedProcess(args, 0, b"" if lose else actual.encode())
            cmd, glaze = args[4:6]
            if key == "invalid":
                return CompletedProcess(args, 1, b"")
            eligible = [r for r in data if r["glaze"] == glaze and r["state"].strip() == "ready" and "firing" not in r]
            if cmd == "manifest":
                selected = [p["id"] for p in data if p.get("firing") == glaze]
            elif cmd == "list":
                selected = [p["id"] for p in eligible]
            elif not eligible:
                selected = ["NONE"]
            else:
                if cmd == "suggest" and phase >= 4:
                    eligible.sort(key=lambda r: -r["priority"])
                if cmd == "book":
                    eligible[0]["firing"] = args[6]
                selected = [eligible[0]["id"]]
            return CompletedProcess(args, 0, "".join(i + "\n" for i in selected).encode())
        with patch.object(lab, "pod", fake), patch.object(lab, "require", return_value=b""):
            return lab.scenario("container", key, queue, steps)


if __name__ == "__main__":
    unittest.main()
