"""Offline failure triage for the original suite archive beside its private runs."""
from collections import Counter
from hashlib import sha256
import io
import json
from pathlib import Path
import sys
import tarfile


def member(bundle, suffix):
    matches = [m for m in bundle if m.isfile() and m.name.split("/")[-1] == suffix]
    if len(matches) != 1 or matches[0].size > 32_000_000:
        raise ValueError("missing, oversized or ambiguous " + suffix)
    return bundle.extractfile(matches[0]).read()


def reason(attempt):
    result = attempt.get("result") or {}
    failure = attempt.get("failure") or {}
    if not failure:
        return "returned" if result else "empty"
    messages = [str(failure.get("message", "")), str(result.get("stderr", ""))]
    for line in (result.get("stdout") or "").splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict) and event.get("type") == "error":
            messages.append(str(event.get("error", "")))
    text = " ".join(messages).lower()
    # Return only fixed labels. The matching text may contain private data.
    for label, hints in (
        ("model unavailable", ("provider.no-route", "model unavailable", "model not found")),
        ("quota", ("insufficient_quota", "usage limit", "quota exceeded")),
        ("rate limit", ("rate limit", "rate_limit", "too many requests", "http 429")),
        ("auth", ("unauthorized", "authentication", "invalid_api_key", "expired token", "http 401")),
        ("network", ("connection refused", "fetch failed", "dns lookup", "econnreset", "enotfound")),
        ("timeout", ("timed out", "timeout")),
    ):
        if any(hint in text for hint in hints):
            return label
    code = failure.get("code")
    return code if code in ("product_no_route", "product_error", "product_timeout", "invoke_host_error",
                            "invoke_outer_timeout", "invoke_preflight_failed", "invoke_invalid_result",
                            "evidence_incomplete", "evidence_invalid", "judge_contract_invalid") else "other failure"


def inspect(root, label, raw):
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as bundle:
        p = json.loads(member(bundle, "provenance.json"))
    bus = label == "bus"
    refs = [r for case in p["cases"] for r in case["source_artifacts"]] if bus else p["source_artifacts"]
    expected = {r["evidence_id"] for r in refs}
    if len(expected) != len(refs) or len(expected) != (8 if bus else 22):
        raise ValueError("unexpected cohort")
    phase = "bus-board-*/matrix" if bus else "coder-*/readers"
    counts = Counter()
    for owner in root.glob(phase + "/.eval-run-owner.json"):
        if json.loads(owner.read_bytes()).get("run_id") != p["source_run"]:
            continue
        for path in owner.parent.glob("jobs/case-*/iteration-1.json"):
            job = json.loads(path.read_bytes())
            identity = job.pop("artifact_evidence_id")
            data = json.dumps(job, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
            if (job["run_id"] != p["source_run"] or identity not in expected
                    or sha256(data.encode()).hexdigest() != identity):
                raise ValueError("retained evidence identity mismatch")
            expected.remove(identity)
            parts = []
            for role in ("target", "judge"):
                attempts = job[role]["attempts"]
                parts.append(role + " " + (reason(attempts[-1]) if attempts else "not attempted"))
            if job["judge"].get("contract_failure"):
                parts.append("judge contract failure")
            if job["target"]["evidence_readiness"].get("status") != "ready":
                parts.append("readiness unconfirmed")
            if any(c["status"] != "pass" for c in job["deterministic_checks"]):
                parts.append("check not passed")
            counts[", ".join(parts)] += 1
        break
    if expected:
        counts["private jobs missing"] = len(expected)
    print(label, dict(counts))
    return not expected


def main(path):
    with tarfile.open(path, "r:gz") as suite:
        ok = [inspect(path.parent, stage, member(suite, stage + ".tar.gz")) for stage in ("coder", "bus")]
    return int(not all(ok))


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]).resolve(strict=True)))
