"""Was there a project gater that demanded a dual signature before a call entered a family project?

The owner's recollection: *"there was supposed to be a cua project gater that would have asked you to
dual sign your calls into family projects but it's likely it was dropped when my PC restarted."*

That is a testable claim, and it has three parts:

  1. **The gate exists** — some module, service unit or entry point that gates calls into a family
     project on a dual signature. The kit already carries the *admission* half
     (`surface.admit`, two distinct trusted keys), so the question is whether anything ever *calls*
     it on the path into a project, rather than only on a URL a person is handed.
  2. **It was running** — a service, daemon or listener, not just a file. A restored desktop loses
     user-scope services easily.
  3. **What it gated** — which calls it covered. If it only gated surfaces (URLs), then a
     `write_file` into `projects/` never met it, which would explain this session exactly.

Measured through the kit's carrier, because the gate would live on the family side.

    python probes/project_gater.py
    python probes/project_gater.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import shlex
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

# Names the gate plausibly carries. "gater" is the owner's spelling and is searched literally.
NAMES = ("gater", "gater_", "project_gate", "cua_gate", "dual_sign", "dual-sign", "dual_signature",
         "project_gater", "gate_project")


def search_shell(debian: Debian, ticket: str) -> dict:
    """Find gate-named files and any import of the kit's surface admission on the family side."""
    pattern = "|".join(NAMES)
    find = debian.run(
        f"find /srv /home/alacrity -maxdepth 5 -type f \\( -name '*gater*' -o -name '*gate*project*' "
        f"-o -name '*project*gate*' -o -name '*dual*sign*' \\) "
        f"-not -path '*/node_modules/*' -not -path '*/.git/*' 2>/dev/null | head -40",
        ticket=ticket)
    hits = [line for line in (find.get("stdout") or "").splitlines() if line.strip()]
    graders = debian.run(
        f"grep -rln 'surface.admit\\|admit_dual\\|dual-signature\\|dual_signature\\|gater' "
        f"/srv/popit-shell --include='*.py' 2>/dev/null | head -20", ticket=ticket)
    callers = [line for line in (graders.get("stdout") or "").splitlines() if line.strip()]
    return {"find": find.get("state"), "gate_named_files": hits, "dual_sign_callers": callers}


def check_running(debian: Debian, ticket: str) -> dict:
    """A gate that survived a restart is a service, a task or a listener. Measure all three."""
    units = debian.run("systemctl list-units --all --no-legend --no-pager 2>/dev/null "
                       "| grep -iE 'gater|gate|dual|sign|devkit|cua' | head -20", ticket=ticket)
    user_units = debian.run("systemctl --user list-units --all --no-legend --no-pager 2>/dev/null "
                            "| grep -iE 'gater|gate|dual|sign|devkit' | head -12", ticket=ticket)
    procs = debian.run("ps -eo pid,comm,args --no-headers 2>/dev/null "
                       "| grep -iE 'gater|dual.?sign' | grep -v grep | head -12", ticket=ticket)
    listen = debian.run("ss -ltnp 2>/dev/null | head -25", ticket=ticket)
    return {"units": (units.get("stdout") or "").strip().splitlines()[:20],
            "user_units": (user_units.get("stdout") or "").strip().splitlines()[:12],
            "processes": (procs.get("stdout") or "").strip().splitlines()[:12],
            "listeners": (listen.get("stdout") or "").strip().splitlines()[:25]}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ticket", default="")
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    ledger = Ledger(OWN)
    debian = Debian(ledger)
    report: dict = {"schema": "popit.project-gater/1"}

    if not args.ticket:
        print("  a ticket is required for a Debian act; run probes/axis_ticket.py first")
        return 2

    report["search"] = search_shell(debian, args.ticket)
    report["running"] = check_running(debian, args.ticket)

    # The kit-side half: does anything in the pinned kit gate a *project* call, or only a surface?
    kit_dispatch = (OWN / "devkit" / "dispatch.py").read_text(encoding="utf-8")
    kit_surface = (OWN / "devkit" / "surface.py").read_text(encoding="utf-8")
    report["kit_side"] = {
        "surface_admit_defined": "def admit(" in kit_surface,
        "surface_called_in_dispatch": "surface.admit" in kit_dispatch,
        "write_file_gated_on_signature": ("dual" in kit_dispatch.split("def _write_file")[1][:600]
                                          if "def _write_file" in kit_dispatch else None),
        "guard_applies_to": "every call result via surface.guard",
        "does_guard_cover_write_file": bool(
            "surface.guard(result)" in kit_dispatch),
        "note": ("surface.guard runs on every call's RESULT and only inspects link-shaped keys, so a "
                 "write_file of a document is never asked for a signature. That is why this "
                 "session's writes met no dual-signature gate."),
    }

    report["verdict"] = {
        "gate_named_files": len(report["search"]["gate_named_files"]),
        "dual_sign_callers": len(report["search"]["dual_sign_callers"]),
        "service_units": len(report["running"]["units"]),
        "processes": len(report["running"]["processes"]),
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  gate-named files on the family side: {len(report['search']['gate_named_files'])}")
    for line in report["search"]["gate_named_files"][:8]:
        print(f"    {line}")
    print(f"  dual-sign callers: {len(report['search']['dual_sign_callers'])}")
    for line in report["search"]["dual_sign_callers"][:8]:
        print(f"    {line}")
    print(f"\n  service units matching: {len(report['running']['units'])}")
    for line in report["running"]["units"][:8]:
        print(f"    {line}")
    print(f"  processes matching: {len(report['running']['processes'])}")
    print(f"  listeners: {len(report['running']['listeners'])}")
    print(f"\n  kit side: guard covers write_file = {report['kit_side']['does_guard_cover_write_file']}")
    print(f"    {report['kit_side']['note']}")
    print(f"\n  digest: {report['digest']}")

    if args.receipt:
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/project-gater.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="project-gater", **report["verdict"])
        print(f"  receipt: {PROJECT / 'reports' / 'project-gater.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
