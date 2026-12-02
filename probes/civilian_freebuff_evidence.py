"""Read the freebuff evidence in civilian-restore that the owner pointed at.

The owner's correction: *"You did not check buffy's freebuff session history or the family tools...
Check the freebuff evidence in the civilian restore repository using the devkit."*

The previous probe found the paths but only counted them. This reads the files, because a path is not
evidence and the point is what the family recorded about a freebuff surface — which is the same
subject as a gate that asks for a dual signature before a call enters a family project.

Every read is a ticketed Debian act through the kit's carrier. The files are named by the previous
receipt, so nothing here is guessed:

    /home/alacrity/civilian-restore/runlogs/driver/freebuff_surface_remote.sh
    /home/alacrity/civilian-restore/runlogs/driver/debian_freebuff_probe.sh
    /home/alacrity/civilian-restore/runlogs/driver/debian_freebuff_launch.sh

    python probes/civilian_freebuff_evidence.py --ticket <ticket> --receipt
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

# Named by the buffy-evidence receipt, not invented.
FILES = ("/home/alacrity/civilian-restore/runlogs/driver/freebuff_surface_remote.sh",
         "/home/alacrity/civilian-restore/runlogs/driver/debian_freebuff_probe.sh",
         "/home/alacrity/civilian-restore/runlogs/driver/debian_freebuff_launch.sh",
         "/home/alacrity/civilian-restore/runlogs/driver/physical_debian_freebuff_launch.sh")
# The gate question, searched across the family's own records rather than by filename.
GREP = ("grep -rn -i 'gater\\|dual sign\\|dual-sign\\|sign your call\\|dual signature' "
        "/home/alacrity/civilian-restore /srv/popit-shell "
        "--include='*.md' --include='*.json' --include='*.py' --include='*.sh' 2>/dev/null "
        "| grep -v 'node_modules' | head -40")


def read_file(debian: Debian, ticket: str, path: str, limit: int = 5000) -> dict:
    run = debian.run(f"test -f {path} && head -c {limit} {path} || echo 'ABSENT: {path}'",
                     ticket=ticket)
    return {"path": path, "state": run.get("state"),
            "content": (run.get("stdout") or "")[:limit],
            "driver_task": run.get("driver_task")}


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

    files = [read_file(debian, args.ticket, path) for path in FILES]
    grep = debian.run(GREP, ticket=args.ticket)
    hits = [line for line in (grep.get("stdout") or "").splitlines() if line.strip()]

    # Also read the family's kit README and context protocol on the machine, because the office pins a
    # copy and a difference between them would be the drift the fixture forbids.
    kit_readme = read_file(debian, args.ticket,
                           "/srv/popit-shell/tools/cua_devkit/README.md", 3000)

    report = {"schema": "popit.civilian-freebuff-evidence/1",
              "files": files, "gate_grep": hits[:40],
              "gate_grep_state": grep.get("state"),
              "family_kit_readme": kit_readme,
              "reads": len(files) + 1}
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    for entry in files:
        print(f"\n  === {entry['path']}  ({entry['state']}) ===")
        print(entry["content"][:1400])
    print(f"\n  === gate-name grep across civilian-restore + popit-shell: {len(hits)} hit(s) ===")
    for line in hits[:16]:
        print(f"    {line[:190]}")
    print(f"\n  digest: {report['digest']}")

    if args.receipt:
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/civilian-freebuff-evidence.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="civilian-freebuff-evidence", files=len(files),
                      gate_hits=len(hits), digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'civilian-freebuff-evidence.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
