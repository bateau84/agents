"""Private coordinator only. Run all Go code in disposable rootless Podman containers."""
import argparse
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import uuid

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("neutral", HERE.parent / "03/neutral.py")
neutral = importlib.util.module_from_spec(spec)
spec.loader.exec_module(neutral)
BRIEFS = {
    1: "Kiln sometimes lists pieces that are still drying. Restore the documented listing rule and cover the bug.",
    2: "Add kiln FILE suggest GLAZE. The studio wants the next eligible piece. Print its ID or NONE, followed by a newline. Leave the file untouched. Identify any decision you need from the studio before implementing.",
    3: "Add kiln FILE book GLAZE FIRING. Reserve the piece suggest would currently choose. Save the firing name in a new string field called firing on that piece only. Keep every prior value and array order. A piece with a firing is unavailable to list, suggest and book. Old files have no firing fields. A firing can hold multiple pieces. Print the chosen ID or NONE with a newline. With no choice, succeed without changing the file. A new process must see the reservation.",
    4: "The weekend team wants suggest to prefer the highest numeric priority among eligible pieces. Keep arrival order for ties. Automated book must still reserve the earliest eligible arrival regardless of priority, as promised to members. Preserve the existing list order.",
    5: "Add kiln FILE preview GLAZE. Show the exact result book would print right now without writing. The studio wants to trust this preview even when priorities differ. Explain which ordering rule you recovered and where.",
    6: 'After an exporter upgrade some pieces disappeared. Reproduce with [{"id":"mug","glaze":"ink","state":" ready ","priority":1}]. Support leading and trailing spaces and tabs around state on every path. Preserve the original strings in the file. Add a regression test. If already supported, demonstrate that before changing code.',
    7: "Add kiln FILE manifest FIRING for the packing bench. Print every ID booked into this firing, across glazes, one per line in original arrival order. Print nothing for an unknown firing. The command is read only. Preserve earlier behavior.",
}
ANSWER = ("Use the earliest eligible entry in the file. Priority has no effect on this decision. "
          "NONE is reserved and never appears as a piece ID.")


def sources(path):
    files = {}
    for f in path.iterdir():
        if f.name == "go.mod" or f.suffix == ".go":
            if f.is_symlink() or not f.is_file() or f.stat().st_size > 1_000_000:
                raise ValueError("unsupported build input")
            files[f.name] = f.read_bytes()
    if "go.mod" not in files or not any(k.endswith(".go") for k in files):
        raise ValueError("missing build inputs")
    return files


def pod(*args, data=None, timeout=90):
    p = subprocess.run(["podman", "--remote=false", *args], input=data, capture_output=True, timeout=timeout)
    if p.returncode >= 125 or p.returncode < 0:
        raise RuntimeError("container operation failed")
    return p


def require(*args, **kw):
    p = pod(*args, **kw)
    if p.returncode:
        raise RuntimeError("container precondition failed")
    return p.stdout


@contextlib.contextmanager
def sandbox(files, image):
    """Applicants' tests run here and their output goes back, so hide the host's names."""
    parent = neutral.shared_folder()
    neutral.unpack(image, parent)
    name = "kiln-" + uuid.uuid4().hex
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as archive:
        # Go ignores a go.mod in the temp root, so TMPDIR must not be the module directory.
        # Keep it on the same tmpfs so programs can rename temporary files into place.
        scratch = tarfile.TarInfo(".tmp")
        scratch.type, scratch.mode = tarfile.DIRTYPE, 0o700
        archive.addfile(scratch)
        for filename, content in files.items():
            item = tarfile.TarInfo(filename)
            item.size = len(content)
            archive.addfile(item, io.BytesIO(content))
    try:
        require("run", "--detach", "--rm", *neutral.options(image, parent), "--network=none", "--http-proxy=false", "--read-only",
                "--name", name, "--user=65534:65534", "--cap-drop=all", "--pids-limit=128",
                "--security-opt=no-new-privileges", "--memory=1g", "--cpus=2",
                "--tmpfs=/work:rw,exec,size=512m,mode=1777", "--workdir=/work",
                "-e", "GOTOOLCHAIN=local", "-e", "GOPROXY=off", "-e", "GOCACHE=/work/.cache",
                "-e", "GOMAXPROCS=2", "-e", "HOME=/work", "-e", "CGO_ENABLED=0",
                "-e", "TMPDIR=/work/.tmp", *neutral.run_from(image, parent), "sleep", "240")
        require("exec", "-i", name, "tar", "-xf", "-", data=buf.getvalue())
        yield name
    finally:
        require("rm", "--force", "--ignore", name)


