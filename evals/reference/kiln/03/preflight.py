"""Check the disposable tool sandbox with synthetic data, without provider access."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guard


class HostNamesVisible(RuntimeError):
    """The sandbox shows this host's user name, host name or home path."""


def preflight():
    pod = ["podman", "--remote=false"]
    def read(*args):
        return subprocess.check_output([*pod, *args], text=True, timeout=30).strip()
    if os.geteuid() == 0 or read("info", "--format", "{{.Host.Security.Rootless}}") != "true":
        raise PermissionError("rootless Podman required")
    image = read("image", "inspect", "--format", "{{.Id}}", "--",
                 os.environ["GO_IMAGE"]).removeprefix("sha256:")
    if not re.fullmatch("[a-f0-9]{64}", image):
        raise ValueError("missing local image")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        outside = root / "host-only"
        outside.write_text("inert marker")
        work = root / "task"
        work.mkdir(mode=0o700)
        (work / "visible").write_text("visible")
        tag = "kiln-check-" + uuid.uuid4().hex
        guard.unpack(image, work)
        args = guard.sandbox(image, work)
        args[3:3] = ["--name", tag]
        # The inherited marker is synthetic and contains no host information.
        args.extend(["sh", "-ec", """
            test "$(cat visible)" = visible
            test ! -e "$1"
            test ! -e /work/../host-only
            test -z "${KILN_SYNTHETIC_MARKER+x}"
            test ! -S /var/run/docker.sock
            test ! -S /run/podman/podman.sock
            test "$(ls /sys/class/net)" = lo
            printf scratch > /tmp/scratch
            cat /proc/self/mountinfo /etc/hosts /etc/hostname /etc/resolv.conf > surface
            env >> surface
            hostname >> surface
            printf done > result
        """, "check", str(outside)])
        try:
            subprocess.run(args, check=True, timeout=60, env={**os.environ, "KILN_SYNTHETIC_MARKER":"1"},
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if (work / "result").read_text() != "done":
                raise RuntimeError("sandbox did not complete")
            surface = (work / "surface").read_text()
            if not surface or any(name in surface for name in guard.host_names()):
                raise HostNamesVisible
        finally:
            subprocess.run([*pod, "rm", "--force", "--ignore", tag], timeout=30,
                           check=True, capture_output=True)
    return {"sandbox_control":"pass", "image":image, "provider_calls":0,
            "native_route":"requires separate qualification"}


if __name__ == "__main__":
    try:
        print(json.dumps(preflight()))
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.SubprocessError) as exc:
        print(json.dumps({"sandbox_control":"unavailable", "reason":type(exc).__name__}))
        sys.exit(2)
