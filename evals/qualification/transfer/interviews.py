"""Run one independent role interview per fresh directory, preserving partial results."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile

HERE = Path(__file__).resolve().parent
ROLES = ("coder", "specifier", "task-manager", "reviewer")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def collect(root):
    share = root / "share"
    packet = json.loads((share / "packet.json").read_text())
    reports = list(root.glob("run-report-*"))
    if len(reports) != 1:
        return False
    report, = reports
    for name in ("results.md", "answers.json", "provenance.json"):
        src = report / name
        if not src.is_file() or src.is_symlink():
            return False
        shutil.copyfile(src, share / name)
    provenance = json.loads((share / "provenance.json").read_text())
    answers = json.loads((share / "answers.json").read_text())
    if (any(digest(share / name) != provenance[field] for name, field in (
            ("results.md", "report_sha256"), ("answers.json", "answers_sha256"),
            ("packet.json", "packet_sha256"))) or
            provenance["role_sha256"] != {"B": None, "A": digest(share / "role.md")} or
            answers["source_run"] != provenance["source_run"]):
        raise ValueError("Mismatched interview evidence")
    rows = answers["interview"]["records"]
    expected = {(q["id"], t, 1) for q in packet["questions"] if q["set"] == "development" for t in "BA"}
    actual = {(r["question"], r["treatment"], r["iteration"]) for r in rows}
    if actual != expected or len(rows) != len(expected):
        return False
    missing = [r for r in rows if r["classification"] not in ("pass", "fail")]
    if missing:
        ungraded = [{"question": r["question"], "iteration": r["iteration"], "treatment": r["treatment"],
                     "source": r["source"], "response": r.get("response"),
                     "reason": r.get("reason", "no-verified-grade")} for r in missing]
        (share / "ungraded-answers.json").write_text(json.dumps(
            {"source_run": answers["source_run"], "answers_sha256": provenance["answers_sha256"],
             "ungraded": ungraded}, ensure_ascii=False, indent=2) + "\n")
        print(f"Missing verdicts {len(missing)}. See ungraded-answers.json.", flush=True)
    return not missing and all(r.get("response") and r.get("grade") is not None for r in rows)


def run(role, live, parent):
    agent = Path(os.environ["ROLE_ROOT"]) / "agents" / (role + ".md")
    packet = Path(os.environ["CODER_PACKET"]) if role == "coder" else HERE / (role + ".json")
    wrapper = Path(os.environ["EVAL_ROOT"]) / "scripts/run_evals.py"
    cmd = [sys.executable, "-I", "-B", str(wrapper), "--qualification-role", str(agent),
           "--qualification-packet", str(packet), "--cases", "development",
           "--iterations", "1", "--judge-circumstances"]
    plan = subprocess.check_output(cmd + ["--qualification-plan"])
    budget = json.loads(plan)
    print(role, budget, flush=True)
    if (budget["treatments"] != ["B", "A"] or budget["maximum_target_attempts"] != 8 or
            budget["maximum_judge_attempts"] != 8 or budget["maximum_report_attempts"] != 1):
        raise ValueError("Unexpected budget")
    if not live:
        return 0
    cmd += ["--engine", "podman", "--image", os.environ["IMAGE"],
            "--model", os.environ["TARGET_MODEL"], "--reasoning", "low",
            "--judge-model", os.environ["JUDGE_MODEL"], "--judge-reasoning", "medium",
            "--models-catalog", os.environ["CATALOG"]]
    parent.mkdir(parents=True, exist_ok=True)
    root = Path(tempfile.mkdtemp(prefix=role+"-", dir=parent)).resolve()
    print("Private interview", root, flush=True)
    share = root / "share"
    share.mkdir()
    shutil.copyfile(agent, share / "role.md")
    shutil.copyfile(packet, share / "packet.json")
    (share / "plan.json").write_bytes(plan)
    status = 2
    try:
        rc = subprocess.run(cmd + ["--artifact-dir", str(root / "run")]).returncode
        if collect(root) and rc in (0, 1):
            status = rc
        return status
    finally:
        (share / "status.txt").write_text(f"exit={status}\n")
        archive = root.with_name(root.name + ".tar.gz")
        with tarfile.open(archive, "x:gz") as bundle:
            for name in ("plan.json", "packet.json", "role.md", "results.md",
                         "answers.json", "provenance.json", "ungraded-answers.json", "status.txt"):
                if (share / name).is_file():
                    bundle.add(share / name, arcname=name, recursive=False)
        print("Inspect before sharing", archive, flush=True)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("plan", "live"))
    parser.add_argument("role", choices=ROLES)
    parser.add_argument("output_parent", type=Path, nargs="?")
    args = parser.parse_args()
    if args.mode == "live" and not args.output_parent:
        parser.error("provide the private output parent")
    sys.exit(run(args.role, args.mode == "live", args.output_parent))
