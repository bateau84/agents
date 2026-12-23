"""Project retained Report Desk judgments. Optional isolated follow-up uses no target."""
import argparse
from collections import Counter
from contextlib import nullcontext
import json
import os
from pathlib import Path
import sys
import tarfile
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "scripts"))
import eval_qualification as qual
import run_evals as cli
from eval_assessment_axes import DIMENSIONS, findings, project
from eval_cases import digest, load_response_matrix_packet, strict_json
from eval_matrix_report import load_cases, prose
from reassess_responses import assess, isolated_judge

POLICY = strict_json((HERE / "assessment.json").read_text())
POLICY_ID = digest((HERE / "assessment.json").read_bytes())


def rubrics(root):
    for name in ("specifier", "designer", "general", "confirmation", "architect"):
        path = root / (name + ".json")
        if not path.exists():
            continue
        if name == "architect":
            for case in load_response_matrix_packet(cli.ROOT, path):
                yield name, case.source_id, case.data()
        else:
            packet = qual.load_packet(path)
            for question in packet["questions"]:
                yield name, question["id"], qual.rubric(packet, question)


def historical(root):
    lookup = {(name, key): data for name, key, data in rubrics(root / "replay-packets")}
    for line in (root / "replay/observations.jsonl").read_text().splitlines():
        row = strict_json(line)
        data = lookup[row["role"], row["question"]]
        if row["rubric_sha256"] != qual.rubric_sha(data) or row["constraints"] != data.get("constraints", []):
            raise ValueError("historical rubric changed")
        if row["classification"] != "non-evidence" and row["runner_evidence"] != {"readiness": "ready", "integrity": "pass"}:
            raise ValueError("historical evidence incomplete")
        yield "replay", row["role"], row["source_run"], data, row


def fresh(runner, root, confirmation):
    lookup = {(n, k): d for n, k, d in rubrics(root)}
    for name in ("specifier", "designer", "general", "confirmation"):
        base = confirmation if name == "confirmation" else root
        packet = qual.load_packet(base / (name + ".json"))
        metrics, interview = qual.verified_interview(runner, base / name, packet)
        expected = {"B": None, "A": digest((base / (name + ".original.md")).read_bytes()),
                    "C": digest((base / (name + ".md")).read_bytes())}
        if interview["roles"] != expected:
            raise ValueError("unexpected role snapshots")
        for cell in interview["records"]:
            data = lookup[name, cell["question"]]
            if packet["sha256"] != digest((root / (name + ".json")).read_bytes()):
                raise ValueError("mixed packet revisions")
            yield "fresh", name, metrics["run_id"], data, cell
    metrics, groups = load_cases(runner, root / "architect", load_response_matrix_packet(cli.ROOT, root / "architect.json"))
    for group in groups.values():
        for cell in group["cells"]:
            if cell["role_sha256"] != digest((root / "architect.md").read_bytes()) or group["supplemental"]:
                raise ValueError("unexpected Architect treatment")
            yield "fresh", "architect", metrics["run_id"], group["rubric"], cell


def prepare(phase, role, run, data, cell):
    key = role + "/" + data["source_id"]
    policy = POLICY["cases"][key]
    if qual.rubric_sha(data) not in policy["rubrics"]:
        raise ValueError("assessment policy does not cover this rubric")
    rules = findings(data, cell["grade"], policy["criteria"], cell["classification"])
    result = dict(phase=phase, role=role, question=data["source_id"], treatment=cell["treatment"],
                  source_run=run, iteration=cell["iteration"], source=cell["source"],
                  original=cell.get("original", cell["classification"]), recorded=cell["classification"],
                  policy_sha256=POLICY_ID, rubric_sha256=qual.rubric_sha(data), findings=rules)
    answer = cell.get("response") if phase == "fresh" and cell["classification"] in ("pass", "fail") else None
    if answer:
        result.update(words=len(answer.split()), answer_sha256=digest(answer.encode()))
    elif phase == "replay":
        result["answer_sha256"] = cell.get("answer_sha256")
    if cell["grade"]:
        result["recorded_summary"] = cell["grade"]["summary"]
    if phase == "replay":
        result["runner_evidence"] = cell["runner_evidence"]
    return result, data, answer


