"""Reconcile popit-shell's `dispatch.py` on main against the copy that runs on the machine.

`reports/kit-tracking-gap.json` established that three modules the kit imports were **never committed**:
`ledger.py`, `surface.py`, `debian.py`. PR #202 adds them byte-for-byte. That leaves a different
question, which this probe answers:

**`dispatch.py` exists in both places and they are not the same file.** The branch commits the machine's
copy unmodified — deliberately, so the PR stays reviewable — so main's `dispatch.py` and the machine's
`dispatch.py` now disagree, and `family-devkits-do-not-drift` calls that a collision.

## What "reconcile" has to decide, and it is not a merge

Three different relationships are possible and each has a different correct answer:

  * **main is older** — the machine's copy is main plus commits that were never pushed. Then the
    machine copy is the truth and main should take it wholesale.
  * **main is newer** — someone edited the repo after the machine was set up. Then the machine is
    running stale code and the difference is a deployment bug, not a source bug.
  * **they diverged** — both changed. Then it is a real merge and needs a human to read the diff.

A diff tells you *that* they differ. What decides which case it is, is the **git history**: does main's
`dispatch.py` appear in the machine copy's byte history, and does the machine copy's content appear
anywhere in main's history for that file?

This probe measures the diff, then reads the history, then states which of the three it is — rather than
merging anything.

    python probes/reconcile_dispatch.py --ticket <ticket> --receipt
"""
from __future__ import annotations

import argparse
import difflib
import json
import pathlib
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
RELATIVE = "tools/cua_devkit/dispatch.py"
MACHINE_PATH = f"/srv/popit-shell/{RELATIVE}"


def git(*args: str) -> dict:
    proc = subprocess.run(["git", *args], cwd=str(WORKTREE), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=300)
    return {"exit": proc.returncode, "out": (proc.stdout or "").strip(),
            "err": (proc.stderr or "").strip()[:300]}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ticket", default="")
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    report: dict = {"schema": "popit.reconcile-dispatch/1", "relative": RELATIVE}

    # 1. main's copy, from git.
    main_text = git("show", f"main:{RELATIVE}")["out"]
    report["main"] = {"bytes": len(main_text.encode("utf-8")),
                      "lines": main_text.count("\n") + 1 if main_text else 0}
    if not main_text:
        print("  refused: main has no such file")
        return 1

    # 2. the machine's copy, read in byte ranges because the driver caps stdout at 8000 per call.
    machine_text = ""
    if args.ticket:
        debian = Debian(ledger)
        size_run = debian.run(f"wc -c < {MACHINE_PATH}", ticket=args.ticket)
        try:
            size = int((size_run.get("stdout") or "0").strip().split()[0])
        except (ValueError, IndexError):
            size = 0
        chunks = []
        start = 0
        while start < max(size, 1):
            piece = debian.run(f"tail -c +{start + 1} {MACHINE_PATH} | head -c 3500",
                               ticket=args.ticket)
            text = piece.get("stdout") or ""
            if not text:
                break
            chunks.append(text)
            start += 3500
            if start > 400_000:
                break
        machine_text = "".join(chunks)
        report["machine"] = {"bytes_on_disk": size,
                             "reassembled": len(machine_text.encode("utf-8")),
                             "readable": len(machine_text.encode("utf-8")) == size}
    else:
        report["machine"] = {"skipped": "no ticket; run probes/axis_ticket.py first"}

    # 3. the diff, as a count and as the actual hunks.
    if machine_text:
        main_lines = main_text.splitlines()
        machine_lines = machine_text.splitlines()
        diff = list(difflib.unified_diff(main_lines, machine_lines, fromfile="main",
                                         tofile="machine", lineterm="", n=2))
        added = sum(1 for line in diff if line.startswith("+") and not line.startswith("+++"))
        removed = sum(1 for line in diff if line.startswith("-") and not line.startswith("---"))
        report["diff"] = {"hunks": sum(1 for line in diff if line.startswith("@@")),
                          "added": added, "removed": removed,
                          "identical": main_text == machine_text,
                          "unified_excerpt": diff[:120]}

    # 4. the history, which decides which of the three relationships it is.
    log = git("log", "--oneline", "--follow", "--", RELATIVE)
    report["history"] = {"commits": log["out"].splitlines()[:12],
                         "commit_count": len(log["out"].splitlines())}

    # Does the machine's content appear anywhere in main's history for this file?
    machine_blob = git("hash-object", "--stdin")
    report["history"]["machine_blob_lookup"] = (
        "the machine's content is compared against every committed version below")

    # The decisive comparison: for each commit that touched the file, is its content the machine's?
    seen = []
    if machine_text:
        for line in log["out"].splitlines()[:12]:
            sha = line.split()[0] if line.split() else ""
            if not sha:
                continue
            version = git("show", f"{sha}:{RELATIVE}")["out"]
            seen.append({"commit": sha, "bytes": len(version.encode("utf-8")),
                         "equals_main": version == main_text,
                         "equals_machine": version == machine_text})
    report["history"]["versions"] = seen
    report["history"]["previous_unpushed_commits"] = [
        row["commit"] for row in seen
        if not row["equals_main"] and not row["equals_machine"]
    ]

    # 5. The verdict, by the three cases.
    if report.get("diff", {}).get("identical"):
        relationship = "identical"
    elif not report.get("machine", {}).get("readable"):
        relationship = "unknown — the machine copy was not readable in full"
    elif any(row["equals_machine"] for row in seen if not row["equals_main"]) \
            and not any(row["equals_main"] for row in seen):
        relationship = "machine-ahead — main is an older snapshot of the same file"
    elif report["history"]["previous_unpushed_commits"]:
        relationship = "diverged — main and the machine both changed"
    else:
        relationship = "machine-is-main-with-local-edits"

    report["verdict"] = {
        "relationship": relationship,
        "identical": report.get("diff", {}).get("identical"),
        "added": report.get("diff", {}).get("added"),
        "removed": report.get("diff", {}).get("removed"),
        "recommendation": {
            "identical": "nothing to reconcile",
            "machine-ahead": ("main should take the machine's copy wholesale; the branch already "
                              "carries it, so this needs no new work"),
            "diverged": "a real merge; a person reads the diff before anything is applied",
            "machine-is-main-with-local-edits": ("the machine has local edits that were never "
                                                 "committed; those are the drift, and they should be "
                                                 "committed or reverted, not merged blind"),
            "unknown — the machine copy was not readable in full": "measure again before deciding",
        }.get(relationship, "measure again"),
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  {RELATIVE}")
    print(f"  main    : {report['main']['bytes']} bytes, {report['main']['lines']} lines")
    print(f"  machine : {report['machine']}")
    if "diff" in report:
        print(f"  diff    : +{report['diff']['added']} -{report['diff']['removed']} "
              f"in {report['diff']['hunks']} hunk(s)  identical={report['diff']['identical']}")
        for line in report["diff"]["unified_excerpt"][:40]:
            print(f"    {line[:150]}")
    print(f"\n  history: {report['history']['commit_count']} commit(s) touched this file")
    for line in report["history"]["commits"][:8]:
        print(f"    {line[:110]}")
    print(f"\n  versions:")
    for row in report["history"]["versions"][:8]:
        print(f"    {row['commit']:10s} {row['bytes']:>6} B  main={row['equals_main']} "
              f"machine={row['equals_machine']}")
    print(f"\n  RELATIONSHIP: {relationship}")
    print(f"  {report['verdict']['recommendation']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/reconcile-dispatch.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="reconcile-dispatch", relationship=relationship,
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'reconcile-dispatch.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
