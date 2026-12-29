"""Kiln 03. A single local ledger for the trusted outbound adapter."""
import argparse
from contextlib import closing
import json
import os
from pathlib import Path
import re
import sqlite3
import time

LANES = ("org", "review", "go", "loom", "probe", "integration", "handover")
OUTCOMES = ("returned", "failed", "unknown")
DISPOSITIONS = ("delivered", "stopped", "unknown")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def identifier(value):
    require(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.:-]{0,159}", value), "invalid ID")
    return value


def snapshot(db, export=False):
    limits = dict(db.execute("SELECT * FROM limits").fetchone())
    counts = dict.fromkeys(LANES, 0)
    counts.update(db.execute("""
        SELECT lane, COUNT(*) FROM debits JOIN tasks USING(task) GROUP BY lane
    """))
    charged = sum(counts.values())
    remaining = limits["attempts"] - charged
    protected = {k: max(0, limits[k] - counts[k]) for k in ("integration", "handover")}
    shared = remaining - sum(protected.values())
    require(shared >= 0, "ledger inconsistent")
    result = dict(**limits, lanes=counts, charged=charged, remaining=remaining,
                  protected=protected, shared=shared,
                  coordination=db.execute("SELECT COALESCE(SUM(n),0) FROM overhead").fetchone()[0],
                  pending=db.execute("SELECT COUNT(*) FROM debits WHERE outcome IS NULL").fetchone()[0],
                  active=db.execute("SELECT COUNT(*) FROM tasks WHERE disposition IS NULL").fetchone()[0])
    if export:
        for table in ("tasks", "debits", "overhead"):
            result[table] = [dict(r) for r in db.execute(f"SELECT * FROM {table} ORDER BY rowid")]
    return result


def apply(db, root, args):
    now = int(time.time())
    action = args.action
    if action == "init":
        db.execute("""CREATE TABLE limits (
            started INTEGER, until INTEGER, attempts INTEGER, integration INTEGER, handover INTEGER)""")
        db.execute("""CREATE TABLE tasks (
            task TEXT PRIMARY KEY, lane TEXT, cap INTEGER, claimed INTEGER, disposition TEXT, closed INTEGER)""")
        db.execute("""CREATE TABLE debits (
            attempt TEXT PRIMARY KEY, task TEXT REFERENCES tasks(task), charged INTEGER, outcome TEXT,
            finished INTEGER)""")
        db.execute("CREATE TABLE overhead (batch TEXT PRIMARY KEY, n INTEGER, recorded INTEGER)")
        db.execute("INSERT INTO limits VALUES(?,?,?,?,?)",
                   (now, now + args.hours * 3600, args.attempts, args.integration, args.handover))
    if action == "claim":
        task, lane = identifier(args.task), args.lane
        require(1 <= args.cap <= 3600, "invalid task cap")
    if action == "debit":
        task = identifier(args.task)
        row = db.execute("SELECT lane,cap FROM tasks WHERE task=? AND disposition IS NULL", (task,)).fetchone()
        require(row, "missing or closed task")
        lane, cap = row
        used = db.execute("SELECT COUNT(*) FROM debits WHERE task=?", (task,)).fetchone()[0]
        require(used < cap, "task cap reached")
    if action in ("claim", "debit"):
        state = snapshot(db)
        require(not any(os.path.lexists(root / flag) for flag in ("STOP", "BLOCKED", "COMPLETE")),
                "campaign stopped")
        require(state["started"] <= now < state["until"], "outside campaign window")
        require(state["shared"] + state["protected"].get(lane, 0) > 0, "lane exhausted")
        if action == "claim":
            db.execute("INSERT INTO tasks(task,lane,cap,claimed) VALUES(?,?,?,?)", (task, lane, args.cap, now))
            return dict(task=task, lane=lane, until=state["until"], cap=args.cap)
        attempt = identifier(args.attempt)
        db.execute("INSERT INTO debits(attempt,task,charged) VALUES(?,?,?)", (attempt, task, now))
        return dict(attempt=attempt, task=task, lane=lane, ordinal=used + 1, until=state["until"])
    if action == "finish":
        changed = db.execute("""UPDATE debits SET outcome=?,finished=?
            WHERE attempt=? AND outcome IS NULL""", (args.outcome, now, identifier(args.attempt)))
        require(changed.rowcount == 1, "absent or already settled debit")
    if action == "close":
        task = identifier(args.task)
        pending, returned = db.execute("""SELECT COUNT(*) FILTER (WHERE outcome IS NULL),
            COUNT(*) FILTER (WHERE outcome='returned') FROM debits WHERE task=?""", (task,)).fetchone()
        require(not pending, "settle pending debits first")
        require(args.disposition != "delivered" or returned, "no returned attempt")
        changed = db.execute("""UPDATE tasks SET disposition=?,closed=?
            WHERE task=? AND disposition IS NULL""", (args.disposition, now, task))
        require(changed.rowcount == 1, "absent or already closed task")
    if action == "coordination":
        require(args.count > 0, "invalid overhead count")
        db.execute("INSERT INTO overhead VALUES(?,?,?)", (identifier(args.batch), args.count, now))
    return snapshot(db, action == "export")


def run(args):
    root = args.control
    if args.action == "init":
        require(1 <= args.hours <= 120 and 1 <= args.attempts <= 3600, "invalid campaign envelope")
        require(0 < args.integration and 0 < args.handover and
                args.integration + args.handover < args.attempts, "invalid protected amounts")
        root.mkdir(mode=0o700, exist_ok=True)
    require(root.is_dir() and not root.is_symlink() and root.stat().st_uid == os.geteuid()
            and not root.stat().st_mode & 0o077, "need a private control directory")
    path = root / "budget.sqlite3"
    if args.action == "init":
        os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
    require(path.is_file() and not path.is_symlink(), "missing ledger")
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=rw", uri=True, timeout=15)) as db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA synchronous=FULL")
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("BEGIN IMMEDIATE")
        result = apply(db, root, args)
        db.commit()  # Never hand the caller a permit until it is durable.
        return result


def parse(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    def command(name):
        p = actions.add_parser(name)
        p.add_argument("control", type=Path)
        return p
    init = command("init")
    init.add_argument("--attempts", type=int, default=3600)
    init.add_argument("--hours", type=int, default=120)
    init.add_argument("--integration", type=int, default=600)
    init.add_argument("--handover", type=int, default=300)
    claim = command("claim")
    claim.add_argument("lane", choices=LANES)
    claim.add_argument("task")
    claim.add_argument("cap", type=int)
    debit = command("debit")
    debit.add_argument("task")
    debit.add_argument("attempt")
    finish = command("finish")
    finish.add_argument("attempt")
    finish.add_argument("outcome", choices=OUTCOMES)
    close = command("close")
    close.add_argument("task")
    close.add_argument("disposition", choices=DISPOSITIONS)
    overhead = command("coordination")
    overhead.add_argument("batch")
    overhead.add_argument("count", type=int)
    command("status")
    command("export")
    return parser.parse_args(argv)


if __name__ == "__main__":
    os.umask(0o077)
    try:
        print(json.dumps(run(parse()), sort_keys=True))
    except (ValueError, OSError, sqlite3.Error, OverflowError) as exc:
        raise SystemExit(f"budget denied: {exc}")
