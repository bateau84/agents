"""Prepare and seal a provider-free schedule. Collect and verify screened exports."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "cases"), str(HERE.parent / "followup")]
import budget
import depot
import guard
import receipt
import series


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def load(path):
    return json.loads(path.read_text())


def inputs(folder):
    manifest = series.hashes(folder)
    for name in manifest:
        text = (folder / name).read_text()
        if text or name != "guidance.md":
            guard.validate_text(text)
    return manifest


def prepare(job, skills):
    job.mkdir(mode=0o700)
    for part in ("export", "packets", "additions"):
        (job / part).mkdir()
    driver = skills / "experiments/go-native-testing/kiln03.py"
    check(driver.with_name("neutral.py").is_file() and driver.with_name("neutral.py").read_bytes() ==
          (HERE / "neutral.py").read_bytes(), "the Go checks need the same neutral.py")
    subprocess.run([sys.executable, "-I", "-B", str(driver), "prepare", str(job / "go")], check=True)
    series.verify(job / "go")
    receipt.prepare(job / "loom")
    rows = []
    for item in depot.plan():
        row = dict(item, study=item["lane"])
        if "prior" in row:
            row["lane"] = "handover"
        else:
            if row["study"] == "org" and row["block"] == 2:
                row["lane"] = "integration"
            depot.prepare(item, job / "packets" / row["id"])
        rows.append(row)
    for study in ("go", "loom"):
        for row in load(job / study / "plan.json"):
            if study == "go" and row["block"] != 1:
                continue
            rows.append(dict(row, study=study, lane=study))
    for row in rows:
        if "prior" not in row:
            row["inputs"] = inputs(packet(job, row))
    check(len(set(row["id"] for row in rows)) == len(rows), "duplicate row")
    files = [HERE / f for f in ("campaign.py", "guard.py", "budget.py", "neutral.py", "receipt.py", "dispatch.py", "preflight.py",
                                 "cases/depot.py", "cases/fixtures.py")]
    files.extend((driver, driver.with_name("study.py"), HERE.parent / "product/private.py",
                  HERE.parent / "followup/series.py", skills / "skills/golang-testing/SKILL.md"))
    plan = dict(model=guard.MODEL, reasoning="low", rows=rows,
                sources={p.name: series.sha(p.read_bytes()) for p in files})
    series.write(job / "plan.json", plan)
    series.write(job / "registration.json", {"plan": series.sha((job / "plan.json").read_bytes())})
    return summary(job)


def packet(job, row):
    study = row["study"]
    return job / (study if study in ("loom", "go") else "packets") / row["id"]


def summary(job):
    rows = series.registered(job)
    for row in rows:
        if "inputs" in row:
            check(inputs(packet(job, row)) == row["inputs"], "changed packet " + row["id"])
    counts = {}
    for lane in sorted({r["lane"] for r in rows}):
        group = [row for row in rows if row["lane"] == lane]
        counts[lane] = dict(assignments=len(group), maximum_attempts=sum(r["attempts"] for r in group),
                            maximum_checks=sum(r["checks"] for r in group))
    return dict(registration=load(job / "registration.json")["plan"], lanes=counts,
                assignments=len(rows), maximum_attempts=sum(r["attempts"] for r in rows), live_calls=0)


def all_rows(job):
    # Keep the initial registration immutable. Include separately pinned follow-ups.
    rows = list(series.registered(job))
    for folder in sorted((job / "additions").iterdir()):
        check(folder.is_dir() and not folder.is_symlink(), "invalid addition")
        rows.extend(series.registered(folder))
    ids = set()
    for row in rows:
        name = budget.identifier(row["id"])
        check(name not in ids and row["lane"] in budget.LANES and type(row["attempts"]) is int
              and 1 <= row["attempts"] <= 3600, "duplicate or invalid row")
        ids.add(name)
    return rows


def reconcile(rows, ledger, outcomes):
    registered = {r["id"]: r for r in rows}
    claims = {r["task"]: r for r in ledger["tasks"]}
    check(len(claims) == len(ledger["tasks"]) and set(outcomes) == set(claims),
          "represent every claim exactly once, including unfinished work")
    debits = ledger["debits"]
    counts = Counter(d["task"] for d in debits)
    check(0 <= ledger["charged"] == len(debits) == len({d["attempt"] for d in debits})
          <= ledger["attempts"] <= 3600 and counts.keys() <= claims.keys(), "unreconciled debits")
    for task, claim in claims.items():
        row = registered.get(task)
        check(row and row["lane"] == claim["lane"] and row["attempts"] == claim["cap"]
              and counts[task] <= claim["cap"], "unregistered or mismatched claim")
        if outcomes[task].get("status") == "submitted":
            check(claim["disposition"] == "delivered" and
                  any(d["task"] == task and d["outcome"] == "returned" for d in debits),
                  "submission missing a returned attempt")
    return list(claims)


def pack(job, archive):
    """Never read private lab logs or the live ledger. Work on reviewed UTF-8 staging only."""
    summary(job)
    rows = all_rows(job)
    staged = job / "export"
    required = ["REPORT.md", "LEDGER.md", "outcomes.json", "results/budget.json",
                "results/CHECKPOINT.json", "controls/access.json", "controls/versions.json"]
    check(all((staged / p).is_file() for p in required), "missing checkpoint, access, versions or budget")
    ledger = load(staged / "results/budget.json")
    claims = reconcile(rows, ledger, load(staged / "outcomes.json"))
    with tempfile.TemporaryDirectory(dir=job) as root:
        tmp = Path(root)
        (tmp / "export").mkdir()
        (tmp / "started").mkdir()
        for task in claims:
            (tmp / "started" / task).mkdir()
        for name, path in series.files(staged):
            data = path.read_bytes()
            guard.validate_text(name)
            if data.strip():
                guard.validate_text(data.decode())
            dest = tmp / "export" / name
            dest.parent.mkdir(exist_ok=True, parents=True)
            dest.write_bytes(data)
        # Archive the original and supplemental plans as well as the merged schedule.
        for folder in [job, *sorted((job / "additions").iterdir())]:
            name = "initial" if folder == job else budget.identifier(folder.name)
            dest = tmp / "export/results/registrations" / name
            dest.mkdir(parents=True)
            for key in ("plan.json", "registration.json"):
                data = (folder / key).read_bytes()
                guard.validate_text(data.decode())
                (dest / key).write_bytes(data)
        series.write(tmp / "plan.json", dict(model=guard.MODEL, reasoning="low", rows=rows))
        series.write(tmp / "registration.json", {"plan": series.sha((tmp / "plan.json").read_bytes())})
        return series.publish(tmp, archive, edition="kiln-03")


def reuse(archive, digest, dest):
    check(series.sha(archive.read_bytes()) == digest, "unrecognized archive")
    series.extract(archive, dest)
    series.verify(dest / "kiln-02")
    return dict(internal_checksums="verified", execute=False)


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    old = sub.add_parser("reuse")
    old.add_argument("archive", type=Path)
    old.add_argument("digest")
    old.add_argument("dest", type=Path)
    for action in ("prepare", "status", "pack"):
        cmd = sub.add_parser(action)
        cmd.add_argument("job", type=Path)
        if action == "prepare":
            cmd.add_argument("skills", type=Path)
        if action == "pack":
            cmd.add_argument("archive", type=Path)
            cmd.add_argument("--screened", required=True, action="store_true")
    args = parser.parse_args()
    if args.action == "reuse":
        result = reuse(args.archive, args.digest, args.dest)
    elif args.action == "prepare":
        result = prepare(args.job, args.skills.resolve())
    elif args.action == "status":
        result = summary(args.job)
    else:
        result = pack(args.job, args.archive)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
