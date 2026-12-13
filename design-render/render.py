"""Render declared synthetic HTML inputs on an isolated hosted CI runner."""

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time


root = Path(__file__).resolve().parent
inputs = root / "inputs"
output = root / "output"
output.mkdir(exist_ok=True)
browser = shutil.which("google-chrome") or shutil.which("chromium")
if browser is None:
    raise SystemExit("No installed Chromium-family browser")
requests = json.loads((root / "requests.json").read_text())
if not isinstance(requests, list) or not 1 <= len(requests) <= 20:
    raise SystemExit("Expected 1–20 bounded render requests")
record = {
    "commit": os.environ.get("GITHUB_SHA"),
    "run_id": os.environ.get("GITHUB_RUN_ID"),
    "browser": subprocess.check_output([browser, "--version"], text=True).strip(),
    "requests": [],
}
seen = set()
for request in requests:
    key = request["key"]
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,70}", key) or key in seen:
        raise SystemExit("Invalid or duplicate render key")
    seen.add(key)
    entry = request["entry"]
    files = request["files"]
    if entry not in files or not entry.endswith(".html"):
        raise SystemExit("Missing declared HTML entry")
    for relative, expected in files.items():
        part = Path(relative)
        if part.is_absolute() or ".." in part.parts:
            raise SystemExit("Invalid input path")
        path = inputs / key / part
        if path.is_symlink() or not path.is_file():
            raise SystemExit("Missing regular input")
        path.resolve().relative_to((inputs / key).resolve())
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise SystemExit("Input identity mismatch")
    source = inputs / key / entry
    width, height = request["width"], request["height"]
    if not isinstance(width, int) or not isinstance(height, int):
        raise SystemExit("Viewport must contain integers")
    if not (320 <= width <= 1600 and 400 <= height <= 2200):
        raise SystemExit("Viewport outside bounded range")
    screenshot = output / (key + ".png")
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="chrome-", dir=output) as profile:
        argv = [
            browser, "--headless", "--disable-gpu", "--disable-dev-shm-usage",
            "--disable-background-networking", "--disable-sync", "--no-first-run",
            "--no-default-browser-check", "--hide-scrollbars",
            "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost",
            "--force-device-scale-factor=1", "--virtual-time-budget=800",
            "--user-data-dir=" + profile, f"--window-size={width},{height}",
            "--screenshot=" + str(screenshot), "--dump-dom", source.as_uri(),
        ]
        try:
            result = subprocess.run(argv, capture_output=True, text=True, timeout=45)
        except subprocess.TimeoutExpired as error:
            def text(value):
                return value.decode(errors="replace") if isinstance(value, bytes) else value or ""
            result = subprocess.CompletedProcess(argv, 124, text(error.stdout), text(error.stderr) + "\nRenderer timed out after 45 seconds\n")
    (output / (key + ".dom.html")).write_text(result.stdout)
    (output / (key + ".stderr.txt")).write_text(result.stderr)
    item = {
        **request, "exit_code": result.returncode,
        "seconds": round(time.monotonic() - started, 3),
        "image_sha256": hashlib.sha256(screenshot.read_bytes()).hexdigest()
        if screenshot.is_file() else None,
        "dom_sha256": hashlib.sha256(result.stdout.encode()).hexdigest(),
    }
    record["requests"].append(item)
    (output / "manifest.json").write_text(json.dumps(record, indent=2) + "\n")
    if result.returncode != 0 or not screenshot.is_file():
        raise SystemExit("Browser rendering failed for " + key)
print(json.dumps(record, indent=2))
