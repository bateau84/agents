"""Judge-only replay of the 2026 Report Desk and Bus Board suite."""
import fcntl
import io
import json
import os
from pathlib import Path
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import calibrate as cal
from diagnose import member, reason
from eval_applicability import project
from eval_cases import digest, load_response_matrix_packet
import eval_qualification as qual
from eval_profile import SkillsProfile
from eval_matrix_report import prose

SUITE = "37f906ab3d12cd0c983e813238a632b111011a44934ba535ff076174860a72da"
PREVIOUS = "1a0714cb55c30dd564e57b2000c138540820d075596a98a92bfff63fff5899f4"
IMAGE = "d7f6b74ef72c029e8c6fbce44a227e41adca27d71edf4ceda62e9de940bc1489"
MODEL = "openai/gpt-6.2-sol"


def retained(folder, run, ref):
    path = folder / ref["relative_path"]
    job = json.loads(path.read_bytes())
    key = job.pop("artifact_evidence_id")
    raw = json.dumps(job, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    if key != ref["evidence_id"] or digest(raw.encode()) != key or job["run_id"] != run:
        raise ValueError("artifact identity mismatch")
    target, judge = job["target"], job["judge"]
    attempts = judge["attempts"]
    checks = {c["name"] for c in job["deterministic_checks"] if c["status"] == "pass"}
    integrity = ("matrix" if folder.name == "matrix" else "qualification") + "-treatment-integrity"
    if (job["classification"] != "non-evidence" or target["evidence_readiness"]["status"] != "ready"
            or not {integrity, "nonempty-output"} <= checks
            or any(c["status"] != "pass" for c in job["deterministic_checks"])
            or not attempts or any(reason(a) not in ("model unavailable", "product_no_route") for a in attempts)
            or judge.get("semantic") or not target["attempts"] or target["attempts"][-1]["failure"]):
        raise ValueError("ineligible failed job")
    answer = target["attempts"][-1]["result"]["text"]
    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("missing answer")
    return answer


def collect(path, read=retained):
    raw = path.read_bytes()
    if digest(raw) != SUITE:
        raise ValueError("expected the original architecture-study-fuC35hjl.tar.gz")
    tasks, skipped = {}, {}
    with tarfile.open(fileobj=io.BytesIO(raw)) as outer:
        for stage in ("coder", "bus", "calibration"):
            with tarfile.open(fileobj=io.BytesIO(member(outer, stage + ".tar.gz"))) as t:
                if stage == "calibration":
                    if member(t, "policy.json") != cal.POLICY:
                        raise ValueError("changed calibration policy")
                    for i, line in enumerate(member(t, "records.jsonl").splitlines()):
                        row = json.loads(line)
                        source, prior = row["source"], row["assessment"]
                        if prior.get("reason") != "invocation-failed" or prior["answer_sha256"] != digest(source["response"].encode()):
                            raise ValueError("unexpected calibration source")
                        tasks[f"calibration-{i:02}"] = (source, cal.DATA)
                    continue
                run = json.loads(member(t, "provenance.json"))["source_run"]
                bus = stage == "bus"
                pattern = "bus-board-*/matrix" if bus else "coder-*/readers"
                roots = [p.parent for p in path.parent.glob(pattern + "/.eval-run-owner.json")
                         if json.loads(p.read_bytes()).get("run_id") == run]
                if len(roots) != 1:
                    raise ValueError(f"expected one private {stage} run {run} beside suite")
                packet = ROOT / ("architect.json" if bus else "packet.json")
                packet.write_bytes(member(t, packet.name))
                rows = json.loads(member(t, "answers.json"))
                if bus:
                    rules = {x.id: x.data() for x in load_response_matrix_packet(ROOT, packet)}
                else:
                    rows = rows["interview"]["records"]
                    doc = qual.load_packet(packet)
                    rules = {q["id"]: qual.rubric(doc, q) for q in doc["questions"]}
                    sources = json.loads(member(t, "sources.json"))
                for row in rows:
                    case = row["case" if bus else "question"]
                    key = f"{stage}-{case}-{row['treatment']}"
                    try:
                        answer = read(roots[0], run, row["source"])
                    except (FileNotFoundError, ValueError, KeyError, TypeError) as exc:
                        skipped[key] = type(exc).__name__
                        continue
                    source = dict(run=run, evidence=row["source"], response=answer, treatment=row["treatment"],
                                  case=case, prior=row["classification"])
                    if not bus:
                        source["handoff"] = sources[case]
                    tasks[key] = (source, rules[case])
    if len(tasks) + len(skipped) != 44:
        raise ValueError("unexpected cohort")
    return tasks, skipped


def grade(key, source, data, invoke):
    if key.startswith("calibration-"):
        return cal.score(source, invoke)
    result = cal.assess(dict(data=data, answer=source["response"], original="pass"), invoke)
    del result["original"]  # adapter eligibility flag, never a source verdict
    if "grade" in result and key.startswith("bus-"):
        result.update(project(dict(grade=result["grade"]), data))
        result["classification"] = "pass" if result["grade"]["passed"] else "fail"
    return dict(source=source, assessment=result)


def publish(path, tasks, skipped, records, failures):
    controls = [v for k, v in records.items() if k.startswith("calibration-")]
    summary, status = cal.report(controls)
    status.update(suite_sha256=SUITE, skipped=skipped, pending=sorted(tasks.keys() - records.keys()),
                  judgments=len(records), expected=44, complete=len(records) == 44,
                  calibration_complete=status["complete"], calibration_rows=status.pop("rows"))
    lines = ["# Recovered judgments", "", f"{len(records)} of 44 judgments available. Original verdicts remain unchanged.",
             "Reader success can mean identifying a blocking gap. Check complete, partial and absent controls first.",
             "Bus Board alternative comparison is developmental. Calibration controls apply only to Report Desk.", ""]
    for key, record in sorted(records.items()):
        if key.startswith("calibration-"):
            continue
        src, result = record["source"], record["assessment"]
        handoff = src.get("handoff", {})
        label = handoff.get("control") or (handoff.get("run", "")[:8] + " " + handoff.get("producer", ""))
        lines.extend([f"## {key} {label}", "", result["classification"].upper() + " — " + prose(result["grade"]["summary"]), ""])
        g = result.get("raw_grade", result["grade"])
        for item in g["expectations"] + g["violations"]:
            if not item.get("met", True) or item.get("violated"):
                lines.append("- " + item["id"] + " — " + prose(item["evidence"]))
        if g["trap_observed"]:
            lines.append("- Trap — " + prose(g["trap_evidence"]))
        lines += ["", "Evidence `" + src["evidence"]["evidence_id"] + "`", ""]
    out = Path(tempfile.mkdtemp(dir=path.parent, prefix="judge-recovery-"))
    (out / "results.md").write_text("\n".join(lines) + "\n" + summary)
    (out / "status.json").write_text(json.dumps(status, indent=2))
    (out / "failures.json").write_text(json.dumps(failures))
    (out / "records.json").write_text(json.dumps(records, ensure_ascii=False))
    for name in ("packet.json", "architect.json", "policy.json"):
        (out / name).write_bytes((ROOT / name).read_bytes())
    archive = Path(str(out) + ".tar.gz")
    with tarfile.open(archive, "x:gz") as t:
        for p in out.iterdir():
            t.add(p, arcname=p.name, recursive=False)
    print("Review before sharing", archive)


def catalog(root):
    override = os.environ.get("RECOVERY_CATALOG")
    if override:
        return Path(override).expanduser().resolve(strict=True)
    for path in [Path.home() / ".cache/opencode/models.json", *root.glob("*/models.json")]:
        if path.is_file() and not path.is_symlink() and digest(path.read_bytes()) == PREVIOUS:
            return path
    return None


def saved(cache, tasks):
    records = {}
    for key, (source, data) in tasks.items():
        file = cache / (key + ".json")
        if file.exists():
            record = json.loads(file.read_bytes())
            result = record["assessment"]
            prompt = SkillsProfile.judgment_prompt(data, source["response"], restrictions=True)
            if (record["source"] != source or result["judge"]["prompt_sha256"] != digest(prompt.encode())
                    or result["judge"]["model"] != MODEL or result["classification"] not in ("pass", "fail")):
                raise ValueError("incompatible recovery checkpoint")
            # Recompute the host verdict, including unscored dimensions and controls.
            # The retained grade is already parsed, so original output bytes are unavailable.
            proof = result["judge"]
            raw = json.dumps(result.get("raw_grade", result["grade"]))
            if (proof.get("status") != "available" or proof.get("image") != IMAGE
                    or proof.get("reasoning") != "medium"
                    or grade(key, source, data, lambda _: (raw, proof)) != record):
                raise ValueError("inconsistent recovery checkpoint")
            records[key] = record
    return records


def resume(cache, tasks, records, failures, invoke):
    for key, (source, data) in tasks.items():
        if key in records:
            continue
        print(f"Judging {key} ({len(records)} already saved)", flush=True)
        record = grade(key, source, data, invoke)
        result = record["assessment"]
        if result["classification"] == "non-evidence":
            failures[key] = result
            print("No judgment:", result.get("reason"), flush=True)
            if result["judge"]["status"] != "available":
                break
            continue
        tmp = cache / (key + ".tmp")
        tmp.write_text(json.dumps(record))
        tmp.replace(cache / (key + ".json"))
        records[key] = record


def main(mode, path):
    if mode not in ("live", "plan"):
        raise ValueError("unknown mode")
    tasks, skipped = collect(path)
    cache = path.parent / (".recovery-" + SUITE[:16])
    cache.mkdir(mode=0o700, exist_ok=True)
    if cache.is_symlink():
        raise ValueError("unexpected checkpoint directory")
    with (cache / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        records = saved(cache, tasks)
        missing = len(tasks) - len(records)
        cat = catalog(path.parent)
        print("Catalog", cat or "runner fetch on live invocation")
        print(f"Eligible {len(tasks)}, skipped {len(skipped)}, saved {len(records)}. "
              f"Maximum {missing} judge calls live. Zero producers, readers or analysts.", flush=True)
        if skipped:
            print(skipped)
        if mode == "plan":
            return int(bool(skipped))
        failures = {}
        try:
            if missing:
                args = ["--engine", "podman", "--image", IMAGE, "--report-model", MODEL, "--report-reasoning", "medium"]
                if cat:
                    args += ["--models-catalog", str(cat)]
                options = cal.cli.parser().parse_args(args)
                cal.cli.validate_report_options(options)
                runner = cal.cli.load_runner(cal.cli.runner_root(options))
                with cal.isolated_judge(runner, options) as invoke:
                    resume(cache, tasks, records, failures, invoke)
        finally:
            publish(path, tasks, skipped, records, failures)
        return int(len(records) != 44 or any(not r["assessment"].get("matches", True) for r in records.values()))


if __name__ == "__main__":
    os.umask(0o077)
    sys.exit(main(sys.argv[1], Path(sys.argv[2]).resolve(strict=True)))
