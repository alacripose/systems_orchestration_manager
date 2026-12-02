"""Read the family's own kit-audit probe — the gater the owner told Buffy to write.

The owner: *"the gater was already something implemented, it was a cua driver probe in the family that
I told buffy to make to ensure that it didn't do work outside of the devkit"*.

The probe census found 26 probes in `civilian-restore/probes/`, and three names are about exactly
this job:

    kit_audit_check.py          <- audits a kit
    freebuff_driver_acts.py     <- audits what a Freebuff driver did
    family_ledger_containment.py <- contains a ledger

`kit_audit_check.py` is the candidate: a probe that checks whether an agent's acts went through the
kit is a gater in the precise sense the owner means. This reads it in full — not a summary, because
the point is to know what it gates and how it refuses.

Reading a probe is a file read, so it goes through the kit's ticketed carrier like every other family
read.

    python probes/read_kit_gate.py --ticket <ticket> --receipt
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

TARGETS = ("/home/alacrity/civilian-restore/probes/kit_audit_check.py",
           "/home/alacrity/civilian-restore/probes/freebuff_driver_acts.py")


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
    reads: dict[str, dict] = {}
    for path in TARGETS:
        # One file at a time, whole file: a gate's logic is in its middle, not its head.
        run = debian.run(f"wc -l {path} 2>/dev/null; cat {path} 2>/dev/null", ticket=args.ticket)
        body = run.get("stdout") or ""
        reads[path] = {"state": run.get("state"), "body": body,
                       "bytes": len(body.encode("utf-8")),
                       "driver_task": run.get("driver_task")}

    report = {"schema": "popit.read-kit-gate/1", "reads": reads, "targets": list(TARGETS)}
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    for path, row in reads.items():
        print(f"\n  === {path}  ({row['state']}, {row['bytes']} bytes) ===")
        print(row["body"][:5000])
    print(f"\n  digest: {report['digest']}")

    if args.receipt:
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/read-kit-gate.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="read-kit-gate", files=len(reads), digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'read-kit-gate.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
