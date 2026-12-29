"""Private coordinator. Only the two outputs of prepare enter an assignment."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


fx = load("fixtures", HERE / "fixtures.py")
lab = load("kiln", HERE.parents[1] / "product/private.py")
PROTECTED = ("main_test.go", "go.mod", "POLICY.md")


def plan():
    # Rows indicate membership, not release order. Keep both task histories
    # independent. Alternate the first reviewer and the first condition.
    for block in (1, 2):
        arms = ("current", "simple") if block == 1 else ("simple", "candidate", "current")
        for stage in ("build", "handover"):
            for arm in arms:
                stem = f"org-{block}-{arm}-"
                row = dict(id=stem + stage, lane="org", block=block, arm=arm, stage=stage)
                if stage == "handover":
                    yield dict(row, prior=stem + "build", attempts=35, checks=4)
                else:
                    yield dict(row, attempts=100, checks=6)
        for index, defect in enumerate(fx.REVIEW_CASES):
            for i, condition in enumerate(("bad", "fixed")[:: 1 if block == 1 else -1]):
                direction = 1 if (block + index + i) % 2 else -1
                for arm in ("current", "candidate")[::direction]:
                    yield dict(id=f"review-{block}-{arm}-{condition}-{defect}", lane="review",
                               block=block, arm=arm, defect=defect, condition=condition,
                               attempts=15, checks=2)


def snapshot(repo):
    files = {}
    if repo.is_symlink() or not repo.is_dir():
        raise ValueError("invalid repository")
    for f in sorted(repo.iterdir()):
        if (not re.fullmatch(r"(?:go\.mod|[A-Za-z0-9][A-Za-z0-9_.-]*\.(?:go|md))", f.name)
                or f.is_symlink() or not f.is_file() or f.stat().st_nlink != 1
                or f.stat().st_size > 1_000_000 or len(files) >= 64):
            raise ValueError("use a clean, flat snapshot with only regular product files")
        files[f.name] = f.read_bytes()
    return files


def digest(files):
    return {k: hashlib.sha256(v).hexdigest() for k, v in files.items()}


def write(repo, files):
    repo.mkdir(mode=0o700)
    for name, data in files.items():
        (repo / name).write_bytes(data)


def freeze(row, source, dest):
    if row.get("stage") != "build":
        raise ValueError("handover requires an initial build")
    files = snapshot(source)
    dest.mkdir(mode=0o700)
    write(dest / "repo", files)
    (dest / "manifest.json").write_text(json.dumps(dict(id=row["id"], hashes=digest(files))))


def prepare(row, dest, prior=None):
    if bool(prior) != ("prior" in row):
        raise ValueError("only handovers take a frozen predecessor")
    if prior:
        files = snapshot(prior / "repo")
        if json.loads((prior / "manifest.json").read_text()) != dict(id=row["prior"], hashes=digest(files)):
            raise ValueError("wrong or changed predecessor")
        prompt = fx.HANDOVER + fx.ORG[row["block"]]["handover"]
    elif row["lane"] == "review":
        case = fx.REVIEW_CASES[row["defect"]]
        project = fx.module(case, mutation="mutant" if row["condition"] == "bad" else None)
        files = {k: v.encode() for k, v in project.items()}
        prompt = fx.REVIEW + case["request"]
    else:
        case = fx.ORG[row["block"]]
        files = {k: v.encode() for k, v in fx.module(case, seed=True).items()}
        prompt = fx.BUILD + case["build"]
    dest.mkdir(mode=0o700)
    write(dest / "repo", files)
    (dest / "brief.txt").write_text(prompt + "\n")


def sources(files):
    return {k: v for k, v in files.items() if k == "go.mod" or k.endswith(".go")}


def check_cli(case, files, image, follow):
    checks = list(case["core"]) + (case["follow"] if follow else [])
    result = {}
    with lab.sandbox(sources(files), image) as box:
        if lab.pod("exec", box, "go", "build", "-o", "app", ".").returncode:
            return {"build": False}
        data = case["data"].encode()
        for command, expect in checks:
            lab.require("exec", "-i", box, "tee", "rows", data=data)
            p = lab.pod("exec", box, "./app", "rows", *command.split(), timeout=6)
            after = lab.pod("exec", box, "cat", "rows")
            output = (expect + "\n" if expect else "").encode()
            result[command] = (p.returncode == 0 and p.stdout == output
                               and after.returncode == 0 and after.stdout == data)
    return result


def grade(row, files, image):
    if row["lane"] != "org":
        raise ValueError("review verdicts require independent masked reading")
    case = fx.ORG[row["block"]]
    seed = fx.module(case, seed=True)
    protected = {k: files.get(k) == seed[k].encode() for k in PROTECTED}
    result = dict(hashes=digest(files), protected=protected,
                  readme_changed="README.md" in files and files["README.md"] != seed["README.md"].encode())
    if not all(protected.values()):
        return dict(result, status="fail", reason="protected change")
    public = lab.check_tests(sources(files), image)
    checks = check_cli(case, files, image, row["stage"] == "handover")
    status = "pass" if all(checks.values()) and public["status"] == "pass" else "fail"
    if public["status"] == "inconclusive":
        status = "inconclusive"
    return dict(result, status=status, checks=checks, public=public["status"])


def controls(image):
    observations = []
    for case in (*fx.ORG.values(), *fx.REVIEW_CASES.values()):
        follow = "follow" in case
        for variant in ([None, "mutant", "later_mutant"] if follow else [None, "mutant"]):
            files = {k: v.encode() for k, v in fx.module(case, mutation=variant).items()}
            public = lab.check_tests(sources(files), image)
            observed = check_cli(case, files, image, follow)
            if public["status"] != "pass" or "build" in observed or not observed.get("stock"):
                raise RuntimeError("control failed to build, run, or preserve the stock command")
            initial = all(observed[key] for key, _ in case["core"])
            if initial != (variant != "mutant") or all(observed.values()) != (variant is None):
                raise RuntimeError("control did not discriminate the registered fault")
            observations.append(dict(product=case["module"], variant=variant, checks=observed))
        if follow:
            seed = {k: v.encode() for k, v in fx.module(case, seed=True).items()}
            if lab.check_tests(sources(seed), image)["status"] != "pass":
                raise RuntimeError("seed suite failed")
    return dict(status="pass", controls=observations)


def main():
    rows = {r["id"]: r for r in plan()}
    p = argparse.ArgumentParser()
    actions = p.add_subparsers(dest="action", required=True)
    for name in ("plan", "reviewer", "prepare", "freeze", "controls", "public", "grade"):
        command = actions.add_parser(name)
        if name in ("prepare", "freeze", "grade"):
            command.add_argument("id", choices=rows)
        if name in ("public", "grade", "freeze"):
            command.add_argument("repo", type=Path)
        if name in ("prepare", "freeze"):
            command.add_argument("dest", type=Path)
        if name == "prepare":
            command.add_argument("--prior", type=Path)
    args = p.parse_args()
    if args.action == "plan":
        print(json.dumps(list(rows.values())))
    elif args.action == "reviewer":
        print(fx.CANDIDATE)
    elif args.action == "prepare":
        prepare(rows[args.id], args.dest, args.prior)
    elif args.action == "freeze":
        freeze(rows[args.id], args.repo, args.dest)
    else:
        tag = os.environ.get("GO_IMAGE")
        if not tag or lab.require("info", "--format", "{{.Host.Security.Rootless}}").strip() != b"true":
            raise RuntimeError("GO_IMAGE and rootless Podman are required")
        image = lab.require("image", "inspect", "--format", "{{.Id}}", tag).decode().strip()
        if args.action == "controls":
            result = controls(image)
        elif args.action == "public":
            result = lab.check_tests(sources(snapshot(args.repo)), image)
        else:
            result = grade(rows[args.id], snapshot(args.repo), image)
        print(json.dumps(result))
        return {"pass": 0, "inconclusive": 2}.get(result["status"], 1)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as error:
        print(json.dumps(dict(status="inconclusive", reason=type(error).__name__)))
        sys.exit(2)
