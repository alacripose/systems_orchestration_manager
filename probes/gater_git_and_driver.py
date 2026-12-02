"""Was the project gater deleted, or does it live inside a running service?

The first pass found **no** gate-named file and **no** caller of `surface.admit` / dual-signature on
the family side — but eight CUA services are active and running, including
`popit-driver.service` described as *"Popit CUA driver on the family's secure TLS surface
(ed25519 + blake3)"*. That is the signing machinery, so the gater is likely not a separate file at
all: it is a mode of the driver, and the question is whether anything *asks* it.

Three checks, because "dropped on restart" and "never called" are different failures:

  1. **git**: does the family's history contain a gater that was deleted? A dropped file leaves a
     commit; a restarted PC does not erase git history.
  2. **the driver's own surface**: what actions does `popit-driver` accept, and is there a
     gate/dual-sign action among them?
  3. **the caller**: who invokes the driver with a project path? If nothing does, the gate can exist
     and never be reached — which would explain this session exactly.

    python probes/gater_git_and_driver.py --ticket <ticket>
"""
from __future__ import annotations

import argparse
import json
import pathlib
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


def git_history(debian: Debian, ticket: str) -> dict:
    """A deleted gate leaves a commit. Look for it in the family's own repositories."""
    # The shell's history, for any path containing a gate/dual name, including deletions.
    deleted = debian.run(
        "cd /srv/popit-shell 2>/dev/null && git log --all --diff-filter=D --name-only "
        "--pretty=format:'%h %ad %s' --date=short 2>/dev/null "
        "| grep -iE 'gater|dual|sign.*gate|gate.*sign' | head -20", ticket=ticket)
    added = debian.run(
        "cd /srv/popit-shell 2>/dev/null && git log --all --diff-filter=A --name-only "
        "--pretty=format:'%h %s' 2>/dev/null "
        "| grep -iE 'gater|dual' | head -20", ticket=ticket)
    commits = debian.run(
        "cd /srv/popit-shell 2>/dev/null && git log --all --oneline 2>/dev/null "
        "| grep -iE 'gater|dual.?sign|gate' | head -20", ticket=ticket)
    return {"deleted_paths": (deleted.get("stdout") or "").strip().splitlines()[:20],
            "added_paths": (added.get("stdout") or "").strip().splitlines()[:20],
            "commits": (commits.get("stdout") or "").strip().splitlines()[:20]}


def driver_surface(debian: Debian, ticket: str) -> dict:
    """What does the running driver accept, and does it carry a gate action?"""
    unit = debian.run("systemctl cat popit-driver.service 2>/dev/null | head -30", ticket=ticket)
    status = debian.run("systemctl status popit-driver.service --no-pager -n 8 2>/dev/null "
                        "| head -20", ticket=ticket)
    tools = debian.run("popit-call tools.list '{}' 2>&1 | head -c 2500", ticket=ticket)
    return {"unit": (unit.get("stdout") or "")[:1500],
            "status": (status.get("stdout") or "")[:1200],
            "tools_list": (tools.get("stdout") or "")[:2500],
            "tools_state": tools.get("state")}


def callers(debian: Debian, ticket: str) -> dict:
    """Who invokes a family-project write through the driver, and is a signature demanded?"""
    # The kit itself is the caller shape: does the pinned dispatch ever pass signers to a write?
    findings = debian.run(
        "grep -rn 'signers\\|dual_signature\\|require.*sign' /srv/popit-shell/tools/cua_devkit/*.py "
        "2>/dev/null | head -20", ticket=ticket)
    gate_on_write = debian.run(
        "grep -rn -A6 'def _write_file' /srv/popit-shell/tools/cua_devkit/dispatch.py 2>/dev/null "
        "| head -20", ticket=ticket)
    return {"signer_refs_in_family_kit": (findings.get("stdout") or "").strip().splitlines()[:20],
            "family_kit_write_file": (gate_on_write.get("stdout") or "").strip().splitlines()[:20]}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ticket", default="")
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    if not args.ticket:
        print("  a ticket is required for a Debian act; run probes/axis_ticket.py first")
        return 2

    ledger = Ledger(OWN)
    debian = Debian(ledger)
    report = {"schema": "popit.gater-history/1",
              "git": git_history(debian, args.ticket),
              "driver": driver_surface(debian, args.ticket),
              "callers": callers(debian, args.ticket)}
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print("  === git: a deleted gate leaves a commit ===")
    for key in ("deleted_paths", "added_paths", "commits"):
        rows = report["git"][key]
        print(f"  {key}: {len(rows)}")
        for line in rows[:6]:
            print(f"    {line[:150]}")
    print("\n  === the running driver's tools ===")
    print(f"  tools_state: {report['driver']['tools_state']}")
    print(f"  {report['driver']['tools_list'][:900]}")
    print("\n  === does the family kit demand a signature on a write? ===")
    for line in report["callers"]["family_kit_write_file"][:12]:
        print(f"    {line[:150]}")
    print(f"  signer references: {len(report['callers']['signer_refs_in_family_kit'])}")
    for line in report["callers"]["signer_refs_in_family_kit"][:8]:
        print(f"    {line[:150]}")
    print(f"\n  digest: {report['digest']}")

    if args.receipt:
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/gater-history.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="gater-history",
                      deleted=len(report["git"]["deleted_paths"]),
                      signer_refs=len(report["callers"]["signer_refs_in_family_kit"]))
        print(f"  receipt: {PROJECT / 'reports' / 'gater-history.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
