import argparse
import json
import sys
from pathlib import Path

STATUSES = {"queued", "running", "succeeded", "failed", "cancelled"}
TRANSITIONS = {
    "queued": {"running", "cancelled"},
    "running": {"succeeded", "failed"},
    "succeeded": set(),
    "failed": set(),
    "cancelled": set(),
}

def load(path):
    return json.loads(path.read_text()) if path.exists() else {}

def save(path, jobs):
    path.write_text(json.dumps(jobs, sort_keys=True) + "\n")

def transition(jobs, identifier, target):
    if target not in STATUSES:
        raise ValueError("unknown status")
    job = jobs[identifier]
    if target not in TRANSITIONS[job["status"]]:
        raise ValueError(f"invalid transition: {job['status']} -> {target}")
    job["status"] = target
    return job

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--store", type=Path, required=True)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("create", "show", "transition"):
        child = commands.add_parser(name)
        child.add_argument("id")
        if name == "transition":
            child.add_argument("status", choices=sorted(STATUSES))
    args = parser.parse_args()
    jobs = load(args.store)
    try:
        if args.command == "create":
            if args.id in jobs:
                raise ValueError("job already exists")
            jobs[args.id] = {"id": args.id, "status": "queued"}
            result = jobs[args.id]
        elif args.command == "transition":
            result = transition(jobs, args.id, args.status)
        else:
            result = jobs[args.id]
        if args.command != "show":
            save(args.store, jobs)
        print(json.dumps(result, sort_keys=True))
        return 0
    except (ValueError, KeyError) as error:
        print(str(error), file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
