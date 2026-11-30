import argparse
import json
import sys
from pathlib import Path

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--store", type=Path, required=True)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("submit", "work", "show"):
        child = commands.add_parser(name)
        child.add_argument("id")
        if name == "work":
            child.add_argument("text")
    args = parser.parse_args()
    jobs = json.loads(args.store.read_text()) if args.store.exists() else {}
    try:
        if args.command == "submit":
            if args.id in jobs:
                raise ValueError("job already exists")
            jobs[args.id] = {"id": args.id, "status": "queued", "result": None}
            response = jobs[args.id]
        elif args.command == "work":
            job = jobs[args.id]
            if job["status"] != "queued":
                raise ValueError("job is not queued")
            result = args.text.upper()
            job["status"] = "succeeded"
            response = {"id": args.id, "status": "succeeded", "result": result}
        else:
            response = jobs[args.id]
        if args.command != "show":
            args.store.write_text(json.dumps(jobs, sort_keys=True) + "\n")
        print(json.dumps(response, sort_keys=True))
        return 0
    except (ValueError, KeyError) as error:
        print(str(error), file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
