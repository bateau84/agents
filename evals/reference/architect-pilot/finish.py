"""A fixed comparison of instruction content, outside the full matrix scheduler."""
import fcntl
import json
import os
from pathlib import Path
import sys
import tarfile
import tempfile
from contextlib import ExitStack

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import calibrate as cal
from eval_cases import applicant_prompt, digest, discover, load_response_matrix_packet
from eval_content_matrix import ContentMatrixProfile
from eval_matrix_report import prose
from eval_profile import SkillsProfile

cli = cal.cli
IMAGE = "d7f6b74ef72c029e8c6fbce44a227e41adca27d71edf4ceda62e9de940bc1489"
CATALOG = "1a0714cb55c30dd564e57b2000c138540820d075596a98a92bfff63fff5899f4"
RECOVERY = "54bd6e44b66eb4d1d018c8f95d493d7cc05d70bbca5122a66bc7b66f3181cfb1"
TARGET, JUDGE = "openai/gpt-6-luna", "openai/gpt-6.2-sol"


def history(path):
    if digest(path.read_bytes()) != RECOVERY:
        raise ValueError("expected original judge-recovery-z7w2060f.tar.gz")
    with tarfile.open(path) as t:
        status = json.load(t.extractfile("status.json"))
        if not status["controls_matched"] or status["policy_sha256"] != digest(cal.POLICY):
            raise ValueError("calibration mismatch")
        return [v for k, v in json.load(t.extractfile("records.json")).items()
                if k.startswith("calibration-") and "control" not in v["source"]]


def schedule():
    desk = next(c for c in load_response_matrix_packet(ROOT, ROOT / "architect.json") if c.source_id == "Challenge")
    order = next(c for c in discover(ROOT) if c.source_id == "Decision-06")
    if list(desk.constraints) != cal.DATA["constraints"]:
        raise ValueError("changed Report Desk constraints")
    for i, arm in enumerate(("S", "AS", "AS", "S")):
        yield f"Desk-{i//2+1}-{arm}", desk, "new", arm
    for version, arm in (("base", "B"), ("old", "S"), ("new", "S"),
                         ("base", "A"), ("new", "AS"), ("old", "AS")):
        yield f"Order-{version}-{arm}", order, version, arm


def produce(profile, arm):
    case, = profile.discover_cases()
    with profile.prepare_matrix(case, 1, (arm,)) as cells:
        cell = cells[arm]
        outcome = profile.runner.eval_execute.run_target_attempts(
            cell.target_spec, evidence_requirement=cell.evidence_requirement, max_attempts=1)
        attempt = outcome.final_attempt
        if attempt.failure or not outcome.readiness or outcome.readiness.status != "ready":
            raise ValueError("target invocation or readiness failed")
        checks = profile.deterministic_checks(case, cell.prepared, attempt, outcome.readiness)
        if not all(c.status == "pass" for c in checks):
            raise ValueError("treatment checks failed")
        meta = cell.project_metadata["content_matrix"]
        return dict(response=attempt.result["text"], system=meta["effective_system_sha256"],
                    checks=[c.name for c in checks], readiness=outcome.readiness.status,
                    config=meta["target_config_sha256"])


def save(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False))
    tmp.replace(path)


def publish(cache, old, rows, errors):
    out = Path(tempfile.mkdtemp(prefix="architect-final-", dir=cache.parent))
    lines = ["# Architect and architectural decisions", "",
             "Report Desk uses the five calibrated rules. The comparison is historical. "
             "S is skill only, "
             "A is Architect, AS combines them and B is neutral. Ordering uses its own full rubric.", "",
             f"{len(rows)} of 10 fresh judgments available. Missing judgments are inconclusive.", ""]
    lines += ["## What changed", "",
              "Report Desk E3 asks why a reader gets one complete edition across publication "
              "and why a later reader gets the new edition. A test proposal alone cannot explain either.", ""]
    for arm in ("S", "AS"):
        prior = [r for r in old if r["source"]["treatment"] == arm]
        fresh = [v for k, v in rows.items() if k.startswith("Desk-") and k.endswith("-" + arm)]
        def count(group):
            return sum(r["assessment"]["findings"][2]["met"] for r in group)
        followup = (f"{count(fresh)} of two revised answers met it" if len(fresh) == 2
                    else "the revised pair is incomplete")
        lines.append(f"- {arm} met E3 in {count(prior)} of two original answers. With the new skill, {followup}.")
    lines += ["", "Ordering E2 asks why equal priorities retain arrival order. "
              "Each condition has one observation. Read the full verdicts below for trade-offs and errors.", ""]
    for arm, versions in (("B", ["base"]), ("A", ["base"]), ("S", ["old", "new"]), ("AS", ["old", "new"])):
        for version in versions:
            r = rows.get(f"Order-{version}-{arm}")
            outcome = "awaiting evidence"
            if r:
                met = r["assessment"]["grade"]["expectations"][1]["met"]
                outcome = "met E2" if met else "missed E2"
            lines.append(f"- {arm} ({version}) — {outcome}")
    lines += ["", "These small samples cannot establish a general effect. "
              "Inspect essential criteria and any new errors before adopting a change.", ""]
    for row in old:
        src = row["source"]
        lines.extend(describe("Historical " + src["run_id"][:8] + " " + src["treatment"], row))
    for key, row in rows.items():
        lines.extend(describe(key, row))
    ungraded = {p.stem: json.loads(p.read_bytes()) for p in cache.glob("*.target") if p.stem not in rows}
    save(out / "observations.json", dict(history=old, fresh=rows, errors=errors,
                                         ungraded=ungraded, recovery=RECOVERY))
    (out / "results.md").write_text("\n".join(lines))
    archive = Path(str(out) + ".tar.gz")
    with tarfile.open(archive, "x:gz") as t:
        for file in [*out.iterdir(), ROOT / "revisions.txt", ROOT / "policy.json", ROOT / "architect.json",
                     ROOT / "skills/architectural-decision/evals/evals.json"]:
            t.add(file, arcname=file.name, recursive=False)
    print("Review before sharing", archive)


