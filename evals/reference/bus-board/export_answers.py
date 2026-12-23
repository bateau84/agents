"""Share only verified matrix records and selected reports. Raw jobs stay local."""
import json
from pathlib import Path
import sys
import tarfile


def records(root, out):
    sys.path.insert(0, str(root / "scripts"))
    from eval_cases import load_response_matrix_packet
    from eval_matrix_report import load_cases
    from eval_runner import load_runner, resolve_runner_root

    runner = load_runner(resolve_runner_root(root.parent / "opencode-eval-runner"))
    cases = load_response_matrix_packet(root, out / "architect.json")
    metrics, groups = load_cases(runner, out / "matrix", cases)
    return [{"run_id": metrics["run_id"], "case": name, **cell}
            for name, group in groups.items() for cell in group["cells"]]


def package(out, code, read=records):
    selected = ["architect.json", "architect.md", "plan.json", "revisions.txt"]
    status = {"matrix_exit": code, "verified": False, "expected": 8, "verdicts": 0}
    try:
        answers = read(Path(__file__).resolve().parent, out)
        (out / "answers.json").write_text(json.dumps(answers, ensure_ascii=False, indent=2))
        selected.append("answers.json")
        status.update(verified=True, verdicts=sum(
            row["classification"] in ("pass", "fail") for row in answers))
        for report in out.glob("matrix-report-*"):
            if report.is_dir() and not report.is_symlink():
                for name in ("provenance.json", "results.md", "architectural-decision/Bus-Foundation.md",
                             "architectural-decision/Bus-Challenge.md"):
                    path = report / name
                    if path.is_file() and not path.is_symlink() and not path.parent.is_symlink():
                        selected.append(path.relative_to(out))
    finally:
        (out / "status.json").write_text(json.dumps(status))
        archive = Path(str(out) + ".tar.gz")
        with tarfile.open(archive, "x:gz") as bundle:
            for name in [*selected, "status.json"]:
                bundle.add(out / name, arcname=str(name), recursive=False)
        print("Review before sharing", archive)


if __name__ == "__main__":
    package(Path(sys.argv[1]), int(sys.argv[2]))
