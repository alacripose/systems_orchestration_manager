"""Read `session_account.py` in full and capture it whole.

The previous read started mid-file and stopped mid-`main()`: the driver's per-command output reached
its limit, so I saw 8000 bytes of a 162-line probe and never saw `classify()`, which is the function
containing the devkit check. A partial read of a gate is worse than no read, because it invites a
conclusion about logic I have not seen.

So this reads the file in numbered slices, several commands per ticket, and reassembles them. Each
slice is small enough to survive the driver's output limit.

    python probes/read_session_account_full.py --ticket <ticket> --receipt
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
SLICE = 45          # lines per command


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

    total = debian.run(f"wc -l < {TARGET}", ticket=args.ticket)
    try:
        line_count = int((total.get("stdout") or "0").strip().split()[0])
    except (ValueError, IndexError):
        line_count = 0

    slices: list[str] = []
    start = 1
    while start <= max(line_count, 1):
        stop = min(start + SLICE - 1, line_count)
        run = debian.run(f"sed -n '{start},{stop}p' {TARGET}", ticket=args.ticket)
        slices.append((run.get("stdout") or ""))
        start = stop + 1
        if start > 400:      # a bound, so a wrong line count cannot loop forever
            break

    body = "".join(slices)
    report = {"schema": "popit.session-account-full/1", "target": TARGET,
              "line_count": line_count, "slices": len(slices),
              "bytes": len(body.encode("utf-8")), "source": body}

    # The lines that decide anything, extracted so they cannot scroll past.
    keys = ("cua_devkit", "classify", "refusal", "devkit", "outside", "CODE", "def ")
    decisive = [f"{number}: {line}" for number, line in enumerate(body.splitlines(), 1)
                if any(key in line for key in keys)]
    report["decisive_lines"] = decisive[:60]
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  {TARGET}  ({line_count} lines, {len(slices)} slice(s), {report['bytes']} bytes)")
    print("=" * 78)
    for line in body.splitlines()[:70]:
        print(line)
    print("=" * 78)
    print("  decisive lines:")
    for line in decisive[:40]:
        print(f"    {line[:170]}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/session-account-full.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="session-account-full", lines=line_count,
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'session-account-full.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