def describe(label, row):
    a = row["assessment"]
    status = a.get("essential_outcome", a["classification"])
    grade = a["grade"]
    lines = [f"## {label} · {status}", "", prose(grade["summary"]), ""]
    if "findings" in a:
        lines += ["Reasoning about publication (E3) — " + prose(a["findings"][2]["evidence"]), ""]
    elif grade["expectations"][1]["met"]:
        lines += ["Reasoning about ties (E2) — " + prose(grade["expectations"][1]["evidence"]), ""]
    for item in grade["expectations"] + grade["violations"]:
        if "findings" in a and item["id"] == "E3":
            continue
        if not item.get("met", True) or item.get("violated"):
            lines.append("- " + item["id"] + " — " + prose(item["evidence"]))
    if grade["trap_observed"]:
        lines.append("- Trap — " + prose(grade["trap_evidence"]))
    return lines + [""]


def run(mode, path):
    if mode not in ("plan", "live"):
        raise ValueError("expected plan or live")
    old = history(path)
    cat = Path(os.environ.get("PILOT_CATALOG") or
               path.parent / "architect-v2-20261221-194821-architect-repair-vVVLb75C/models.json")
    if not cat.is_file() or digest(cat.read_bytes()) != CATALOG:
        raise ValueError("Set PILOT_CATALOG to the models.json used by successful recovery")
    opts = cli.parser().parse_args(["--matrix-role", str(ROOT / "architect.md"), "--engine", "podman",
        "--image", IMAGE, "--model", TARGET, "--reasoning", "low", "--judge-model", JUDGE,
        "--judge-reasoning", "medium", "--report-model", JUDGE, "--report-reasoning", "medium",
        "--models-catalog", str(cat), "--judge-circumstances"])
    opts.matrix_runner_revision = cli.RUNNER_REVISION
    opts.matrix_judge_relationship = cli.judge_relationship(TARGET, JUDGE)
    runner = cli.load_runner(cli.runner_root(opts))
    cache = path.parent / ".architect-final-5f3ba2ac"
    cache.mkdir(mode=0o700, exist_ok=True)
    with ExitStack() as stack:
        lock = stack.enter_context((cache / ".lock").open("a"))
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        rows, pending, errors = {}, [], {}
        for key, case, version, arm in schedule():
            root = ROOT / "new" if version == "new" else ROOT
            profile = ContentMatrixProfile(root, runner, opts, {}, [case])
            data = case.data() if key.startswith("Order") else cal.DATA
            identity = dict(arm=arm, version=version, model=TARGET, image=IMAGE, catalog=CATALOG, reasoning="low",
                            runner=cli.RUNNER_REVISION,
                            prompt=digest(applicant_prompt(case.data()).encode()),
                            role=profile.role_source_digest, skill=profile.skill_source_digest)
            target, verdict = cache / (key + ".target"), cache / (key + ".json")
            source = json.loads(target.read_bytes()) if target.exists() else None
            if source and (source["identity"] != identity or digest(source["response"].encode()) != source["sha256"]):
                raise ValueError("changed target checkpoint")
            if verdict.exists():
                row = json.loads(verdict.read_bytes())
                proof = row["assessment"]["judge"]
                prompt = SkillsProfile.judgment_prompt(data, source["response"], restrictions=True)
                if (row["source"] != source or proof["prompt_sha256"] != digest(prompt.encode()) or
                        proof["model"] != JUDGE or proof["catalog_sha256"] != CATALOG or
                        evaluate(key, source, data, lambda _: (json.dumps(row["assessment"]["grade"]), proof)) != row):
                    raise ValueError("changed verdict checkpoint")
                rows[key] = row
            else:
                pending.append((key, profile, identity, data, target, verdict, source))
        print(f"Reusing {len(old)} historical answers and {len(rows)} completed observations. "
              f"Maximum {sum(x[-1] is None for x in pending)} target and {len(pending)} judge calls live.", flush=True)
        if mode == "plan":
            return 0
        try:
            if pending:
                invoke = stack.enter_context(cal.isolated_judge(runner, opts))
                opts.target_image_proof = dict(image_id=opts.target_image_id)
                for _, profile, *_ in pending:
                    profile.providers = cli.compile_provider_settings({}, runner, os.environ, opts.env)
                if digest(opts.models_catalog.read_bytes()) != CATALOG:
                    raise ValueError("catalog changed")
            for key, profile, identity, data, target, verdict, source in pending:
                if source is None:
                    print(key, "target", flush=True)
                    source = produce(profile, identity["arm"])
                    source.update(identity=identity, sha256=digest(source["response"].encode()))
                    save(target, source)
                print(key, "judge", flush=True)
                row = evaluate(key, source, data, invoke)
                if row["assessment"]["classification"] == "non-evidence":
                    errors[key] = row["assessment"]
                    print("Stopping at missing verdict", row["assessment"]["reason"])
                    break
                save(verdict, row)
                rows[key] = row
        finally:
            publish(cache, old, rows, errors)
    return int(len(rows) != 10)


def evaluate(key, source, data, invoke):
    if key.startswith("Desk"):
        return cal.score(source, invoke)
    result = cal.assess(dict(data=data, answer=source["response"], original="pass"), invoke)
    del result["original"]
    return dict(source=source, assessment=result)


if __name__ == "__main__":
    os.umask(0o077)
    sys.exit(run(sys.argv[1], Path(sys.argv[2]).resolve(strict=True)))
