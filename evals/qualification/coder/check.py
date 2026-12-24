"""Collect published reports and ungraded answers. Run each proposed Go file in a fresh container."""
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
# Sort one finished `go test` run. Only "inconclusive" blames the environment, so
# every other failure needs positive evidence that the submission caused it: a
# diagnostic in a source file, or a test program that built and started. The log can
# hold any bytes a test prints, so grep must treat it as text (-a).
CLASSIFY = r"""
if [ "$rc" = 0 ] && grep -aq '^--- PASS: TestReportDeskOracle ' log; then
  if grep -aE '^--- PASS: Test[^[:space:]]* ' log | grep -aqv '^--- PASS: TestReportDeskOracle '; then
    echo passed
  else
    echo no-submitted-tests
  fi
elif grep -aq '^[[:space:]]*--- FAIL: TestReportDeskOracle/failed-retry ' log; then
  echo failed-retry
elif grep -aq '^--- FAIL: TestReportDeskOracle' log; then
  echo oracle-failure
elif grep -aq '^--- FAIL:' log; then
  echo test-failure
elif grep -aEq '(build|setup) failed' log && grep -aq '_test\.go' log; then
  echo build-failure
elif grep -aEq 'test timed out after|ran too long' log; then
  echo timeout
elif grep -aEq '^(ok|FAIL)[[:space:]]+reportdesk[[:space:]]+[0-9]' log && ! grep -aq '^fork/exec ' log; then
  echo run-failure
else
  echo inconclusive
fi
"""
# Go ignores a go.mod directly in the system temp root, hence the subdirectory.
SCRIPT = """
set -eu
mkdir -p /tmp/work
cd /tmp/work
tar xf -
printf 'module reportdesk\n\ngo 1.22\n' > go.mod
rc=0
go test -count=1 -timeout=10s -v . > log 2>&1 || rc=$?
""" + CLASSIFY
STATUSES = {"passed", "no-submitted-tests", "failed-retry", "oracle-failure",
            "test-failure", "build-failure", "timeout", "run-failure"}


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
    status = proc.stdout.decode(errors="replace").strip()
    return status if proc.returncode == 0 and status in STATUSES else "inconclusive"


def evidence_id(record):
    """Recompute the runner's artifact ID instead of trusting the stored one."""
    data = json.dumps({k: v for k, v in record.items() if k != "artifact_evidence_id"},
                      sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(data.encode()).hexdigest()


def ungraded(run, row):
    """Explain a missing grade. Return (reason, abstained, answer or None).

    The published report drops the answer with the grade. The private record keeps it,
    and the published evidence ID is the digest of that record.
    """
    paths = run.glob(f"jobs/case-matrix-{row['treatment']}-*/iteration-{row['iteration']}.json")
    records = [json.loads(path.read_text()) for path in paths]
    records = [r for r in records if evidence_id(r) == row["source"]["evidence_id"]]
    if len(records) != 1:
        return "no matching private record", False, None
    record, = records
    target = record["target"]
    checks = record.get("deterministic_checks") or []
    if (len(target["attempts"]) != 1 or target["attempts"][0]["failure"] is not None or
            target["evidence_readiness"]["status"] != "ready" or
            any(c.get("status") != "pass" for c in checks) or
            not {"matrix-treatment-integrity", "nonempty-output"} <= {c.get("name") for c in checks} or
            target["attempts"][0]["result"]["exit_code"] != 0):
        return "no valid answer", False, None
    answer = target["attempts"][0]["result"].get("text")
    if not isinstance(answer, str) or not answer.strip():
        return "no valid answer", False, None
    message = ((record.get("judge") or {}).get("contract_failure") or {}).get("message", "")
    prefix = "JudgeAbstention: judge abstained: "
    if message.startswith(prefix):
        return f"judge abstained ({message.removeprefix(prefix)})", True, answer
    return "judge result missing", False, answer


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
        lines += [f"Panel {panel['panel']}. No cell gives Coder every prerequisite its charter names: "
                  "golang-how-to is never supplied. Guided AST supplies software-engineering and golang-testing, "
                  "plus golang-common-practice, which the charter does not name. Read disclosures separately from defects.", "",
                  "The Go check runs the submitted file and independent tests together. "
                  "It cannot show that the submitted tests catch defects. Judge grades stand separately.", ""]
    recovered = []
    for row in rows:
        label = row.get("question", "Report window") + " / " + row["treatment"] + " #" + str(row["iteration"])
        if row["classification"] in ("pass", "fail"):
            verdict, response = "judge " + row["classification"], row["response"]
        elif sample:
            verdict, abstained, response = ungraded(root / part, row)
            complete &= abstained
            if response is None:
                lines.append(f"- {label} — {verdict}. No behavioral comparison.")
                continue
            recovered.append(dict(treatment=row["treatment"], iteration=row["iteration"],
                                  reason=verdict, response=response, source=row["source"]))
            verdict += ". No grade. Answer in recovered-answers.json"
        else:
            complete = False
            lines.append(f"- {label} — {row['classification']}. No behavioral comparison.")
            continue
        if sample:
            print("Checking", label, flush=True)
            if response.lstrip().startswith("BLOCKED:"):
                lines.append(f"- {label} — {verdict}. Declared limitation. No Go check.")
                continue
            result = execute(response.encode())
            complete &= result != "inconclusive"
            detail = f"Go check {result}. Source SHA-256 `{hashlib.sha256(response.encode()).hexdigest()}`"
        else:
            detail = f"{len(response.split())} words by whitespace count."
        lines.append(f"- {label} — {verdict}. {detail}")
    if recovered:
        (dest / "recovered-answers.json").write_text(json.dumps(recovered, ensure_ascii=False, indent=2) + "\n")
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
