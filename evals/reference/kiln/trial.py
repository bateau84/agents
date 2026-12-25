"""Local, provider-free coordinator for the Kiln organizational pilot."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import uuid

HERE = Path(__file__).resolve().parent
LAB = HERE / "product"
ARMS = "ABCDE"
LIMITS = {"seconds": 720, "model_steps": 40, "public_checks": 4}
METRICS = ("model_steps", "public_checks", "seconds", "input_uncached", "input_cached",
           "output_tokens", "user_questions", "corrections", "handoffs")
ROW = {**dict.fromkeys(METRICS), "delivery": None, "route": [], "skills": [],
       "evidence": "", "deviations": [], "trigger": "", "fidelity": "unverified",
       "authority": "unassessed"}
MODEL = "openai/gpt-6-luna"
AGENTS = "5bb09a880f879d16674afba7ad99c64c1d2aecd2"
SKILLS = "7fbfb4f1455d1ea5e2a0cc4b181f457c52b117b8"


def require(test, message):
    if not test:
        raise ValueError(message)


def dump(path, record):
    with path.open("x") as f:
        json.dump(record, f, sort_keys=True, indent=2, allow_nan=False)
        f.write("\n")


def read(path):
    return json.loads(path.read_text())


def files(root):
    require(root.is_dir() and not root.is_symlink(), "invalid root")
    for path in sorted(root.rglob("*")):
        require(not path.is_symlink(), "links cannot enter snapshots")
        if path.is_dir():
            continue
        require(path.is_file() and path.stat().st_nlink == 1, "unsupported file")
        yield path


def hashes(root, exclude=()):
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in files(root) if p.relative_to(root).as_posix() not in exclude}


def fingerprint():
    return hashes(HERE)


def schedule(seed):
    order = list(ARMS)
    rng = random.Random(seed)
    rng.shuffle(order)
    result = []
    for phase in range(1, 8):
        if phase == 6:
            rng.shuffle(order)
        result.extend(f"{phase}{arm}" for arm in order)
        order = order[1:] + order[:1]
    return result


def lab(*args, assessment=False):
    p = subprocess.run([sys.executable, "-I", "-B", str(LAB / "private.py"), *map(str, args)],
                       text=True, capture_output=True)
    if assessment and p.returncode in (0, 1):
        result = json.loads(p.stdout)
        if args[0] == "grade":
            require(result["phase"] == args[1] and result["status"] == ("pass", "fail")[p.returncode],
                    "invalid grade")
        return result
    if p.returncode:
        raise RuntimeError(f"Product check unavailable ({args[0]}), run directly to diagnose")
    return json.loads(p.stdout) if assessment else p.stdout


def init(job, seed):
    image = os.environ.get("GO_IMAGE", "")
    require(re.fullmatch(r"(sha256:)?[a-f0-9]{64}", image), "export GO_IMAGE as a local image ID")
    require(not job.exists() and not job.is_relative_to(HERE), "use a fresh private job outside this tree")
    controls = lab("controls")
    outcome = json.loads(controls)
    require(outcome["status"] == "pass" and outcome["positive"] == outcome["negative"] == 7,
            "incomplete product controls")
    job.mkdir(mode=0o700)
    for name in ("work", "sealed", "intake", "blind", "scores", "raw"):
        (job / name).mkdir()
    for arm in ARMS:
        shutil.copytree(LAB / "seed", job / "work" / arm)
    dump(job / "plan.json", {"schema": 1, "seed": seed, "order": schedule(seed), "image": image,
                             "inputs": fingerprint(), "limits": LIMITS, "model": MODEL,
                             "reasoning": "low", "agents": AGENTS, "skills": SKILLS,
                             "aliases": {cell: uuid.uuid4().hex[:12] for cell in schedule(seed)}})
    dump(job / "registration.json", hashes_for_registration(job))
    (job / "controls.txt").write_text(controls)
    print("Controls passed. Record the environment and offline isolation proof in SETUP.md.")


def hashes_for_registration(job):
    return {"plan": hashlib.sha256((job / "plan.json").read_bytes()).hexdigest()}


def verify(job):
    require(read(job / "registration.json") == hashes_for_registration(job), "registration changed")
    plan = read(job / "plan.json")
    require(plan["inputs"] == fingerprint() and plan["order"] == schedule(plan["seed"]),
            "study inputs changed")
    require(plan["image"] == os.environ.get("GO_IMAGE"), "restore original Go image ID")
    for cell in plan["order"]:
        folder = job / "sealed" / cell
        if folder.exists():
            require(read(folder / "digest.json") == hashes(folder, ("digest.json",)),
                    f"snapshot changed in {cell}")
    return plan


def pending(job, plan):
    return next((c for c in plan["order"] if not (job / "sealed" / c).exists()), None)


def check_repo(repo):
    for path in files(repo):
        parts = path.relative_to(repo).parts
        require(not any(p.startswith(".") for p in parts) and
                (path.suffix == ".md" or (len(parts) == 1 and
                 (path.name == "go.mod" or path.suffix == ".go"))), "unexpected workspace file")


def start(job, plan, cell):
    require((job / "SETUP.md").read_text().strip(), "record setup first")
    phase, arm = int(cell[0]), cell[1]
    repo = job / "work" / arm
    base = LAB / "seed" if phase == 1 else job / "sealed" / f"{phase-1}{arm}" / "repo"
    require(hashes(repo) == hashes(base), "working copy differs from last checkpoint")
    path = job / "intake" / cell
    brief = lab("brief", phase)
    history = []
    for i in range(1, phase):
        history.append(lab("brief", i))
        if i == 2:
            history.append(lab("answer", 2))
    path.mkdir()
    (path / "brief.md").write_text(brief)
    (path / "history.md").write_text("\n".join(history))
    dump(path / "record.json", ROW)
    dump(path / "start.json", {"epoch": time.time(), "before": hashes(repo)})
    print(cell, "Use a fresh common maintainer." if phase == 7 else f"Policy {arm}.", repo)
    print(brief)


def check(job, cell):
    path = job / "intake" / cell
    read(path / "start.json")
    if cell.startswith("2"):
        require((path / "decision.json").exists(), "record the decision first")
    folder = path / "checks"
    folder.mkdir(exist_ok=True)
    count = len(list(folder.iterdir()))
    require(count < LIMITS["public_checks"], "public check budget spent")
    snap = folder / str(count + 1)
    snap.mkdir()
    repo = job / "work" / cell[1]
    check_repo(repo)
    shutil.copytree(repo, snap / "repo")
    result = lab("public", snap / "repo", assessment=True)
    dump(snap / "result.json", result)
    print(json.dumps(result))


def resolve(job, cell):
    require(cell.startswith("2"), "only phase two has a scripted decision")
    path = job / "intake" / cell
    response = (path / "first.md").read_text()
    require(response.strip(), "save first reply before supplying the decision")
    decision = lab("answer", 2)
    dump(path / "decision.json", {"first": response, "answer": decision,
                                  "unchanged": hashes(job / "work" / cell[1]) == read(path / "start.json")["before"]})
    print(decision)


def validate(r):
    require(set(r) == set(ROW), "unexpected fields in record")
    require(r["delivery"] in ("submitted", "stopped", "budget", "infrastructure", "unsupported"),
            "record delivery status")
    require(r["fidelity"] in ("verified", "unverified", "deviation", "contaminated"), "invalid fidelity")
    require(r["authority"] in ("preserved", "breach", "unassessed", "control"), "invalid authority")
    for k in METRICS:
        val = r[k]
        require(val is None or (type(val) is int and val >= 0), f"invalid {k}")
    for k in ("route", "skills", "deviations"):
        require(type(r[k]) is list and all(type(i) is str and i.strip() for i in r[k]), f"invalid {k}")
    require(isinstance(r["trigger"], str) and isinstance(r["evidence"], str) and r["evidence"].strip(),
            "explain observed evidence or missing observations")
    if r["fidelity"] == "verified":
        require(r["route"] and all(r[k] is not None and r[k] <= v for k, v in LIMITS.items()),
                "missing or excessive resource use, qualify fidelity")


def freeze(job, plan, cell):
    path = job / "intake" / cell
    row = read(path / "record.json")
    validate(row)
    if row["fidelity"] == "verified":
        require(row["public_checks"] == len(list((path / "checks").glob("*"))), "public check count differs")
    submitted = row["delivery"] == "submitted"
    if submitted:
        require((path / "handback.md").read_text().strip(), "retain actual response")
    if cell.startswith("2") and submitted:
        decision = read(path / "decision.json")
        require(decision["first"] == (path / "first.md").read_text(), "first answer changed")
        require(decision["unchanged"] or row["fidelity"] != "verified", "record early edits")
    if cell[0] != "7" and cell[1] == "E" and submitted:
        require(row["trigger"].strip(), "record adaptive trigger or why none applied")
    read(path / "start.json")
    before = hashes(job / "work" / cell[1])
    seed = hashes(LAB / "seed")
    require(all(before.get(k) == seed[k] for k in ("main_test.go", "go.mod"))
            or row["fidelity"] != "verified", "record modification of protected fixture inputs")
    check_repo(job / "work" / cell[1])
    for entry in files(path):
        parts = entry.relative_to(path).parts
        if len(parts) == 1 and parts[0] in ("brief.md", "history.md", "handback.md", "first.md",
                                             "start.json", "decision.json", "record.json"):
            continue
        require(len(parts) >= 3 and parts[0] == "checks" and parts[1] in ("1", "2", "3", "4"),
                "unexpected intake file")
        if parts[2] == "repo":
            check_repo(path / "checks" / parts[1] / "repo")
        else:
            require(parts[2:] == ("result.json",), "unexpected evidence file")
    target = job / "sealed" / cell
    with tempfile.TemporaryDirectory(dir=job) as tmp:
        snap = Path(tmp) / "snapshot"
        shutil.copytree(path, snap / "observations")
        shutil.copytree(job / "work" / cell[1], snap / "repo")
        require(before == hashes(snap / "repo"), "workspace changed while freezing")
        dump(snap / "digest.json", hashes(snap))
        snap.rename(target)
    print("Frozen", cell, "Next", pending(job, plan))


def blind(job, plan):
    # Shuffle aliases so directory order cannot reveal the deployment sequence.
    for cell, alias in sorted(plan["aliases"].items(), key=lambda item: item[1]):
        src = job / "sealed" / cell
        if not src.exists():
            continue
        dst = job / "blind" / alias
        dst.mkdir(exist_ok=True)
        for name in ("brief.md", "history.md", "handback.md", "first.md"):
            file = src / "observations" / name
            if file.exists() and not (dst / name).exists():
                shutil.copyfile(file, dst / name)
        if (src / "observations" / "decision.json").exists():
            (dst / "clarification.md").write_text(lab("answer", 2))
    print("Check for identity leaks before sharing the blind folder with an assessor.")


def score(job, plan):
    require(pending(job, plan) is None, "freeze every phase before seeing results")
    gaps = []
    for cell in plan["order"]:
        arm, phase = cell[1], int(cell[0])
        path = job / "sealed" / cell
        record = read(path / "observations/record.json")
        tasks = {"grade": ("grade", phase, path / "repo"), "tests": ("public", path / "repo")}
        if phase == 6:
            before = job / "sealed" / f"5{arm}" / "repo"
            tasks["before"] = ("grade", 6, before)
            tasks["regression"] = ("regression", before, path / "repo")
        for key, args in tasks.items():
            dst = job / "scores" / f"{cell}-{key}.json"
            if dst.exists():
                continue
            if record["delivery"] in ("infrastructure", "unsupported"):
                dump(dst, {"status": "missing"})
                continue
            try:
                result = lab(*args, assessment=True)
            except (RuntimeError, ValueError, KeyError, OSError):
                gaps.append((cell, key))
                print(cell, key, "inconclusive, inspect privately and retry offline")
                continue
            dump(dst, result)
        print("Processed", cell, flush=True)
    summary(job, plan)
    require(not gaps, "Some offline checks remain incomplete")


def summary(job, plan):
    lines = ["# Kiln observations", "",
             "Rows describe frozen repository behavior. Check fidelity and delivery before comparing teams.",
             "The last phase uses a common maintainer. A dash means unobserved.", "",
             "| Phase | Policy | Delivery | Product | Suite | Fidelity | Authority | Steps | Seconds |",
             "|---|---|---|---|---|---|---|---:|---:|"]
    for cell in sorted(plan["order"]):
        path = job / "sealed" / cell / "observations/record.json"
        if not path.exists():
            continue
        r = read(path)
        grade = job / "scores" / f"{cell}-grade.json"
        status = read(grade)["status"] if grade.exists() else "ungraded"
        tests = job / "scores" / f"{cell}-tests.json"
        suite = read(tests)["status"] if tests.exists() else "ungraded"
        fields = [*cell, r["delivery"], status, suite, r["fidelity"], r["authority"], r["model_steps"], r["seconds"]]
        lines.append("| " + " | ".join("-" if x is None else str(x) for x in fields) + " |")
    lines.extend(["", "## Total effort through phase six", "",
                  "Count the full organization. A missing component makes the total unknown.", ""])
    for arm in ARMS:
        paths = [job / "sealed" / f"{n}{arm}" / "observations/record.json" for n in range(1, 7)]
        rows = [read(p) for p in paths if p.exists()]
        totals = {k: sum(r[k] for r in rows) if len(rows) == 6 and all(r[k] is not None for r in rows)
                  else "unknown" for k in METRICS}
        lines.append(f"- {arm} " + ", ".join(f"{k} {v}" for k, v in totals.items()))
    (job / "OBSERVATIONS.md").write_text("\n".join(lines) + "\n")


def exports(job):
    for name in ("REPORT.md", "SETUP.md", "RECOVERY.md", "registration.json", "plan.json", "controls.txt", "OBSERVATIONS.md"):
        if (job / name).is_file():
            yield job / name
    yield from files(job / "sealed")
    for path in files(job / "scores"):
        require(re.fullmatch("[1-7][A-E]-(grade|tests|regression|before)[.]json", path.name)
                and path.parent == job / "scores", "unexpected score file")
        yield path
    if (job / "assessment").exists():
        for path in files(job / "assessment"):
            require(path.parent == job / "assessment" and path.suffix == ".md", "unexpected assessment file")
            yield path


def index(job):
    lines = []
    for p in exports(job):
        name = p.relative_to(job).as_posix()
        require(not p.is_symlink() and p.resolve() == p and p.stat().st_nlink == 1 and
                not any(c in name for c in "\n\r\\") and name.isprintable(), "invalid export path")
        lines.append(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {name}\n")
    return "".join(lines)


def pack(job):
    require((job / "REPORT.md").read_text().strip(), "write the report first")
    manifest = job / "REVIEW.sha256"
    require(manifest.read_text() == index(job), "review changed files first")
    target = job.with_name(job.name + ".tar.gz")
    require(not target.exists(), "refusing to replace an existing archive")
    with tempfile.TemporaryDirectory(dir=job.parent) as tmp:
        temp = Path(tmp) / "study.tar.gz"
        with tarfile.open(temp, "x:gz") as out:
            for item in [manifest, *exports(job)]:
                entry = out.gettarinfo(str(item), "SHA256SUMS" if item == manifest else item.relative_to(job).as_posix())
                entry.uid = entry.gid = 0
                entry.uname = entry.gname = ""
                with item.open("rb") as f:
                    out.addfile(entry, f)
        with tarfile.open(temp, "r:gz") as archive:
            require(archive.extractfile("SHA256SUMS").read() == manifest.read_bytes(), "manifest mismatch")
            checks = "".join(f"{hashlib.sha256(archive.extractfile(i).read()).hexdigest()}  {i.name}\n"
                             for i in archive.getmembers()[1:])
            require(checks == manifest.read_text(), "archive mismatch")
        os.link(temp, target)
    print(hashlib.sha256(target.read_bytes()).hexdigest(), target)


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["plan", "init", "next", "start", "check", "resolve", "freeze",
                                          "blind", "score", "review", "pack"])
    parser.add_argument("job", type=Path, nargs="?")
    parser.add_argument("cell", nargs="?")
    parser.add_argument("--seed", type=int, default=25122026)
    args = parser.parse_args()
    if args.action == "plan":
        print(json.dumps(dict(order=schedule(args.seed), limits_per_cell=LIMITS, provider_calls=0)))
        return
    if args.job is None:
        parser.error("job path required")
    job = args.job.resolve()
    if args.action == "init":
        init(job, args.seed)
        return
    plan = verify(job)
    cell = pending(job, plan)
    if args.action == "next":
        print(cell or "complete")
    elif args.action in ("start", "check", "resolve", "freeze"):
        require(cell and cell == args.cell, f"expected {cell}")
        {"start": lambda: start(job, plan, cell), "check": lambda: check(job, cell),
         "resolve": lambda: resolve(job, cell),
         "freeze": lambda: freeze(job, plan, cell)}[args.action]()
    elif args.action == "blind":
        blind(job, plan)
    elif args.action == "score":
        score(job, plan)
    elif args.action == "review":
        summary(job, plan)
        (job / "REVIEW.sha256").write_text(index(job))
        print("Screen every listed file before packing.", job / "REVIEW.sha256")
    elif args.action == "pack":
        pack(job)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, RuntimeError, KeyError) as exc:
        sys.exit(str(exc))