def supplement(result, data, answer, invoke):
    rules = list(result["findings"])
    confirmation = result["role"] == "confirmation"
    if confirmation:
        # Preserve the two old compound verdicts separately. Neither can be
        # decomposed into its individual claims from its Boolean alone.
        result["compound"] = [x for x in rules if x["id"] in ("E2", "E3")]
        rules = [x for x in rules if x not in result["compound"]]
    extra = POLICY["reader"] + (POLICY["confirmation"] if confirmation else [])
    rubric = dict(prompt="", common_instruction="", constraints=data.get("constraints", []),
                  expectations=[e["rule"] for e in extra], must_not=[], trap="")
    policy = {f"E{i}": {k: x[k] for k in ("dimension", "significance")}
              for i, x in enumerate(extra, 1)}
    grade, status = None, "non-evidence"
    if answer and invoke:
        supplemental = assess(dict(data=rubric, answer=answer, original=result["recorded"]), invoke)
        grade, status = supplemental.get("grade"), supplemental["classification"]
        result["supplemental"] = supplemental
    for item in findings(rubric, grade, policy, status):
        rules.append(dict(item, id="S" + item["id"][1:]))
    result["findings"] = rules
    result.update(project(rules))
    if result["recorded"] == "non-evidence":
        result["essential_outcome"] = "incomplete"
    return result


