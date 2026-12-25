"""Offline repository exercise. OpenCode sessions are launched by the local coordinator."""
from pathlib import Path
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import uuid

HERE = Path(__file__).resolve().parent
BASE = Path(os.environ.get("BASE", Path.home() / "git/bateau84"))
AGENTS = "5bb09a880f879d16674afba7ad99c64c1d2aecd2"
SKILLS = "7fbfb4f1455d1ea5e2a0cc4b181f457c52b117b8"
REQUIRED = ("software-engineering", "golang-how-to", "golang-common-practice",
            "golang-troubleshooting", "golang-testing", "test-driven-development")
CELLS = ("B", "A", "S", "AS")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write(path, data):
    with path.open("x") as stream:
        json.dump(data, stream, indent=2, sort_keys=True)


def read(path):
    return json.loads(path.read_text())


def pinned(repo, commit, path):
    return digest(subprocess.check_output(["git", "-C", BASE / repo, "show", commit + ":" + path]))


def sources(path):
    files = {}
    for item in path.iterdir():
        if item.is_symlink() or not item.is_file():
            raise ValueError(f"unexpected entry {item.name}")
        if item.name not in {"TASK.md", "README.md", "go.mod"} and not re.fullmatch(
                "[a-zA-Z][a-zA-Z0-9_]*[.]go", item.name):
            raise ValueError(f"unexpected filename {item.name}")
        if item.name == "independent_test.go" or item.stat().st_size > 131072:
            raise ValueError("reserved or oversized source")
        files[item.name] = item.read_bytes()
    if len(files) > 30:
        raise ValueError("too many files")
    return files


def hash_files(files):
    return {name: digest(data) for name, data in files.items()}


def run(root, image, files):
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode="w") as archive:
        for name, content in files.items():
            entry = tarfile.TarInfo(name)
            entry.size = len(content)
            archive.addfile(entry, io.BytesIO(content))
    name = "practice-" + uuid.uuid4().hex
    cmd = ["podman", "run", "--rm", "--name", name, "-i", "--pull=never",
           "--network=none", "--read-only", "--cap-drop=ALL", "--user=65534:65534",
           "--security-opt=no-new-privileges", "--pids-limit=128", "--memory=1g",
           "--tmpfs=/tmp:rw,exec,size=640m,mode=1777", "-e", "HOME=/tmp",
           "-e", "GOTOOLCHAIN=local", "-e", "GOPROXY=off", "-e", "GOMAXPROCS=2",
           "-e", "CGO_ENABLED=0", image, "sh", "-ec",
           "mkdir /tmp/repo && cd /tmp/repo && tar xf -; "
           "rc=0; go test -count=1 -timeout=15s -v . >/tmp/result 2>&1 || rc=$?; "
           "head -c 65536 /tmp/result; exit $rc"]
    log = root / "logs" / (name + ".log")
    with log.open("xb") as output:
        try:
            result = subprocess.run(cmd, input=data.getvalue(), stdout=output,
                                    stderr=subprocess.STDOUT, timeout=120)
            code = result.returncode
        except subprocess.TimeoutExpired:
            subprocess.run(["podman", "rm", "-f", name], timeout=15)
            code = -1
    with log.open("rb") as stream:
        text = stream.read(65536).decode(errors="replace")
    return classify(code, text, log.name)


def classify(code, text, filename=""):
    if code == -1 or "panic: test timed out after" in text:
        status = "timeout"
    elif code == 0 and "--- PASS: Test" in text:
        status = "pass"
    elif code == 0:
        status = "no-passing-tests"
    elif code == 1 and ("panic:" in text or "fatal error:" in text):
        status = "runtime-error"
    elif code == 1 and "--- FAIL: Test" in text:
        status = "test-failure"
    elif code == 1 and ".go:" in text and re.search(r"(build|setup) failed", text):
        status = "build-failure"
    else:
        status = "inconclusive"
    return dict(status=status, code=code, log=filename, output=text)


def independent(files):
    return {k: v for k, v in files.items() if not k.endswith("_test.go")} | {
        "independent_test.go": (HERE / "oracle_test.go").read_bytes()}


