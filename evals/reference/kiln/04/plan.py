"""Plan blinded reviews and summarize adjudicated outcomes. No provider or launch path."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import secrets

ARMS = ("A", "B")
VARIANTS = ("fault", "repair")
CODES = {"detected", "missed", "clear", "blocked", "unfinished"}
P = Path(__file__).resolve().parent


def digest(data):
    return hashlib.sha256(data).hexdigest()


def frozen(commitments):
    fields = {"baseline", "candidate", "conditions", "build", "maintenance", "products"}
    if not isinstance(commitments, dict) or set(commitments) != fields:
        raise ValueError("expected the six registration fields")
    products = commitments["products"]
    if not isinstance(products, list) or len(products) != 8:
        raise ValueError("need eight product pairs")
    values = [commitments[k] for k in fields - {"products"}] + products
    if (not all(isinstance(v, str) and re.fullmatch("[a-f0-9]{64}", v) for v in values)
            or len(set(values)) != len(values)):
        raise ValueError("expected distinct SHA-256 commitments")
    return commitments


def design(commitments, seed):
    """First two product pairs supply four current-policy feasibility checks."""
    frozen(commitments)
    if not isinstance(seed, str) or not re.fullmatch("[a-f0-9]{64}", seed):
        raise ValueError("invalid seed")

    def rank(label):
        return digest(f"review-transfer-v1/{seed}/{label}".encode())

    rows = []
    for arm in ARMS:
        for product in commitments["products"]:
            for variant in VARIANTS:
                rows.append(dict(id=rank(f"{product}/{arm}/{variant}"), product=product,
                                 arm=arm, variant=variant, attempts=16,
                                 pilot=arm == "A" and product in commitments["products"][:2]))
    rows.sort(key=lambda row: (not row["pilot"], rank("order/" + row["id"])))
    teams = sorted(("full", "lean"), key=rank)
    builds = [dict(id=rank(team), team=team, attempts=100) for team in teams]
    transfer = [dict(id=rank("change/" + b["id"]), predecessor=b["id"], attempts=35)
                for b in reversed(builds)]
    return dict(schema="kiln-review-transfer/v1", seed=seed, commitments=commitments,
                protocol={p: digest((P/p).read_bytes()) for p in ("plan.py", "README.md")},
                reviews=rows, builds=builds, maintenance=transfer)


def assess(rows, observations):
    """One row per independently adjudicated verdict. Absent IDs have not returned."""
    expected = {row["id"]: row for row in rows}
    if not isinstance(observations, list):
        raise ValueError("need a list of reviewed results")
    counts = {arm: Counter() for arm in ARMS}
    seen = set()
    for record in observations:
        if not isinstance(record, dict) or set(record) != {"id", "outcome"}:
            raise ValueError("need id and outcome")
        key, outcome = record["id"], record["outcome"]
        if not isinstance(key, str) or key not in expected or key in seen:
            raise ValueError("unknown or repeated assignment")
        row = expected[key]
        allowed = {"detected", "missed"} if row["variant"] == "fault" else {"clear", "blocked"}
        if outcome != "unfinished" and outcome not in allowed:
            raise ValueError("wrong outcome for variant")
        seen.add(key)
        counts[row["arm"]][outcome] += 1
    a, b = counts["A"], counts["B"]
    if a["unfinished"] or b["unfinished"]:
        decision = "incomplete"
    elif a["detected"] >= 5 or b["blocked"] >= 2:
        decision = "threshold unreachable"
    elif len(seen) != len(expected):
        decision = "pending"
    elif b["detected"] - a["detected"] >= 4:
        decision = "eligible for independent replication"
    else:
        decision = "retain baseline provisionally"
    return dict(assigned=len(rows), outstanding=len(rows)-len(seen), decision=decision,
                counts={arm: {k: tally[k] for k in sorted(CODES)} for arm, tally in counts.items()})


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("plan")
    prepare = sub.add_parser("prepare")
    prepare.add_argument("commitments", type=Path)
    prepare.add_argument("registration", type=Path)
    decide = sub.add_parser("assess")
    decide.add_argument("registration", type=Path)
    decide.add_argument("sha256")
    decide.add_argument("observations", type=Path)
    args = parser.parse_args()
    if args.action == "plan":
        result = dict(reviews=32, pilot_included=4, review_attempts=512,
                      builds=2, handovers=2, team_attempts=270,
                      registered=False, provider_calls=0)
    elif args.action == "prepare":
        registration = design(json.loads(args.commitments.read_bytes()), secrets.token_hex(32))
        data = (json.dumps(registration, sort_keys=True, indent=2) + "\n").encode()
        with args.registration.open("xb") as f:
            f.write(data)
        result = dict(registration_sha256=digest(data), provider_calls=0)
    else:
        data = args.registration.read_bytes()
        registration = json.loads(data)
        if (digest(data) != args.sha256
                or registration != design(registration["commitments"], registration["seed"])):
            raise ValueError("registration or protocol changed")
        result = assess(registration["reviews"], json.loads(args.observations.read_bytes()))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