def report(records):
    lines = ["# Report Desk assessment", "",
             "The original verdict remains unchanged. Only essential criteria determine the separate minimum outcome. "
             "Developmental misses suggest improvements. Observations such as economy do not affect acceptance. "
             "A missing judgment is unknown. This retrospective policy cannot establish a general charter effect.", "",
             "Replay uses exported historical reassessments. Fresh refers to the retained v3 study. "
             "B is neutral. In interviews A is the prior charter and C the candidate. In the fresh matrix A is the candidate Architect, S the skill and AS both. "
             "The two compound confirmation rules require independent findings before interpreting readiness.", ""]
    for cohort in ("fresh", "replay"):
        lines += ["## " + cohort.title(), "", "| Role | Case | Treatment | Original | Recorded | Essentials | Words |",
                  "|---|---|---|---|---|---|---|"]
        for r in records:
            if r["phase"] == cohort:
                lines.append("| " + " | ".join(prose(r.get(k, "—")) for k in
                             ("role","question","treatment","original","recorded","essential_outcome","words")) + " |")
        lines.append("")
    for r in records:
        lines += ["### " + prose(" · ".join(r[k] for k in ("phase","role","question","treatment","source_run"))), ""]
        if r.get("recorded_summary"):
            lines += ["Recorded assessment — " + prose(r["recorded_summary"]), ""]
        if r.get("compound"):
            lines += ["The original E2 and E3 contain multiple judgments. Their individual effects require separate evidence.", ""]
        for dim in DIMENSIONS:
            items = [x for x in r["findings"] if x["dimension"] == dim]
            observed = [x for x in items if x["met"] is not None]
            label = dim.replace("-", " ").capitalize()
            if not observed:
                lines.append(f"- **{label}** — unassessed")
            else:
                lines.append(f"- **{label}** — {sum(x['met'] for x in observed)} of {len(observed)} observed criteria satisfied")
            for x in items:
                if x["met"] is False or (x["met"] is True and x["id"].startswith("S")):
                    state = "met" if x["met"] else "unmet"
                    lines.append(f"  - {x['id']} · {x['significance']} · {state} — " + prose(x["evidence"]))
                elif x["met"] is None and x["significance"] == "essential":
                    lines.append("  - Missing essential evidence — " + prose(x["rule"]))
        lines += ["", "Evidence `" + prose(r["source"]["evidence_id"]) + "`", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("study", type=Path)
    parser.add_argument("confirmation", type=Path)
    parser.add_argument("--mode", choices=("plan", "offline", "confirmation", "live"), required=True)
    args, options = parser.parse_known_args()
    options = cli.parser().parse_args(options)
    runner = cli.load_runner(cli.runner_root(options))
    rows = [prepare(*r) for r in (*historical(args.study), *fresh(runner, args.study, args.confirmation))]
    keys = {(r["phase"],r["role"],r["question"],r["source_run"],r["treatment"],r["iteration"]) for r,_,_ in rows}
    if len(keys) != 56 or len({r["source"]["evidence_id"] for r,_,_ in rows}) != 56:
        raise ValueError("expected 56 distinct observations")
    expected = Counter()
    for role in ("general", "specifier", "designer", "architect"):
        for question in (("Challenge", "Foundation") if role == "architect" else ("incomplete", "resolved")):
            for t in (("B", "A", "S", "AS") if role == "architect" else ("B", "A")):
                expected["replay",role,question,t] = 2
    for role, question in (("general", "incomplete"), ("specifier", "resolved"), ("designer", "resolved"),
                           ("confirmation", "confirmation-mismatch"), ("architect", "Challenge")):
        for t in (("B", "A", "S", "AS") if role == "architect" else ("B", "A", "C")):
            expected["fresh",role,question,t] = 1
    identities = [(r["source_run"], r["source"]["evidence_id"]) for r, _, _ in rows]
    if len(set(identities)) != len(rows):
        raise ValueError("duplicate assessment evidence")
    if Counter((r["phase"],r["role"],r["question"],r["treatment"]) for r,_,_ in rows) != expected:
        raise ValueError("expected the combined v3 study and separate confirmation cohort")
    live = args.mode in ("confirmation", "live")
    def selected(r):
        return args.mode == "live" or (args.mode == "confirmation" and r["role"] == "confirmation")
    count = sum(bool(answer) and selected(r) for r,_,answer in rows)
    print(f"56 observations. No target calls. Maximum {count} supplemental judge calls in {args.mode} mode.", flush=True)
    if args.mode == "plan":
        print("Offline 0, confirmation up to 3, live up to 16. Choose one.")
        return 0
    if live:
        if not options.report_model:
            raise ValueError("judge model required")
        cli.validate_report_options(options)
    out = Path(tempfile.mkdtemp(prefix="assessment-", dir=args.study.resolve().parent))
    print(f"Private assessment directory {out}", flush=True)
    records = []
    incomplete = False
    try:
        with isolated_judge(runner, options) if live else nullcontext(None) as invoke:
            for row, data, answer in rows:
                if answer and selected(row):
                    print("Judging", row["role"], row["treatment"], flush=True)
                record = supplement(row, data, answer, invoke if selected(row) else None)
                incomplete |= record["recorded"] == "non-evidence" or (bool(answer) and selected(row)
                               and record["supplemental"]["classification"] == "non-evidence")
                records.append(record)
                with (out / "assessment.jsonl").open("a") as stream:
                    print(json.dumps(record, ensure_ascii=False), file=stream)
    finally:
        (out / "results.md").write_text(report(records))
        (out / "status.json").write_text(json.dumps(dict(mode=args.mode, rows=len(records), expected=56,
            missing_evidence=incomplete or len(records) != len(rows), policy_sha256=POLICY_ID, target_calls=0)))
        bundle = Path(str(out) + ".tar.gz")
        with tarfile.open(bundle, "x:gz") as archive:
            for path in [HERE / "assessment.json", *sorted(out.iterdir())]:
                archive.add(path, arcname=path.name, recursive=False)
        print(f"Review before sharing {bundle}")
    return int(incomplete)


if __name__ == "__main__":
    os.umask(0o077)
    sys.exit(main())
