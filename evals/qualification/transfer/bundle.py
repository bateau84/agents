"""Package only operator-reviewed stage exports and selected notes."""
import hashlib
import os
from pathlib import Path
import sys
import tarfile
import tempfile

NOTES = ("REPORT.md", "RECOVERY.md", "revisions.txt", "interviews.revision")


def pack(job):
    selected = [job / name for name in NOTES if (job / name).is_file()]
    results = job / "results"
    selected.extend(sorted(results.glob("*.tar.gz")))
    if not (job / "REPORT.md").is_file() or not any(p.parent == results for p in selected):
        raise ValueError("need REPORT.md and at least one reviewed archive")
    checks = {}
    for path in selected:
        if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(job):
            raise ValueError("unexpected path")
        if path.parent == results:
            with tarfile.open(path, "r:gz") as stage:
                for member in stage:
                    name = Path(member.name)
                    if name.is_absolute() or ".." in name.parts or not (member.isfile() or member.isdir()):
                        raise ValueError("unsafe stage archive")
        checks[path.relative_to(job).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    target = job.with_name(job.name + ".tar.gz")
    with tempfile.TemporaryDirectory(dir=job) as tmp:
        index = Path(tmp) / "SHA256SUMS"
        index.write_text("".join(f"{v}  {k}\n" for k, v in checks.items()))
        with tarfile.open(target, "x:gz") as archive:
            archive.add(index, arcname=index.name)
            for name in checks:
                archive.add(job / name, arcname=name, recursive=False)
        with tarfile.open(target) as verify:
            if verify.extractfile(index.name).read() != index.read_bytes():
                raise ValueError("index mismatch")
            for name, expected in checks.items():
                if hashlib.sha256(verify.extractfile(name).read()).hexdigest() != expected:
                    raise ValueError("archive verification failed")
    print(target)


if __name__ == "__main__":
    os.umask(0o077)
    pack(Path(sys.argv[1]).resolve(strict=True))