def init(root):
    root.mkdir(mode=0o700)
    (root / "logs").mkdir()
    image = subprocess.check_output(["podman", "image", "inspect", "--format", "{{.Id}}",
                                     os.environ.get("GO_IMAGE", "docker.io/library/golang:1.25-bookworm")],
                                    text=True).strip()
    if not re.fullmatch("(sha256:)?[0-9a-f]{64}", image):
        raise ValueError("expected immutable local Go image")
    if subprocess.check_output(["podman", "info", "--format", "{{.Host.Security.Rootless}}"],
                               text=True).strip() != "true":
        raise ValueError("use rootless Podman")
    fixture = sources(HERE / "fixture")
    skills = {s: pinned("skills", SKILLS, "skills/" + s + "/SKILL.md") for s in REQUIRED}
    role = pinned("agents", AGENTS, "agents/coder.md")
    manifest = dict(image=image, agents=AGENTS, skills=SKILLS, coder_digest=role,
                    skill_digests=skills, baseline=hash_files(fixture),
                    oracle=digest((HERE / "oracle_test.go").read_bytes()))
    write(root / "manifest.json", manifest)
    good = fixture.copy()
    good["plan.go"] = good["plan.go"].replace(b"return orDefault(p.Overrides[desk], p.Default)",
        b"if n, ok := p.Overrides[desk]; ok { return n }; return p.Default")
    good["queue.go"] = good["queue.go"].replace(b"if desk.Elapsed >= p.interval(desk.ID)",
        b"if n := p.interval(desk.ID); n > 0 && desk.Elapsed >= n")
    controls = [run(root, image, f) for f in (fixture, independent(fixture), independent(good))]
    write(root / "controls.json", controls)
    if [r["status"] for r in controls] != ["pass", "test-failure", "pass"]:
        raise ValueError("control failed, inspect controls.json before any session")
    for cell in CELLS:
        path = root / cell
        path.mkdir()
        shutil.copytree(HERE / "fixture", path / "repo")
        (path / "checks").mkdir()
        write(path / "expected.json", dict(role=role if "A" in cell else None,
                                           skills=skills if "S" in cell else {}))
    print("Controls passed. Dispatch independent sessions per README.md.")


def validate(root, cell):
    label = root / cell
    files = sources(label / "repo")
    manifest = read(root / "manifest.json")
    old = sources(HERE / "fixture")
    if hash_files(old) != manifest["baseline"] or digest((HERE / "oracle_test.go").read_bytes()) != manifest["oracle"]:
        raise ValueError("fixture or oracle changed")
    for k in ("go.mod", "TASK.md", "README.md", "plan_test.go"):
        if old[k] != files.get(k):
            raise ValueError("protected file " + k)
    return label, files, manifest, old


def check(root, cell):
    label, files, manifest, _ = validate(root, cell)
    result = run(root, manifest["image"], files)
    stamp = label / "checks" / ("%03d.json" % (len(list((label / "checks").glob("*.json"))) + 1))
    snapshot = stamp.with_suffix("")
    snapshot.mkdir()
    for filename, content in files.items():
        (snapshot / filename).write_bytes(content)
    write(stamp, dict(files=hash_files(files), result=result))
    print(json.dumps(result["output"]))
    return int(result["status"] != "pass")


def exposure(trace, expected):
    # The coordinator extracts successful native events, never self-reported usage.
    if trace["role"] != expected["role"]:
        return "role-mismatch"
    if not trace["native"] or not trace["session"] or not trace["events"]:
        return "unverified"
    seen = {}
    for event in trace["events"]:
        if not event["id"] or not re.fullmatch("[0-9a-f]{64}", event["evidence_sha256"]):
            return "unverified"
        if event["kind"] == "skill":
            seen[event["name"]] = event["source_sha256"]
        elif event["kind"] == "edit":
            break
    else:
        return "no-edit"
    if seen != expected["skills"]:
        return "skill-mismatch"
    if any(e["kind"] == "skill" and expected["skills"].get(e["name"]) != e["source_sha256"]
           for e in trace["events"]):
        return "extra-or-changed-guidance"
    return "matched-attestation"


