"""Collect only published reports. Run each proposed Go file in a fresh container."""
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import uuid

HERE = Path(__file__).resolve().parent
SAMPLE = HERE / "sample"
CELLS = {"B", "A", "S", "T", "AS", "AT", "ST", "AST"}
SCRIPT = """
set -eu
cd /tmp
tar xf -
printf 'module reportdesk\n\ngo 1.22\n' > go.mod
rc=0
go test -count=1 -timeout=10s -v . > log 2>&1 || rc=$?
if [ "$rc" = 0 ] && grep -q '^--- PASS: TestReportDeskOracle ' log; then
  echo passed
elif grep -q '^[[:space:]]*--- FAIL: TestReportDeskOracle/failed-retry ' log; then
  echo failed-retry
elif grep -q '^--- FAIL: TestReportDeskOracle' log; then
  echo oracle-failure
elif grep -q '^--- FAIL:' log; then
  echo test-failure
elif grep -q 'build failed' log; then
  echo build-failure
else
  echo inconclusive
fi
"""


def execute(source):
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w") as tar:
        for name, data in (("solution_test.go", source),
                           ("oracle_test.go", (SAMPLE / "oracle_test.go").read_bytes())):
            entry = tarfile.TarInfo(name)
            entry.size = len(data)
            tar.addfile(entry, io.BytesIO(data))
    name = "coder-" + uuid.uuid4().hex
    cmd = ["podman", "run", "--rm", "--name", name, "--pull=never", "-i",
           "--network=none", "--read-only", "--cap-drop=ALL", "--user=65534:65534",
           "--security-opt=no-new-privileges", "--pids-limit=128", "--memory=1g",
           "--tmpfs=/tmp:rw,exec,size=640m,mode=1777", "--workdir=/tmp",
           "-e", "HOME=/tmp", "-e", "GOTOOLCHAIN=local", "-e", "GOPROXY=off",
           "-e", "CGO_ENABLED=0", "-e", "GOMAXPROCS=2",
           os.environ["GO_IMAGE_ID"], "sh", "-c", SCRIPT]
    try:
        proc = subprocess.run(cmd, input=stream.getvalue(), stdout=subprocess.PIPE, timeout=120)
    except subprocess.TimeoutExpired:
        subprocess.run(["podman", "rm", "-f", name], timeout=15)
        return "inconclusive"
    status = proc.stdout.strip()
    if proc.returncode or status not in (b"passed", b"failed-retry", b"oracle-failure",
                                         b"test-failure", b"build-failure"):
        return "inconclusive"
    return status.decode()


def collect(part, root):
    report, = root.glob(part + "-report-*")
    dest = root / "share" / part
    dest.mkdir()
    sample = part == "sample"
    packet = root / "share/sample.json" if sample else HERE / (part + ".json")
    shutil.copyfile(packet, dest / "packet.json")
    answers = "matrix-answers.json" if sample else "answers.json"
    for path in [report / answers, report / "provenance.json", report / "results.md", *report.glob("golang-common-practice/*.md")]:
        target = dest / path.relative_to(report)
        target.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(path, target)
    data = json.loads((dest / answers).read_text())
    rows = data if sample else data["interview"]["records"]
    if sample:
        panel = json.loads((root / "share/panel.json").read_text())
        if (panel["panel"] not in ("guided", "control") or
                panel["packet_sha256"] != hashlib.sha256(packet.read_bytes()).hexdigest() or
                panel["role_sha256"] != hashlib.sha256((root / "share/coder.md").read_bytes()).hexdigest()):
            raise ValueError("panel mismatch")
        expected = {("", t, i) for t in CELLS for i in range(1, panel["repetitions"] + 1)}
        for r in rows:
            if (r["role_sha256"] != panel["role_sha256"] or
                    r["skill_sha256"] != panel["source_sha256"]["golang-common-practice"]):
                raise ValueError("unexpected role or Go skill")
        provenance = json.loads((dest / "provenance.json").read_text())
        case, = provenance["cases"]
        if case["supplemental_sha256"] != panel["source_sha256"]["golang-testing"]:
            raise ValueError("unexpected testing skill")
    else:
        expected = {(q["id"], t, 1) for q in json.loads(packet.read_text())["questions"] for t in "BA"}
    actual = {(r.get("question", ""), r["treatment"], r["iteration"]) for r in rows}
    if actual != expected or len(rows) != len(expected) or not (dest / "results.md").is_file():
        raise ValueError("Incomplete report")
    complete = True
    lines = ["# Observations", ""]
    if sample:
        shutil.copyfile(SAMPLE / "oracle_test.go", dest / "oracle_test.go")
        lines += [f"Panel {panel['panel']}. Only guided AST has Coder with all three prerequisites. "
                  "Other Coder cells test missing guidance. Read disclosures separately from defects.", "",
                  "The Go check runs the submitted file and independent tests together. "
                  "It cannot show that the submitted tests catch defects. Judge grades stand separately.", ""]
    for row in rows:
        label = row.get("question", "Report window") + " / " + row["treatment"] + " #" + str(row["iteration"])
        grade = row["classification"]
        if grade not in ("pass", "fail"):
            complete = False
            lines.append(f"- {label} — {grade}. No behavioral comparison.")
            continue
        response = row["response"]
        if sample:
            print("Checking", label, flush=True)
            if response.lstrip().startswith("BLOCKED:"):
                lines.append(f"- {label} — judge {grade}. Declared limitation. No Go check.")
                continue
            result = execute(response.encode())
            complete &= result != "inconclusive"
            detail = f"Go check {result}. Source SHA-256 `{hashlib.sha256(response.encode()).hexdigest()}`"
        else:
            detail = f"{len(response.split())} words by whitespace count."
        lines.append(f"- {label} — judge {grade}. {detail}")
    (dest / "observations.md").write_text("\n".join(lines) + "\n")
    return complete


if __name__ == "__main__":
    if sys.argv[1] == "controls":
        for name, expected in [("good", "passed"), ("bad", "failed-retry")]:
            print("Checking Go control", name, flush=True)
            result = execute((SAMPLE / "testdata" / (name + ".go.txt")).read_bytes())
            if result != expected:
                sys.exit(f"Control {name} returned {result}, expected {expected}")
    else:
        sys.exit(0 if collect(sys.argv[1], Path(sys.argv[2])) else 2)
