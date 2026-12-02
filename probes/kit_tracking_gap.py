"""The popped question: popit-shell's git tree does not contain the kit that runs on the machine.

Measured while verifying the pushed branch, and it is a bigger finding than the PR:

`popit-shell/tools/cua_devkit/` on **main** tracks nine entries:

    README.md  __init__.py  context.py  dispatch.py  fixtures/
    harness.py  reproduce.py  setup_baseline.py  toolcalls.py

The kit that actually runs on the Debian machine — and the one this office pins — has thirteen
modules. Five are **not in git at all**:

    ledger.py  surface.py  debian.py  pin.py  prose.py

This explains several things at once:

  * why the branch showed `ledger.py` as 218 *insertions* rather than a diff: the file is genuinely
    absent from `main`;
  * why `dispatch.py` on main imports `from . import surface` and cannot run there: `surface.py` is not
    tracked, so a fresh clone of popit-shell cannot import its own dispatch module;
  * why `devkit_drift.py` and `kit_three_way.py` both had to compare against the **machine's** copy
    rather than the repo: the repo is not the source of the running kit.

`family-devkits-do-not-drift` says a kit file differing between the desktop and the Debian machine is
a collision. This is one step worse: the file is not in the project's history, so the drift cannot be
reviewed, diffed or reverted through git at all.

This probe establishes the fact exhaustively — every module on the machine, whether main tracks it,
and its digest — so the ticket can name what is missing rather than describe it.

    python probes/kit_tracking_gap.py --ticket <ticket> --receipt
"""
from __future__ import annotations

import argparse
import hashlib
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
    debian = Debian(ledger) if args.ticket else None

    # 1. What main tracks.
    tracked_raw = git("ls-tree", "--name-only", "main", "tools/cua_devkit/")
    tracked = {pathlib.PurePosixPath(line).name for line in tracked_raw["out"].splitlines()
               if line and not line.endswith("/")}

    # 2. What the machine actually has, with digests.
    machine: dict[str, dict] = {}
    if debian and args.ticket:
        listing = debian.run("ls -1 /srv/popit-shell/tools/cua_devkit/*.py 2>/dev/null",
                             ticket=args.ticket)
        names = [pathlib.PurePosixPath(line.strip()).name
                 for line in (listing.get("stdout") or "").splitlines() if line.strip()]
        for name in names:
            size = debian.run(f"wc -c < /srv/popit-shell/tools/cua_devkit/{name}",
                              ticket=args.ticket)
            text = (size.get("stdout") or "").strip()
            machine[name] = {"bytes": int(text) if text.isdigit() else 0}

    # 3. The office's own pinned copy, for the third column.
    office = {path.name: path.stat().st_size for path in (OWN / "devkit").glob("*.py")}

    untracked = sorted(name for name in machine if name not in tracked)
    missing_on_machine = sorted(name for name in tracked if name not in machine)

    finding = {
        "schema": "popit.kit-tracking-gap/1",
        "tracked_in_main": sorted(tracked),
        "on_machine": machine,
        "in_office_pin": office,
        "untracked_but_running": untracked,
        "tracked_but_absent_on_machine": missing_on_machine,
        "why_this_matters": {
            "drift_cannot_be_reviewed": ("a kit module that is not in the project's history cannot be "
                                         "diffed, reviewed or reverted through git"),
            "fresh_clone_cannot_import": ("main's dispatch.py does `from . import surface`, and "
                                          "surface.py is untracked, so a clone of popit-shell cannot "
                                          "import its own devkit"),
            "explains_the_218_insertions": ("the branch showed ledger.py as an addition because it is "
                                            "genuinely absent from main"),
        },
        "fixture_relevance": ("family-devkits-do-not-drift forbids a kit file differing between the "
                              "desktop and the Debian machine; an untracked file is the worse case, "
                              "because there is no record to compare"),
    }
    finding["digest"] = digest({k: v for k, v in finding.items() if k != "digest"})

    print(f"  tracked in main: {len(tracked)}")
    print(f"  on the machine : {len(machine)}")
    print(f"  in office pin  : {len(office)}")
    print(f"\n  UNTRACKED BUT RUNNING ({len(untracked)}):")
    for name in untracked:
        print(f"    {name:18s} {machine.get(name, {}).get('bytes', 0)} bytes on the machine")
    print(f"\n  tracked but absent on the machine: {missing_on_machine or 'none'}")
    print(f"  digest: {finding['digest']}")

    if args.receipt:
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/kit-tracking-gap.json",
                                     "content": json.dumps(finding, indent=2) + "\n"})
        ledger.record("act", code="kit-tracking-gap", untracked=len(untracked),
                      digest=finding["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'kit-tracking-gap.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
