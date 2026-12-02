"""Read `session_account.py` — the probe that checks whether an agent's work went through the devkit.

Found by tracing, not by guessing. `civilian-restore/probes/session_account.py` line 56 reads:

    if "/cua_devkit/" in "/" + rel:

which is the shape of a check on whether an act ran through the kit. It also names

    LEDGER = POPIT / "runlogs" / "cua-devkit" / "ledger.jsonl"

so it reads the kit's own ledger and classifies each row. That is the gater the owner described:
*"a cua driver probe in the family that I told buffy to make to ensure that it didn't do work outside
of the devkit"*.

This reads the whole file and reports its own schema, its refusal codes and how it decides — so the
answer is the probe's own logic rather than my paraphrase of it.

    python probes/read_session_account.py --ticket <ticket> --receipt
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
TARGET = "/home/alacrity/civilian-restore/probes/session_account.py"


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
    run = debian.run(f"cat {TARGET}", ticket=args.ticket)
    body = run.get("stdout") or ""

    report = {"schema": "popit.session-account-read/1", "target": TARGET,
              "state": run.get("state"), "bytes": len(body.encode("utf-8")),
              "lines": body.count("\n") + 1 if body else 0,
              "source": body, "driver_task": run.get("driver_task")}
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  {TARGET}")
    print(f"  state={report['state']}  {report['bytes']} bytes  {report['lines']} lines")
    print("=" * 78)
    print(body[:9000])
    print("=" * 78)
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/session-account-source.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="session-account-read", bytes=report["bytes"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'session-account-source.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
