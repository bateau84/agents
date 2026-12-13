"""Verify the retained package without extracting or executing its contents."""
from pathlib import Path
import hashlib
import json
import tarfile

ROOT = Path(__file__).resolve().parent
manifest = json.loads((ROOT / "evidence-manifest.json").read_text())
archive = ROOT / manifest["archive"]
assert hashlib.sha256(archive.read_bytes()).hexdigest() == manifest["archive_sha256"]
contents = {}
with tarfile.open(archive, "r:*") as bundle:
    members = bundle.getmembers()
    assert len({entry.name for entry in members}) == len(members), "Duplicate archive entries"
    assert {entry.name for entry in members} == set(manifest["files"])
    for entry in members:
        assert entry.isfile() and entry.name.startswith("evidence/")
        assert ".." not in Path(entry.name).parts
        data = bundle.extractfile(entry).read()
        expected = manifest["files"][entry.name]
        assert len(data) == expected["bytes"], entry.name
        assert hashlib.sha256(data).hexdigest() == expected["sha256"], entry.name
        contents[entry.name] = data

def get(path):
    return contents["evidence/" + path]

def record(path):
    return json.loads(get(path))

for path, expected in manifest["previews"].items():
    actual = (ROOT / path).read_bytes()
    assert hashlib.sha256(actual).hexdigest() == expected["sha256"], path
    assert actual == contents[expected["archive_path"]], path

launch = record("private/launch-manifest.json")
for name in ("criteria", "protocol"):
    actual = get(f"private/{name}.json")
    assert hashlib.sha256(actual).hexdigest() == launch[f"frozen_{name}_sha256"]
    assert actual == (ROOT / f"{name}.json").read_bytes()

guidance = record("private/guidance-manifest.json")
for name, expected in guidance["files"].items():
    assert hashlib.sha256(get("guidance/" + name)).hexdigest() == expected, name

counts = {}
for run in ("r01", "r02", "r03", "r04"):
    closure = record(f"private/{run}-closure.json")
    command_bytes = get(f"runs/{run}/evidence/commands.jsonl")
    lines = command_bytes.splitlines(keepends=True)
    first_run = lines[:closure["command_records"]]
    for name, expected in closure["files"].items():
        data = get(f"runs/{run}/{name}")
        if name == "evidence/commands.jsonl":
            data = b"".join(first_run)
        assert hashlib.sha256(data).hexdigest() == expected, (run, name)
    for line in lines[closure["command_records"]:]:
        extension = json.loads(line)
        assert extension["project_before"] == extension["project_after"], run
    for line in first_run:
        command = json.loads(line)
        for side in ("project_before", "project_after"):
            for name, expected in command[side].items():
                data = get(f"runs/{run}/evidence/objects/{expected}")
                assert hashlib.sha256(data).hexdigest() == expected, (run, name)
    counts[run] = {"first_run_commands": len(first_run), "appendix_commands": len(lines) - len(first_run)}

print(json.dumps({"result": "PASS", "archive_files": len(contents), "previews": len(manifest["previews"]), "runs": counts}, indent=2))
