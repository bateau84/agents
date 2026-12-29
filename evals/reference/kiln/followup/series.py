"""Prepare private assignments, claim once across restarts, and package a screened export.

This command never launches a model or executes code from the input archive.
"""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import random
import re
import shutil
import sys
import tarfile
import tempfile

HERE = Path(__file__).resolve().parent
PILOT = HERE.parent
sys.path.insert(0, str(HERE))
import packets

CASES = {**packets.CASES, "G": ("dispatch", "credits", "windows")}
ARMS = {**packets.ARMS, "G": ("none", "golang-testing", "test-driven-development", "both")}
CALLS = {"A": 8, "B": 40, "C": 16, "G": 12}
SEED = 25122602


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write(path, obj):
    with path.open("x") as f:
        json.dump(obj, f, sort_keys=True, indent=2, allow_nan=False)
        f.write("\n")


def files(root):
    if root.is_symlink() or not root.is_dir():
        raise ValueError("expected a real directory")
    for f in sorted(root.rglob("*")):
        if f.is_symlink() or not (f.is_dir() or f.is_file()):
            raise ValueError("unsupported file")
        if f.is_file():
            if f.stat().st_nlink != 1:
                raise ValueError("hard link")
            yield f.relative_to(root).as_posix(), f


def hashes(root):
    return {p: sha(f.read_bytes()) for p, f in files(root)}


