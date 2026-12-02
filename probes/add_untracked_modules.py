"""Add the three untracked kit modules to the branch, so a clone can actually import the devkit.

The owner chose *"Commit the three modules to the branch"*. The finding is in
`reports/kit-tracking-gap.json`, and it is the reason the pushed tests could not run:

    tracked in main: 9      on the machine: 10      office pin: 12
    UNTRACKED BUT RUNNING: debian.py (5983 B), ledger.py (11052 B), surface.py (6771 B)

`main`'s `dispatch.py` does `from . import surface` and `surface.py` is not in git, so a fresh clone
of popit-shell cannot import its own devkit. The PR therefore has to carry them or it fixes a file
that is not there.

## The read problem, and how it is solved without guessing

The driver caps its stdout at **8000 bytes per call**, which is smaller than two of the three files.
So each module is read in byte ranges across separate `Debian.run` calls, and the reassembled length is
checked against `wc -c` on the machine. A reassembly that does not match the on-disk size is refused,
because a truncated source file committed to git is worse than an absent one: it looks complete.

## What is NOT done

The files are committed **as they run on the machine**, unmodified. This probe does not reformat them,
add a header, or reconcile them against `main`'s older copies of files that do exist. Reconciling
`dispatch.py` main-vs-machine is a separate question with its own diff, and mixing it in would make
the PR unreviewable.

    python probes/add_untracked_modules.py --ticket <ticket> --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit import pin  # noqa: E402

SHELL = pathlib.Path(pin.SOURCE).parents[1]
if SHELL.is_dir() and str(SHELL) not in sys.path:
    sys.path.insert(0, str(SHELL))

from devkit.debian import Debian  # noqa: E402
from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
WORKTREE = OWN / "runlogs" / "publish" / "popit-shell-worktree"
STAGE = OWN / "runlogs" / "publish" / "popit-shell-interlock"
MODULES = ("debian.py", "ledger.py", "surface.py")
MACHINE_KIT = "/srv/popit-shell/tools/cua_devkit"
BRANCH = "fix/ledger-record-lock"


def git(*args: str) -> dict:
    proc = subprocess.run(["git", *args], cwd=str(WORKTREE), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=300)
    return {"exit": proc.returncode, "out": (proc.stdout or "").strip(),
            "err": (proc.stderr or "").strip()[:400]}


def read_module(debian: Debian, ticket: str, name: str) -> dict:
    """Read one module as **base64**, in ranges, and verify the reassembly against the on-disk size.

    Plain text over the driver loses bytes at every chunk boundary: the previous version reassembled
    5979 of 5983 bytes for `debian.py`, 10833 of 11052 for `ledger.py` and 6767 of 6771 for
    `surface.py` — each short by a few bytes, which is the driver trimming trailing whitespace and
    newlines from each chunk's stdout. A source file committed with its trailing newlines removed is
    subtly broken, so the transfer is base64 and the newlines are validated instead of lost.
    """
    size_run = debian.run(f"wc -c < {MACHINE_KIT}/{name}", ticket=ticket)
    try:
        size = int((size_run.get("stdout") or "0").strip().split()[0])
    except (ValueError, IndexError):
        return {"name": name, "state": "size-unreadable", "text": ""}

    # base64 expands 3 bytes to 4 characters, so a 2600-byte source span is ~3468 characters — under
    # the driver's 8000-byte stdout cap with room to spare.
    span = 2600
    chunks: list[str] = []
    start = 0
    while start < max(size, 1):
        piece = debian.run(f"tail -c +{start + 1} {MACHINE_KIT}/{name} | head -c {span} | base64 -w0",
                           ticket=ticket)
        text = (piece.get("stdout") or "").strip()
        if not text:
            break
        chunks.append(text)
        start += span
        if start > 2_000_000:
            break

    import base64
    try:
        body = base64.b64decode("".join(chunks)).decode("utf-8")
    except Exception as error:  # noqa: BLE001 - the refusal is the record
        return {"name": name, "state": f"decode-failed: {type(error).__name__}",
                "byte_length": 0, "on_disk": size, "text": ""}

    byte_length = len(body.encode("utf-8"))
    return {"name": name, "state": "held" if byte_length == size else "truncated",
            "byte_length": byte_length, "on_disk": size, "text": body}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ticket", default="")
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    if not args.ticket:
        print("  a ticket is required for a Debian act; run probes/axis_ticket.py first")
        return 2

    ledger = Ledger(OWN)
    debian = Debian(ledger)
    dispatch = Dispatch(OWN, ledger)

    reads = [read_module(debian, args.ticket, name) for name in MODULES]
    truncated = [row["name"] for row in reads if row["state"] != "held"]
    for row in reads:
        print(f"  {row['name']:14s} {row.get('byte_length', 0):>7} / {row.get('on_disk', 0):>7} "
              f"bytes  {row['state']}")

    if truncated:
        print(f"\n  refused: {truncated} did not reassemble to their on-disk size; "
              f"a truncated source file must not be committed")
        record = {"schema": "popit.add-untracked/1", "reads": [
            {k: v for k, v in row.items() if k != "text"} for row in reads],
            "state": "refused", "truncated": truncated}
        record["digest"] = digest(record)
        dispatch.call("write_file", {"path": f"{BASE}/reports/add-untracked.json",
                                     "content": json.dumps(record, indent=2) + "\n"})
        return 1

    # Write them into the worktree and commit on the same branch.
    copied = []
    for row in reads:
        target = WORKTREE / "tools" / "cua_devkit" / row["name"]
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(row["text"], encoding="utf-8")
        copied.append({"name": row["name"], "bytes": target.stat().st_size,
                       "matches_machine": target.stat().st_size == row["on_disk"]})
        # Keep a copy in the stage too, so the staged tree stays the reviewable artifact.
        staged = STAGE / "tools" / "cua_devkit" / row["name"]
        staged.parent.mkdir(parents=True, exist_ok=True)
        staged.write_text(row["text"], encoding="utf-8")

    steps = []
    steps.append({"step": "status", **git("status", "--short")})
    steps.append({"step": "add", **git("add", "--", *[f"tools/cua_devkit/{name}"
                                                      for name in MODULES])})
    message = ("devkit: track ledger.py, surface.py and debian.py\n\n"
               "These three modules run on the Debian machine and are imported by the rest of the\n"
               "kit, but were never committed. main's dispatch.py does `from . import surface`, so a\n"
               "fresh clone of popit-shell could not import its own devkit at all.\n\n"
               "Committed byte-for-byte as they run on the machine, unmodified. Reconciling main's\n"
               "older dispatch.py against the machine copy is a separate diff and is not mixed in.\n\n"
               "Measured in projects/family_radio/reports/kit-tracking-gap.json.")
    steps.append({"step": "commit", **git("-c", "user.email=lattice@family",
                                          "-c", "user.name=Lattice",
                                          "commit", "-q", "-m", message)})
    local_head = git("rev-parse", "HEAD")["out"]
    steps.append({"step": "push", **git("push", "--force-with-lease", "-u", "origin", BRANCH)})
    remote = git("ls-remote", "--heads", "origin", BRANCH)
    remote_head = remote["out"].split()[0] if remote["out"] else ""
    steps.append({"step": "verify-remote", **remote})
    pushed = bool(remote_head) and remote_head == local_head and steps[-2]["exit"] == 0

    record = {"schema": "popit.add-untracked/1",
              "modules": copied, "steps": steps,
              "local_head": local_head, "remote_head": remote_head,
              "pushed": pushed,
              "state": "held" if pushed else "refused"}
    record["digest"] = digest({k: v for k, v in record.items() if k != "digest"})

    for step in steps:
        print(f"  {step['step']:14s} exit={step['exit']}  {(step['out'] or step['err'])[:110]}")
    print(f"\n  local head:  {local_head[:12]}")
    print(f"  remote head: {remote_head[:12]}")
    print(f"  pushed: {pushed}")
    print(f"  digest: {record['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/add-untracked.json",
                                     "content": json.dumps(record, indent=2) + "\n"})
        ledger.record("act", code="add-untracked", pushed=pushed, modules=len(copied),
                      digest=record["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'add-untracked.json'}")
    return 0 if pushed else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
