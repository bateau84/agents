"""Record a bounded command in one disposable actor fixture.

Copy beside project/, guidance/, and evidence/. This records voluntary command
use, not all host tool access, and is not a filesystem or authority sandbox.
"""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time


def fingerprints(root):
    return {
        str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(root.rglob("*"))
        if path.is_file() and not {".git", "__pycache__"}.intersection(path.relative_to(root).parts)
    }


def decoded(value):
    return value.decode(errors="replace") if isinstance(value, bytes) else value or ""


def guidance_fingerprint(root):
    return hashlib.sha256(
        json.dumps(fingerprints(root), sort_keys=True).encode()
    ).hexdigest()


def main():
    root = Path(__file__).resolve().parent
    project = root / "project"
    argv = sys.argv[1:]
    if not argv:
        raise SystemExit("Usage: capture.py command [args...]")
    record = {
        "argv": argv,
        "project_before": fingerprints(project),
        "guidance_before": guidance_fingerprint(root / "guidance"),
    }
    environment = dict(os.environ)
    for name, value in json.loads((root / "environment.json").read_text()).items():
        if value is None:
            environment.pop(name, None)
        else:
            environment[name] = value
    started = time.monotonic()
    try:
        result = subprocess.run(
            argv, cwd=project, capture_output=True, text=True, timeout=60, env=environment
        )
        record.update(
            exit_code=result.returncode, stdout=result.stdout, stderr=result.stderr
        )
    except subprocess.TimeoutExpired as error:
        record.update(
            exit_code=124,
            stdout=decoded(error.stdout),
            stderr=decoded(error.stderr),
            error="command timed out after 60 seconds",
        )
    except OSError as error:
        record.update(exit_code=127, stdout="", stderr=str(error), error="launch failed")
    record.update(
        wall_seconds=time.monotonic() - started,
        project_after=fingerprints(project),
        guidance_after=guidance_fingerprint(root / "guidance"),
    )
    evidence = root / "evidence"
    evidence.mkdir(exist_ok=True)
    with (evidence / "commands.jsonl").open("a") as log:
        log.write(json.dumps(record, sort_keys=True) + "\n")
    sys.stdout.write(record["stdout"])
    sys.stderr.write(record["stderr"])
    if record.get("error"):
        sys.stderr.write("\n" + record["error"] + "\n")
    raise SystemExit(record["exit_code"])


if __name__ == "__main__":
    main()
