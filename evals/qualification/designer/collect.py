"""Copy only report outputs and stop on incomplete evidence."""
import json
from pathlib import Path
import shutil
import sys


def collect(root, part, expected):
    reports = list(root.glob(part + "-report-*"))
    if len(reports) != 1:
        raise ValueError("No unique report. Keep the private run for diagnosis.")
    report, = reports
    dest = root / "share" / part
    dest.mkdir()
    for file in report.rglob("*"):
        if file.is_file() and (file.suffix == ".md" or file.name in {
            "answers.json", "matrix-answers.json", "provenance.json", "diagnostics.json"
        }):
            target = dest / file.relative_to(report)
            target.parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(file, target)
    matrix = part in {"sample", "candidate"}
    if matrix:
        rows = json.loads((dest / "matrix-answers.json").read_bytes())
    else:
        rows = json.loads((dest / "answers.json").read_bytes())["interview"]["records"]
    treatments = {"B", "A", "S", "AS"} if matrix else {"B", "A", "C"}
    key = "case" if matrix else "question"
    identities = {(r[key], r["treatment"]) for r in rows}
    questions = {r[key] for r in rows}
    if (len(rows) != expected or len(identities) != expected
            or identities != {(q, t) for q in questions for t in treatments}
            or any(r["classification"] not in {"pass", "fail"} for r in rows)):
        raise ValueError("Incomplete evidence. Preserve this run before any follow-up.")
    print(f"{part} has {len(rows)} graded answers.")


if __name__ == "__main__":
    collect(Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]))
