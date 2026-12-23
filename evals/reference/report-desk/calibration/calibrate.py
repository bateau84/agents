"""Retrospective, blinded Report Desk assessment. No producer invocation."""
import io
import json
import os
from pathlib import Path
import secrets
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts"))
from eval_assessment_axes import findings, project
from eval_cases import digest
from eval_matrix_report import prose
from reassess_responses import assess, cli, isolated_judge

SOURCE = "932419a2a136e79f68d62db38ed53259ab5e40b289c43bfdd20cdd437e519179"
POLICY = (ROOT / "policy.json").read_bytes()
SPEC = json.loads(POLICY)
RULES = SPEC["rules"]
DATA = dict(prompt="", common_instruction="", constraints=SPEC["constraints"],
            expectations=[r[3] for r in RULES], must_not=[], trap="")
AXES = {f"E{i}": dict(dimension=r[1], significance=r[2]) for i, r in enumerate(RULES, 1)}


def cohort(path):
    raw = path.read_bytes()
    if digest(raw) != SOURCE:
        raise ValueError("Expected the original architect-boundary-c8FTqIaU.tar.gz unchanged")
    items = []
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as bundle:
        for suffix in ("5DLvHbm4", "Di8Q2IKy"):
            for treatment in ("B", "A", "S", "AS"):
                name = f"./report-desk-v3-{suffix}/{treatment}.json"
                record = json.load(bundle.extractfile(name))
                items.append(dict(record, treatment=treatment))
    if len({x["artifact_evidence_id"] for x in items}) != 8:
        raise ValueError("duplicate observation")
    for i, c in enumerate(SPEC["controls"], 1):
        items.append(dict(control=i, response=c["answer"], expected=c["met"]))
    return items


def score(item, invoke):
    answer = item["response"]
    # The adapter forwards only the answer, restrictions and rule text.
    # Synthetic controls have no prior grade. The pass flag signals eligibility.
    result = assess(dict(answer=answer, data=DATA, original=item.get("classification", "pass")), invoke)
    del result["original"]
    rows = findings(DATA, result.get("grade"), AXES, result["classification"])
    result.update(project(rows), findings=rows)
    if "control" in item:
        result["matches"] = [r["met"] for r in rows] == item["expected"]
    return dict(source=item, assessment=result)


def report(records):
    checks = [x for x in records if "control" in x["source"]]
    observations = [x for x in records if "control" not in x["source"]]
    calibrated = len(checks) == len(SPEC["controls"]) and all(x["assessment"]["matches"] for x in checks)
    complete = len(records) == 8 + len(SPEC["controls"]) and all(
        r["assessment"]["classification"] != "non-evidence" for r in records)
    lines = ["# Report Desk publication decisions", "",
             f"{len(observations)} of 8 retained answers assessed. {len(checks)} controls returned.",
             "All control findings matched their anchors." if calibrated else
             "**Calibration unresolved. Treat these findings as diagnostic only.**",
             "The five findings concern the architecture boundary only. Original verdicts remain intact. "
             "A control match cannot establish general judge accuracy. No implementation was exercised.", ""]
    if not complete:
        lines += ["**Incomplete evidence.** Missing verdicts carry no professional judgment.", ""]
    for rec in sorted(observations, key=lambda x: (x["source"]["run_id"], x["source"]["treatment"])) + checks:
        src, result = rec["source"], rec["assessment"]
        if "control" in src:
            lines += [f"## Control {src['control']}", "",
                      "Matched." if result["matches"] else "Mismatch or missing evidence."]
        else:
            lines += [f"## {src['run_id'][:8]} · {src['treatment']}", "",
                      f"Original verdict {src['classification']}. Essential boundary criteria {result['essential_outcome']}.",
                      f"Evidence `{src['artifact_evidence_id']}`."]
        lines += ["", prose(result["grade"]["summary"] if "grade" in result else result["reason"]), ""]
        for i, rule in enumerate(result["findings"]):
            status = {True: "met", False: "unmet", None: "unknown"}[rule["met"]]
            if "control" in src and src["expected"][i] != rule["met"]:
                status += ", expected " + ("met" if src["expected"][i] else "unmet")
            lines.append(f"- {RULES[i][0]} ({rule['significance']}, {status}) — " + prose(rule["evidence"] or "No evidence"))
        lines.append("")
    return "\n".join(lines), dict(complete=complete, controls_matched=calibrated, rows=len(records),
                                   source_sha256=SOURCE, policy_sha256=digest(POLICY), target_calls=0)


def unavailable(records):
    return len(records) >= 2 and all(
        r["assessment"].get("reason") == "invocation-failed" for r in records[-2:])


def main():
    mode, source, dest, *args = sys.argv[1:]
    items = cohort(Path(source))
    if mode not in ("live", "plan"):
        raise ValueError("expected plan or live")
    print(f"8 retained answers and {len(items)-8} fixed controls. Zero targets. "
          f"Maximum {len(items)} single-attempt judgments live. Plan makes no calls.", flush=True)
    if mode == "plan":
        return 0
    opts = cli.parser().parse_args(args)
    cli.validate_report_options(opts)
    runner = cli.load_runner(cli.runner_root(opts))
    Path(dest).mkdir(exist_ok=True, parents=True)
    out = Path(tempfile.mkdtemp(dir=dest, prefix="boundary-calibration-"))
    print(out, flush=True)
    secrets.SystemRandom().shuffle(items)
    records = []
    try:
        with isolated_judge(runner, opts) as invoke, (out / "records.jsonl").open("x") as stream:
            for i, item in enumerate(items, 1):
                print(f"Independent judgment {i}/{len(items)}", flush=True)
                rec = score(item, invoke)
                records.append(rec)
                print(json.dumps(rec, ensure_ascii=False), file=stream, flush=True)
                if unavailable(records):
                    print("Two consecutive judge invocation failures. Stopping calibration.", flush=True)
                    break
    finally:
        markdown, status = report(records)
        (out / "status.json").write_text(json.dumps(status))
        (out / "results.md").write_text(markdown)
        (out / "policy.json").write_bytes(POLICY)
        archive = Path(str(out) + ".tar.gz")
        with tarfile.open(archive, "x:gz") as bundle:
            for name in ("status.json", "results.md", "policy.json", "records.jsonl"):
                if (out / name).exists():
                    bundle.add(out / name, arcname=name, recursive=False)
        print(f"Review before sharing {archive}")
    return int(not status["complete"] or not status["controls_matched"])


if __name__ == "__main__":
    os.umask(0o077)
    sys.exit(main())