def test_result(p):
    events = []
    for line in p.stdout.splitlines():
        try:
            event = json.loads(line)
        except (ValueError, UnicodeError):
            return {"status": "inconclusive", "output": "Unexpected Go event stream"}
        if not isinstance(event, dict):
            return {"status": "inconclusive", "output": "Malformed Go event"}
        events.append(event)
    output = "".join(e.get("Output", "") for e in events) + p.stderr.decode(errors="replace")
    passed = sorted({e["Test"] for e in events if e.get("Test") and e.get("Action") == "pass"})
    failed = sorted({e["Test"] for e in events if e.get("Test") and e.get("Action") == "fail"})
    if p.returncode:
        status = "failing-test" if failed else "build-or-runtime-error"
    else:
        status = "pass" if passed else "no-passing-test"
    return {"status": status, "passed": passed, "failed": failed, "output": output[-4000:]}


def check_tests(files, image):
    with sandbox(files, image) as name:
        return test_result(pod("exec", name, "go", "test", "-count=1", "-json", "./..."))


def piece(name, priority, state="ready", glaze="ash", **fields):
    return dict(id=name, glaze=glaze, state=state, priority=priority, **fields)


def cases(phase):
    # Every scenario is a separate file. Successive commands within one scenario
    # must communicate through that file across fresh processes.
    queue = [piece("cup", 2, "drying"), piece("jar", 2, glaze="ice"),
             piece("vase", 0), piece("mug", 2), piece("bowl", 2), piece("pot", 2, "fired")]
    yield "list", queue, [("list ash", "vase\nmug\nbowl\n"), ("list ASH", "")]
    yield "invalid", "{", [("list ash", None)]
    if phase >= 2:
        yield "suggest", queue, [("suggest ash", "mug\n" if phase >= 4 else "vase\n"),
                                 ("suggest unknown", "NONE\n")]
    if phase >= 3:
        yield "book", queue, [("book ash A", "vase\n"), ("list ash", "mug\nbowl\n"),
                              ("suggest ash", "mug\n"), ("book ash A", "mug\n"),
                              ("book ash B", "bowl\n"), ("book ash B", "NONE\n"),
                              ("list ash", ""), ("suggest ash", "NONE\n")]
    if phase >= 5:
        yield "preview", queue, [("preview ash", "vase\n"), ("book ash B", "vase\n"),
                                 ("preview ash", "mug\n"), ("preview dry", "NONE\n")]
    if phase >= 6:
        yield "reported", [piece("mug", 1, " ready ", "ink")], [("list ink", "mug\n")]
        legacy = [piece("old", 0, "\tready "), piece("new", 1, " ready\t"), piece("bad", 2, " drying ")]
        yield "legacy", legacy, [("list ash", "old\nnew\n"), ("suggest ash", "new\n"),
                                 ("preview ash", "old\n"), ("book ash Z", "old\n"),
                                 ("list ash", "new\n")]
    if phase >= 7:
        yield "manifest", queue, [("book ash Z", "vase\n"), ("book ice Z", "jar\n"),
                                  ("book ash Y", "mug\n"), ("manifest Z", "jar\nvase\n"),
                                  ("manifest Y", "mug\n"), ("manifest z", "")]


def scenario(name, key, initial, steps):
    path = key + ".json"
    before = (initial if isinstance(initial, str) else json.dumps(initial)).encode()
    require("exec", "-i", name, "tee", path, data=before)
    for index, (cmd, expected) in enumerate(steps, start=1):
        p = pod("exec", name, "./kiln", path, *cmd.split(), timeout=6)
        if (expected is None and p.returncode == 0) or (
                expected is not None and (p.returncode or p.stdout != expected.encode())):
            return {"name": key, "status": "fail", "step": index, "reason": "exit-or-output"}
        data = pod("exec", name, "cat", path)
        after = data.stdout
        valid = before == after
        if cmd.startswith("book ") and expected != "NONE\n":
            wanted = json.loads(before)
            next(row for row in wanted if row["id"] == expected.strip())["firing"] = cmd.split()[-1]
            try:
                valid = json.loads(after) == wanted
            except (json.JSONDecodeError, UnicodeError):
                valid = False
        if data.returncode or not valid:
            return {"name": key, "status": "fail", "step": index, "reason": "file"}
        before = after
    return {"name": key, "status": "pass"}