def verify(root, cell):
    label, files, manifest, old = validate(root, cell)
    expected = dict(role=manifest["coder_digest"] if "A" in cell else None,
                    skills=manifest["skill_digests"] if "S" in cell else {})
    trace = read(label / "trace.json")
    if not (label / "handback.md").read_text().strip():
        raise ValueError("missing handback")
    submitted = {k: v for k, v in files.items() if k.endswith("_test.go") and k not in old}
    inputs = dict(final=hash_files(files), trace_sha256=digest((label / "trace.json").read_bytes()),
                  handback_sha256=digest((label / "handback.md").read_bytes()),
                  image=manifest["image"], expected=expected)
    if (label / "review.json").exists():
        report = read(label / "review.json")
        if any(report.get(k) != v for k, v in inputs.items()):
            raise ValueError("review inputs changed, preserve the original")
        print(cell, "reusing unchanged review")
        return
    calls = dict(final=files, independent=independent(files))
    if submitted:
        calls["original_with_regression"] = old | submitted
    results = {k: run(root, manifest["image"], v) for k, v in calls.items()}
    report = dict(**inputs, exposure=exposure(trace, expected), submitted_test_files=sorted(submitted),
                  checks=results)
    write(label / "review.json", report)
    print(cell, report["exposure"], {k: v["status"] for k, v in results.items()})


def pack(root, partial=False):
    # Export only selected, reviewed records. Neither local logs nor provider state.
    selected = {"manifest.json": (root / "manifest.json").read_bytes(),
                "controls.json": (root / "controls.json").read_bytes(),
                "oracle_test.go": (HERE / "oracle_test.go").read_bytes()}
    selected.update({"baseline/" + k: v for k, v in sources(HERE / "fixture").items()})
    sessions = set()
    def collect(cell):
        selected = {}
        label, files, _, _ = validate(root, cell)
        report = read(label / "review.json")
        if any((label / k).is_symlink() for k in ("review.json", "handback.md", "trace.json", "expected.json", "checks")):
            raise ValueError("linked evidence")
        if "expected" in report and (report["expected"] != read(label / "expected.json")
                                     or report["image"] != read(root / "manifest.json")["image"]):
            raise ValueError("configuration changed")
        if report["final"] != hash_files(files):
            raise ValueError("sources changed since review")
        trace = read(label / "trace.json")
        if trace["session"] and trace["session"] in sessions:
            raise ValueError("reused session")

        for name in ["review.json", "trace.json", "handback.md", "expected.json"]:
            data = (label / name).read_bytes()
            if name in ("trace.json", "handback.md") and report[name.split(".")[0] + "_sha256"] != digest(data):
                raise ValueError("review input changed")
            selected[cell + "/" + name] = data
        for path in (label / "checks").glob("[0-9][0-9][0-9].json"):
            if path.is_symlink():
                raise ValueError("linked check")
            snapshot = path.with_suffix("")
            if snapshot.is_symlink():
                raise ValueError("linked snapshot")
            files_at_check = sources(snapshot)
            if read(path)["files"] != hash_files(files_at_check):
                raise ValueError("check snapshot changed")
            for name, content in files_at_check.items():
                selected[f"{cell}/checks/{path.stem}/{name}"] = content
            selected[cell + "/checks/" + path.name] = path.read_bytes()
        selected.update({cell + "/repo/" + k: v for k, v in files.items()})
        sessions.add(trace["session"])
        return selected

    omitted = []
    for cell in CELLS:
        try:
            selected.update(collect(cell))
        except (ValueError, KeyError, TypeError, OSError):
            if not partial:
                raise
            omitted.append(cell)
    if partial:
        if len(omitted) == len(CELLS):
            raise ValueError("no exportable cells")
        selected["coverage.json"] = json.dumps({"partial": True, "excluded": omitted}).encode()
    selected["SHA256SUMS"] = "".join(f"{digest(v)}  {k}\n" for k, v in sorted(selected.items())).encode()
    archive = root.with_name(root.name + (".partial.tar.gz" if partial else ".tar.gz"))
    with tarfile.open(archive, "x:gz") as output:
        for key, data in selected.items():
            entry = tarfile.TarInfo(key)
            entry.size = len(data)
            output.addfile(entry, io.BytesIO(data))
    with tarfile.open(archive) as checkfile:
        if any(checkfile.extractfile(k).read() != v for k, v in selected.items()):
            raise ValueError("archive mismatch")
    print("Inspect before sharing", archive)


if __name__ == "__main__":
    os.umask(0o077)
    op, path, *args = sys.argv[1:]
    if op == "pack-partial" and not args:
        sys.exit(pack(Path(path).resolve(), partial=True))
    if op not in ("init", "pack", "check", "verify") or (
            args != [] if op in ("init", "pack") else len(args) != 1 or args[0] not in CELLS):
        sys.exit("practice.py init|pack ROOT or practice.py check|verify ROOT B|A|S|AS")
    sys.exit(dict(init=init, pack=pack, check=check, verify=verify)[op](Path(path).resolve(), *args))
