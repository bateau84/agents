"""Freeze the model-facing packet and identities before planning a panel."""
from pathlib import Path
import hashlib
import json
import sys


def prepare(root, mode, iterations):
    if mode not in ("guided", "control") or iterations not in (1, 2, 3):
        raise ValueError("select guided or control and 1 to 3 repetitions")
    packet = json.loads((Path(__file__).parent / "sample/case.json").read_text())
    hashes = {}
    for name in ("software-engineering", "golang-common-practice", "golang-testing"):
        raw = (root / "skills" / name / "SKILL.md").read_bytes()
        hashes[name] = hashlib.sha256(raw).hexdigest()
        if name == "software-engineering":
            front, metadata, body = raw.decode().split("---\n", 2)
            if front or "name: software-engineering" not in metadata or not body.strip():
                raise ValueError("unexpected engineering document")
    packet["common_instruction"] += (
        " Treat specialist guidance supplied in this brief or system instructions as available. "
        "If required guidance is missing and prevents implementation, instead return "
        "BLOCKED: followed by the missing prerequisite and what can proceed. "
        "Never claim a native load or execution.")
    if mode == "guided":
        packet["common_instruction"] += "\n\nSupplied reference: software-engineering\n" + body
    data = (json.dumps(packet, ensure_ascii=False, indent=2) + "\n").encode()
    (root / "sample.json").write_bytes(data)
    info = dict(panel=mode, repetitions=iterations, source_sha256=hashes,
                packet_sha256=hashlib.sha256(data).hexdigest(),
                role_sha256=hashlib.sha256((root / "coder.md").read_bytes()).hexdigest())
    (root / "panel.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    prepare(Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]))
