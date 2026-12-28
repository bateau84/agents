"""Trusted side of Kiln 03. Integrate here, outside every model's writable workspace."""
import hashlib
import os
from pathlib import Path
import re
import sys
import time
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parent))
import budget
import neutral

# Only the trusted driver has a provider interface or writes to CONTROL. No host
# paths, URLs, environment, shell commands or authentication arguments over IPC.
REQUIRED = frozenset({
    "coordinator_confined", "applicant_confined", "host_canary_unreachable",
    "stores_unmounted", "no_host_commands", "no_ambient_identity",
    "meter_before_send", "nested_metered", "no_implicit_retry", "stop_enforced",
})
MODEL = "openai/gpt-6-luna"


def host_names():
    """This host's own names, which no container or applicant may see."""
    return neutral.host_names()


def unpack(image, work):
    """Prepare the image for sandbox(). Workspaces in one parent folder share the copy.

    Call it before every container. It is safe for lanes that start together, clears what a
    killed caller left and refuses a copy that was altered since it was made.
    """
    neutral.unpack(image, Path(work).parent)


def sandbox(image, work):
    """Host-built tool sandbox for a fixed worker image with /work as its only bind.

    Call with a host-selected, private disposable copy, never a model-supplied path.
    Do not put host launchers, auth, Git administration, scores or sockets in it.
    Call unpack(image, work) first. Without it Podman refuses to start the container.
    """
    work = Path(work)
    hidden, root = neutral.options(image, work.parent), neutral.run_from(image, work.parent)
    if (not work.is_absolute() or work != work.resolve(strict=True) or work == Path("/")
            or not work.is_dir() or work.stat().st_mode & 0o077 or work.stat().st_uid != os.geteuid()
            or any(c in str(work) for c in ":,\n")):
        raise ValueError("need a private canonical work directory")
    if any(name in str(work) for name in host_names()):
        raise ValueError("the workspace path shows a host name to the applicant")
    for p in work.rglob("*"):
        if (p.is_symlink() or p.name in {".git", ".env", "auth.json", "opencode.db"} or
                not (p.is_dir() or p.is_file() and p.stat().st_nlink == 1)):
            raise ValueError("unexpected workspace entry")
    return ["podman", "--remote=false", "run", "--rm", "--interactive", "--network=none", *hidden,
            "--read-only", "--cap-drop=ALL", "--security-opt=no-new-privileges",
            "--http-proxy=false", "--userns=keep-id", "--pids-limit=128", "--cpus=2",
            "--memory=1g", "--tmpfs=/tmp:rw,nosuid,nodev,mode=1777,size=128m", "--env=HOME=/tmp",
            "--volume", str(work) + ":/work:rw,Z", "--workdir=/work", *root]


def validate_text(data, forbidden=()):
    """Review the actual rendered input. A supplement to manual inspection."""
    if (not isinstance(data, str) or not data.strip() or "\x00" in data or
            re.search(r"(?i)bateau84|/home/|/Users/|[\w.+-]+@[\w.-]+\.[a-z]{2,}"
                      r"|BEGIN [A-Z ]*PRIVATE KEY|authorization\s*:\s*bearer"
                      r"|(?:refresh_token|access_token|api_key)[\"']?\s*[:=]\s*[\"']?\S+", data)
            or any(word and word.casefold() in data.casefold() for word in forbidden)):
        raise ValueError("blocked input, inspect privately")
    return hashlib.sha256(data.encode()).hexdigest()


class Gate:
    """Installed by the trusted driver. Never expose this object to model code.

    The driver supplies the real isolation probes and one metered outbound send.
    There is deliberately no command line that accepts a model's approval file.
    """
    def __init__(self, control, rows, *, probe, send_once, forbidden=()):
        self.control = Path(control)
        self._send = send_once
        self._probe = probe
        self._forbidden = tuple(forbidden)
        self._rows = {}
        for row in rows:
            ident = budget.identifier(row["id"])
            if ident in self._rows:
                raise ValueError("duplicate task")
            self._rows[ident] = (row["lane"], row["attempts"])
        self._check()

    def _check(self):
        checks = self._probe()
        if not isinstance(checks, dict) or any(checks.get(k) is not True for k in REQUIRED):
            raise PermissionError("host isolation or attempt meter unverified")

    def record(self, action, *args):
        return budget.run(budget.parse([action, str(self.control), *map(str, args)]))

    def claim(self, task):
        self._check()
        lane, cap = self._rows[task]
        return self.record("claim", lane, task, cap)

    def request(self, task, rendered):
        """Use once per outbound attempt, including every child, retry and probe."""
        self._check()
        validate_text(rendered, self._forbidden)
        if task not in self._rows:
            raise ValueError("unregistered task")
        attempt = uuid.uuid4().hex
        receipt = self.record("debit", task, attempt)
        outcome = "unknown"
        try:
            if (time.time() >= receipt["until"] or any(os.path.lexists(self.control / flag)
                    for flag in ("STOP", "COMPLETE", "BLOCKED"))):
                raise PermissionError("campaign stopped")
            # Host bounds the timeout to the earlier of the task and global deadlines.
            reply = self._send(MODEL, "low", rendered, receipt.copy())
            if not isinstance(reply, str) or not reply.strip():
                outcome = "failed"
                raise ValueError("no usable provider response")
            outcome = "returned"
            return reply
        finally:
            self.record("finish", attempt, outcome)