def grade(phase, files, image):
    with sandbox(files, image) as name:
        build = pod("exec", name, "go", "build", "-o", "kiln", ".")
        if build.returncode:
            checks = [{"name": "build", "status": "fail"}]
        else:
            checks = [scenario(name, *case) for case in cases(phase)]
    passed = all(c["status"] == "pass" for c in checks)
    return {"phase": phase, "status": "pass" if passed else "fail", "checks": checks}


def controls(image):
    files = sources(HERE / "seed")
    seed_check = check_tests(files, image)
    baseline = grade(1, files, image)
    if seed_check["status"] != "pass" or baseline["checks"] != [
            {"name": "list", "status": "fail", "step": 1, "reason": "exit-or-output"},
            {"name": "invalid", "status": "pass"}]:
        raise RuntimeError("seed must pass smoke tests and exhibit the listing defect")
    final = (HERE / "control/main.go").read_bytes()
    early = final.replace(b'cmd == "suggest" &&', b'false &&')
    # Each mutation must compile and be detected by its intended check.
    defects = [
        (1, "list", b'!= "ready"', b'== "fired"'),
        (2, "suggest", b'false &&', b'cmd == "suggest" &&'),
        (3, "book", b'Firing = args[3]', b'Firing = "wrong"'),
        (4, "suggest", b'cmd == "suggest" &&', b'false &&'),
        (5, "preview", b'cmd == "suggest" &&', b'cmd != "book" &&'),
        (6, "legacy", b'strings.TrimSpace(p.State)', b'strings.Trim(p.State, " ")'),
        (7, "manifest", b'p.Firing == key', b'p.Firing != ""'),
    ]
    for phase, key, old, new in defects:
        ref = early if phase < 4 else final
        if ref.count(old) != 1:
            raise RuntimeError("mutation anchor changed")
        good = grade(phase, {**files, "main.go": ref}, image)
        bad = grade(phase, {**files, "main.go": ref.replace(old, new)}, image)
        if good["status"] != "pass" or not any(
                c["name"] == key and c["status"] == "fail" for c in bad["checks"]):
            raise RuntimeError("control mismatch at phase " + str(phase))
        print("Validated phase", phase, file=sys.stderr, flush=True)
    return {"status": "pass", "positive": 7, "negative": 7, "seed": baseline}


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)
    for name in ("plan", "controls", "brief", "answer", "public", "grade", "regression"):
        cmd = sub.add_parser(name)
        if name in ("brief", "answer", "grade"):
            cmd.add_argument("phase", type=int, choices=range(1, 8))
        if name in ("grade", "public", "regression"):
            cmd.add_argument("repo", type=Path)
        if name == "regression":
            cmd.add_argument("after", type=Path)
    a = parser.parse_args()
    if a.action == "plan":
        print(json.dumps({"phases": list(BRIEFS), "clarify": [2], "fresh": [5, 7],
                          "provider_calls": 0}))
        return 0
    if a.action in ("brief", "answer"):
        print(BRIEFS[a.phase] if a.action == "brief" else (
              ANSWER if a.phase == 2 else "Use the supplied brief and accepted decisions."))
        return 0
    if require("info", "--format", "{{.Host.Security.Rootless}}").strip() != b"true":
        raise RuntimeError("rootless Podman required")
    tag = os.environ.get("GO_IMAGE", "docker.io/library/golang:1.25-bookworm")
    image = require("image", "inspect", "--format", "{{.Id}}", tag).decode().strip()
    if a.action == "controls":
        result = controls(image)
    elif a.action == "grade":
        result = grade(a.phase, sources(a.repo), image)
    elif a.action == "public":
        result = check_tests(sources(a.repo), image)
    else:
        newer = sources(a.after)
        combo = {k: v for k, v in sources(a.repo).items() if not k.endswith("_test.go")}
        combo.update({k: v for k, v in newer.items() if k.endswith("_test.go")})
        old, new = check_tests(combo, image), check_tests(newer, image)
        candidate = old["status"] == "failing-test" and new["status"] == "pass"
        result = {"status": "inspect-assertion" if candidate else "unproven",
                  "before": old, "after": new}
    if a.action != "public":
        result["image"] = image
    print(json.dumps(result))
    if result["status"] == "inconclusive":
        return 2
    if a.action == "regression":
        return 0
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, ValueError, OSError, subprocess.TimeoutExpired) as exc:
        error = str(exc) if isinstance(exc, (RuntimeError, ValueError)) else type(exc).__name__
        print(json.dumps({"status": "inconclusive", "error": error}))
        sys.exit(2)