def verify(root):
    actual = hashes(root)
    del actual["SHA256SUMS"]
    expected = {}
    for line in (root / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split("  ", 1)
        if name in expected:
            raise ValueError("duplicate manifest entry")
        expected[name] = digest
    if actual != expected:
        raise ValueError("file inventory or checksum mismatch")


def extract(archive, root):
    root.mkdir()
    total = 0
    with tarfile.open(archive, "r:gz") as t:
        for i, m in enumerate(t):
            name = PurePosixPath(m.name)
            total += m.size
            if (not name.parts or name.is_absolute() or ".." in name.parts or
                    i >= 5000 or total > 64_000_000 or not (m.isdir() or m.isfile())):
                raise ValueError("invalid study archive")
            dest = root / name
            if m.isdir():
                dest.mkdir(parents=True, exist_ok=True)
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                with dest.open("xb") as f:
                    shutil.copyfileobj(t.extractfile(m), f)


def unpack(archive, digest, root):
    if sha(archive.read_bytes()) != digest:
        raise ValueError("wrong input archive")
    extract(archive, root)
    outer = root / "kiln-study-01"
    verify(outer)
    extract(outer / "kiln.tar.gz", root / "evidence")
    verify(root / "evidence")
    extract(outer / "kiln-source.tar.gz", root / "source")
    verify(root / "source/kiln-source")


def schedule():
    # Reverse arm order within every matched case on its second appearance.
    rng = random.Random(SEED)
    for lane, cases in CASES.items():
        arms = list(ARMS[lane])
        rng.shuffle(arms)
        blocks = list(cases)
        rng.shuffle(blocks)
        for block in (1, 2):
            for i, case in enumerate(blocks):
                order = arms[i % len(arms):] + arms[:i % len(arms)]
                for arm in (order if block == 1 else order[::-1]):
                    ident = sha(f"{SEED}/{lane}/{case}/{arm}/{block}".encode())[:16]
                    yield dict(id=ident, lane=lane, case=case, arm=arm, block=block,
                               attempts=CALLS[lane], checks=2 if lane == "A" else 4, seconds=720)


def prepare(job, evidence, go):
    verify(evidence)
    verify(go)
    job.mkdir(mode=0o700)
    rows = list(schedule())
    for row in rows:
        folder = job / "packets" / row["id"]
        if row["lane"] == "G":
            src = go / row["case"]
            if set(hashes(src)) != {"repo/go.mod", "repo/logic.go", "brief.md"}:
                raise ValueError("unexpected Go input")
            shutil.copytree(src, folder)
        else:
            packets.build(evidence, PILOT, folder, row["lane"], row["case"], row["arm"])
        row["inputs"] = hashes(folder)
    (job / "started").mkdir()
    (job / "export").mkdir()
    plan = job / "plan.json"
    write(plan, dict(seed=SEED, model="openai/gpt-6-luna", reasoning="low",
                     evidence=sha((evidence / "SHA256SUMS").read_bytes()), rows=rows))
    write(job / "registration.json", {"plan": sha(plan.read_bytes())})


def registered(job):
    data = (job / "plan.json").read_bytes()
    if sha(data) != json.loads((job / "registration.json").read_bytes())["plan"]:
        raise ValueError("changed plan")
    return json.loads(data)["rows"]


def claim(job, lane):
    # Separate lane workers, one per lane. Reserve before the first provider attempt.
    for row in registered(job):
        marker = job / "started" / row["id"]
        if row["lane"] != lane or marker.exists():
            continue
        if hashes(job / "packets" / row["id"]) != row["inputs"]:
            raise ValueError("changed packet")
        marker.mkdir()
        return row
    return None


def publish(job, dest, *, edition="kiln-02"):
    """Pack only individually reviewed, staged text files. No implicit raw data."""
    if edition not in ("kiln-02", "kiln-03"):
        raise ValueError("unknown campaign")
    rows = registered(job)
    staged = job / "export"
    if not (staged / "REPORT.md").is_file() or not (staged / "LEDGER.md").is_file():
        raise ValueError("stage REPORT.md and LEDGER.md first")
    claimed = [row["id"] for row in rows if (job / "started" / row["id"]).is_dir()]
    outcomes = json.loads((staged / "outcomes.json").read_bytes())
    if not isinstance(outcomes, dict) or set(outcomes) != set(claimed):
        raise ValueError("account for every started cell in outcomes.json")
    for item in outcomes.values():
        if (not isinstance(item, dict) or item.get("status") not in
                ("submitted", "budget", "stopped", "infrastructure", "incomplete") or
                not isinstance(item.get("evidence"), str) or not item["evidence"].strip()):
            raise ValueError("record a status and evidence reference or reason for every start")
    content = {"plan.json": (job / "plan.json").read_bytes(),
               "registration.json": (job / "registration.json").read_bytes(),
               "started.json": json.dumps(claimed).encode()}
    for name, path in files(staged):
        if name not in ("REPORT.md", "LEDGER.md", "SETUP.md", "RECOVERY.md", "outcomes.json") and not re.fullmatch(
                r"(?:evidence|assessments|changes|results|controls)/[A-Za-z0-9_/-][A-Za-z0-9_./-]*"
                r"\.(?:md|json|jsonl|go|mod|patch|txt|csv|tsv|py|ts|sh)", name):
            raise ValueError("unstaged class of file: " + name)
        data = path.read_bytes()
        data.decode("utf-8")
        if b"\0" in data or re.search(rb"(?i)(?:authorization\s*:\s*bearer|BEGIN [A-Z ]*PRIVATE KEY"
                                     rb"|(?:refresh_token|access_token|api_key)[\"']?\s*[:=]\s*[\"']?\S+"
                                     rb"|/home/[^/\s]+/|[\w.+-]+@[\w.-]+\.[a-z]{2,})", data):
            raise ValueError("inspect sensitive data in " + name)
        content[name] = data
    content["SHA256SUMS"] = "".join(f"{sha(v)}  {k}\n" for k, v in sorted(content.items())).encode()
    # Write and re-read a temporary file before creating the final path. Never replace a result.
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        archive = Path(tmp) / "study.tar.gz"
        with tarfile.open(archive, "w:gz") as t:
            for name, data in content.items():
                info = tarfile.TarInfo(edition + "/" + name)
                info.size, info.mode = len(data), 0o600
                t.addfile(info, io.BytesIO(data))
        extract(archive, Path(tmp) / "check")
        verify(Path(tmp) / "check" / edition)
        os.link(archive, dest)
    return {"archive": str(dest), "sha256": sha(dest.read_bytes()), "started": len(claimed)}


def main():
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    cmds = p.add_subparsers(dest="cmd", required=True)
    cmds.add_parser("plan")
    cmd = cmds.add_parser("unpack")
    cmd.add_argument("archive", type=Path)
    cmd.add_argument("sha256")
    cmd.add_argument("root", type=Path)
    for action in ("prepare", "claim", "status", "pack"):
        cmd = cmds.add_parser(action)
        cmd.add_argument("job", type=Path)
        if action == "prepare":
            cmd.add_argument("evidence", type=Path)
            cmd.add_argument("go", type=Path)
        if action == "claim":
            cmd.add_argument("lane", choices=CASES)
        if action == "pack":
            cmd.add_argument("archive", type=Path)
            cmd.add_argument("--screened", action="store_true", required=True)
    a = p.parse_args()
    if a.cmd == "unpack":
        unpack(a.archive, a.sha256, a.root)
        return
    if a.cmd == "prepare":
        prepare(a.job, a.evidence, a.go)
        return
    if a.cmd == "claim":
        out = claim(a.job, a.lane)
    elif a.cmd == "pack":
        out = publish(a.job, a.archive)
    else:
        rows = list(schedule()) if a.cmd == "plan" else registered(a.job)
        out = {}
        for lane in CASES:
            group = [r for r in rows if r["lane"] == lane]
            out[lane] = dict(cells=len(group), maximum_attempts=sum(r["attempts"] for r in group),
                             maximum_checks=sum(r["checks"] for r in group))
            if a.cmd == "status":
                out[lane]["started"] = sum((a.job / "started" / r["id"]).is_dir() for r in group)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
