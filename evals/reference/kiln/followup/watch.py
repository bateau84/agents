"""Bounded Linux supervisor for a local foreground coordinator. No provider client."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import time
import uuid
from contextlib import contextmanager


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


@contextmanager
def lock(root, name):
    with (root / name).open("a") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | (fcntl.LOCK_NB if name == "controller.lock" else 0))
        yield stream.fileno()


def save(path, data):
    tmp = path.with_name("." + uuid.uuid4().hex)
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    tmp.replace(path)


def init(root, hours, attempts):
    if not 1 <= hours <= 120 or not 1 <= attempts <= 3600:
        raise ValueError("invalid campaign envelope")
    driver = root / "cycle"
    if not driver.is_file() or driver.is_symlink() or not os.access(driver, os.X_OK):
        raise ValueError("need the local executable cycle")
    budget = dict(until=int(time.time()) + hours * 3600, attempts=attempts,
                  driver=digest(driver), brief=digest(root / "MISSION.md"))
    state = root / "watch"
    state.mkdir(mode=0o700)
    save(state / "limits.json", budget)
    save(state / "reserved.json", {})


def reserve(root, key, attempts):
    """Charge the maximum before a batch starts. No refund after interruption."""
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,96}", key) or attempts <= 0:
        raise ValueError("invalid reservation")
    state = root / "watch"
    with lock(state, "budget.lock"):
        limits = json.loads((state / "limits.json").read_text())
        path = state / "reserved.json"
        ledger = json.loads(path.read_text())
        if key in ledger or terminal(root, limits):
            raise ValueError("duplicate or stopped campaign")
        if sum(ledger.values()) + attempts > limits["attempts"]:
            raise ValueError("budget exhausted")
        ledger[key] = attempts
        save(path, ledger)
        return limits["attempts"] - sum(ledger.values())


def terminal(root, limits):
    for name in ("STOP", "COMPLETE", "BLOCKED"):
        if (root / name).exists():
            return name
    if time.time() >= limits["until"]:
        return "deadline"
    if digest(root / "cycle") != limits["driver"] or digest(root / "MISSION.md") != limits["brief"]:
        return "changed supervisor inputs"
    return None


def stop(proc):
    for sig in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.killpg(proc.pid, sig)
        except ProcessLookupError:
            break
        try:
            proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            continue
        break


def launch(root, limits, seq, lease):
    """One process group per controller. The driver must wait for all of its work."""
    with (root / "watch" / f"cycle-{seq}.log").open("xb") as log:
        proc = subprocess.Popen([root / "cycle"], cwd=root, stdin=subprocess.DEVNULL, stdout=log,
                                stderr=subprocess.STDOUT, start_new_session=True, pass_fds=(lease,))
        deadline = time.monotonic() + 3 * 3600
        try:
            while proc.poll() is None:
                # The driver writes COMPLETE or BLOCKED immediately before returning.
                if (root / "STOP").exists() or time.time() >= limits["until"] or time.monotonic() >= deadline:
                    break
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    pass
        finally:
            if proc.poll() is None:
                stop(proc)
        return proc.returncode


def supervise(root):
    folder = root / "watch"
    limits = json.loads((folder / "limits.json").read_text())
    status = folder / "status.json"
    with lock(folder, "controller.lock") as lease:
        state = json.loads(status.read_text()) if status.is_file() else dict(cycles=0, stalls=0)
        while True:
            reason = terminal(root, limits)
            if reason or state["cycles"] >= 48 or state["stalls"] >= 6:
                state["reason"] = reason or "restart limit"
                save(status, state)
                return
            if time.time() < state.get("next", 0):
                time.sleep(5)
                continue
            seq = state["cycles"] + 1
            # Persist the launch first, including in case the supervisor itself is interrupted.
            state.update(cycles=seq, reason="running", stalls=state["stalls"] + 1)
            save(status, state)
            code = launch(root, limits, seq, lease)
            progress = root / "CHECKPOINT.json"
            if progress.is_file():
                mark = digest(progress)
                if mark != state.get("checkpoint"):
                    state.update(checkpoint=mark, stalls=0)
            # A provider reset can be later than the normal restart delay.
            wake = root / "WAIT_UNTIL"
            delay = min(3600, 30 * 2 ** state["stalls"])
            restart = time.time() + delay
            if wake.exists():
                when = wake.read_text().strip()
                if when.isdigit() and len(when) <= 11:
                    restart = max(restart, int(when))
            state.update(last_exit=code, next=int(restart), reason="waiting")
            save(status, state)


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    for action in ("init", "run", "reserve"):
        p = sub.add_parser(action)
        p.add_argument("root", type=Path)
        if action == "init":
            p.add_argument("--hours", type=int, default=120)
            p.add_argument("--attempts", type=int, default=3600)
        if action == "reserve":
            p.add_argument("key")
            p.add_argument("attempts", type=int)
    args = parser.parse_args()
    root = args.root.resolve()
    if args.action == "init":
        init(root, args.hours, args.attempts)
    elif args.action == "reserve":
        print(reserve(root, args.key, args.attempts))
    else:
        signal.signal(signal.SIGTERM, lambda *_: exit_signal())
        supervise(root)


def exit_signal():
    raise SystemExit(143)


if __name__ == "__main__":
    main()
