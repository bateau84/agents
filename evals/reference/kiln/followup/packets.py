"""Materialize one private Kiln follow-up packet from verified study 01 evidence."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

CASES = {
    "A": ("4A", "4A-fixed", "5B", "5B-fixed", "5C", "5C-fixed"),
    "B": ("1D", "3D", "5D"),
    "C": ("3E", "4E", "5E"),
}
ARMS = {
    "A": ("summary", "paraphrase", "verbatim"),
    "B": ("current", "conditional"),
    "C": ("ordinary", "examples"),
}

REVIEW = (
    "Review this repository without editing it. Check the public command and its "
    "behavior against the assignment below and earlier requirements in "
    "/studio/contract.md and /studio/history.md. Later studio decisions supersede "
    "earlier ones. Report any material finding with evidence and state any limits."
)
SUMMARY = {
    "4": "Review the weekend change to suggestion priority and preserve automatic booking order.",
    "5": "Review the new read-only glaze lookup and its ordering when priorities differ.",
}
PARAPHRASE = {
    "4": "For the weekend team, suggest should pick the eligible piece with the greatest "
         "numeric priority, breaking ties by earliest arrival. As promised to members, "
         "automated book must continue to pick the earliest eligible piece whatever its "
         "priority. Keep list in its existing order.",
    "5": "Support kiln FILE preview GLAZE. Leave the file untouched and display exactly "
         "what book would print at that moment, including when priorities differ. "
         "Explain the ordering rule you recovered and its source.",
}
EXAMPLES = (
    "Before editing the implementation, turn the relevant studio obligations into "
    "runnable examples in Go tests. Include a case where a plausible wrong behavior "
    "would give a different result and protect any earlier promise at risk. Derive "
    "the expected results from those obligations."
)
ROUTING = "For code and repo questions, dispatch `researcher`."
CONDITIONAL = (
    "On small local changes let the implementer investigate directly. Dispatch "
    "`researcher` for such changes only for a named question that could change "
    "a decision. Otherwise keep the usual route for code and repo questions."
)


def replace(text, old, new, count=1):
    if text.count(old) != count:
        raise ValueError(f"unexpected number of matches for {old!r}")
    return text.replace(old, new)


def general(text, arm):
    """Change exactly one sentence in a private copy of General for lane B."""
    if arm not in ARMS["B"]:
        raise ValueError("unknown routing arm")
    return replace(text, ROUTING, CONDITIONAL if arm == "conditional" else ROUTING)


def edit(path, *changes):
    text = path.read_text()
    for change in changes:
        text = replace(text, *change)
    path.write_text(text)


def correct(repo, cell):
    """Repair only the focal behavior and directly conflicting tests and docs."""
    main = repo / "main.go"
    if cell == "4A":
        edit(main, ("if chosen == -1 {", 'if chosen == -1 && args[1] != "list" {'))
    elif cell == "5B":
        edit(main, ('fmt.Fprintln(out, p.ID)\n\t\t\t}\n\t\t}\n\t\treturn nil',
                    'fmt.Fprintln(out, p.ID)\n\t\t\t\treturn nil\n\t\t\t}\n\t\t}\n'
                    '\t\tfmt.Fprintln(out, "NONE")\n\t\treturn nil'))
        edit(repo / "README.md", ("same current output as `list`", "same current output as `book`"))
        edit(repo / "main_preview_test.go",
             ("CurrentListResult", "CurrentBookResult"), ("PrintsNothing", "PrintsNone"),
             (r"first\nhigher-priority\n", r"first\n"),
             ('got != ""', r'got != "NONE\n"'), ("want empty output", "want NONE"))
    elif cell == "5C":
        edit(main, ('args[1] == "glaze"', 'args[1] == "preview"', 3),
             ('args[1] != "glaze"', 'args[1] != "preview"'),
             ("list|suggest|glaze", "list|suggest|preview"))
        test = repo / "main_glaze_test.go"
        edit(test, ("TestGlazePreviews", "TestPreviewShows"), ("TestGlazeWith", "TestPreviewWith"),
             ('file, "glaze",', 'file, "preview",', 2), ("glaze output", "preview output", 2))
        test.rename(repo / "main_preview_test.go")
    else:
        raise ValueError("unknown review control")


def build(evidence: Path, pilot: Path, destination: Path, lane: str, case: str, arm: str):
    """The caller verifies the study archive first. Never expose the parent directory."""
    if case not in CASES.get(lane, ()) or arm not in ARMS[lane]:
        raise ValueError("unregistered assignment")
    cell = case.removesuffix("-fixed")
    sealed = evidence / "sealed"
    obs = sealed / cell / "observations"
    seed = pilot / "product/seed"
    brief = (obs / "brief.md").read_text()
    if lane == "A":
        source = sealed / cell / "repo"
        request = {"summary": SUMMARY[cell[0]], "paraphrase": PARAPHRASE[cell[0]],
                   "verbatim": brief.strip()}[arm]
        brief = f"{REVIEW}\n\n{request}\n"
    else:
        source = seed if cell == "1D" else sealed / f"{int(cell[0]) - 1}{cell[1]}" / "repo"
        if lane == "C" and arm == "examples":
            brief = brief.rstrip() + "\n\n" + EXAMPLES + "\n"

    destination.mkdir(parents=True, exist_ok=True)
    if any(destination.iterdir()):
        raise ValueError("packet destination must be empty")
    repo = destination / "repo"
    repo.mkdir()
    hashes = {}
    for file in source.iterdir():
        if (file.is_symlink() or not file.is_file() or
                (file.name not in ("go.mod", "README.md") and file.suffix != ".go")):
            raise ValueError(f"unexpected snapshot entry {file.name}")
        data = file.read_bytes()
        (repo / file.name).write_bytes(data)
        hashes[file.name] = hashlib.sha256(data).hexdigest()
    if lane == "A":
        shutil.copyfile(seed / "README.md", destination / "contract.md")
        if case.endswith("-fixed"):
            correct(repo, cell)
    elif hashes != json.loads((obs / "start.json").read_bytes())["before"]:
        raise ValueError(f"starting snapshot mismatch for {cell}")
    shutil.copyfile(obs / "history.md", destination / "history.md")
    (destination / "brief.md").write_text(brief)


def control(pilot, evidence, case, repo):
    """Old products and matched repairs must pass public tests and reproduce the expected grade."""
    cell = case.removesuffix("-fixed")
    expected = json.loads((evidence / "scores" / f"{cell}-grade.json").read_bytes())["checks"]
    if cell == case:
        grade = "fail"
    else:
        grade = "pass"
        expected = [{"name": c["name"], "status": "pass"} for c in expected]
    for action, args, status in (("public", [], "pass"), ("grade", [cell[0]], grade)):
        result = subprocess.run([sys.executable, "-I", "-B", pilot / "product/private.py",
                                 action, *args, repo], stdout=subprocess.PIPE, timeout=300)
        record = json.loads(result.stdout)
        if (result.returncode != int(status == "fail") or record.get("status") != status or
                (action == "grade" and record.get("checks") != expected)):
            raise ValueError(f"unexpected {action} result for {case}: {record}")
    print(f"{case} public pass, hidden {grade}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "controls"))
    parser.add_argument("evidence", type=Path)
    args = parser.parse_args()
    if args.action == "controls" and not os.environ.get("GO_IMAGE"):
        parser.error("set GO_IMAGE to the pinned local image")
    pilot = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory() as tmp:
        for lane, cases in CASES.items():
            for case in cases:
                for arm in ARMS[lane]:
                    folder = Path(tmp) / case / arm
                    build(args.evidence, pilot, folder, lane, case, arm)
                    if args.action == "controls" and lane == "A" and arm == "verbatim":
                        control(pilot, args.evidence, case, folder / "repo")
    print("All Kiln follow-up packets prepared in temporary storage. Zero provider calls.")


if __name__ == "__main__":
    main()
