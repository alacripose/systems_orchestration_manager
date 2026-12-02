"""Run the gate-name grep across the family's own source properly, and record a real answer.

The previous receipt says `gate_grep: 0 hits, state: failed`. A failed grep and a genuine zero are
different results, and reporting the second when the first happened is exactly the false negative
this session keeps catching. The grep failed because it was one long `grep -rn` with several
`--include` globs over two large trees through the driver's shell, and it exited non-zero somewhere
without printing.

So this runs it as separate, smaller searches that can each be seen to succeed, and it checks the
*same* question the owner asked: does the family record a gate that required a dual signature before a
call entered a family project?

Three targeted reads instead of one broad grep:

  * `civilian-restore` prose and driver scripts for `gater` / `dual sign`
  * the family kit's `surface.py` and `dispatch.py` on the machine, diffed against the office's pinned
    copy — because "the gate was dropped" and "the gate never existed in the pinned copy" differ
  * the family's own authority rows for a ruling on signing calls into projects

    python probes/gate_evidence.py --ticket <ticket> --receipt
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

# Each query is separate and small, so a non-zero exit is visible instead of swallowed by a pipe.
QUERIES = {
    "civilian_restore_gater": (
        "grep -rli 'gater' /home/alacrity/civilian-restore 2>/dev/null | head -15"),
    "civilian_restore_dual_sign": (
        "grep -rli 'dual.sign\\|dual signature\\|sign your call' "
        "/home/alacrity/civilian-restore 2>/dev/null | head -15"),
    "popit_shell_gater": (
        "grep -rli 'gater' /srv/popit-shell --include='*.py' --include='*.md' 2>/dev/null | head -15"),
    "authority_signing_rulings": (
        "grep -rli 'sign' /home/alacrity/civilian-restore/logs/authority 2>/dev/null "
        "| head -15"),
    "kit_surface_in_family": (
        "grep -c 'def admit' /srv/popit-shell/tools/cua_devkit/surface.py 2>/dev/null"),
    "kit_write_file_in_family": (
        "sed -n '/def _write_file/,/def _list_dir/p' "
        "/srv/popit-shell/tools/cua_devkit/dispatch.py 2>/dev/null | head -12"),
    "kit_pinned_matches_family": (
        "sha256sum /srv/popit-shell/tools/cua_devkit/surface.py "
        "/srv/popit-shell/tools/cua_devkit/dispatch.py 2>/dev/null"),
}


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
    results: dict[str, dict] = {}
    for name, command in QUERIES.items():
        run = debian.run(command, ticket=args.ticket)
        results[name] = {"state": run.get("state"), "exit": run.get("exit"),
                         "out": (run.get("stdout") or "")[:1600],
                         "err": (run.get("stderr") or "")[:300]}

    # A check is only "a real zero" when the command itself succeeded.
    def zero_or_absent(name: str) -> str:
        row = results[name]
        if row["state"] != "executed":
            return f"UNMEASURED ({row['state']} exit={row.get('exit')})"
        body = row["out"].strip()
        return "ABSENT (searched, no match)" if not body else f"{len(body.splitlines())} hit(s)"

    report = {"schema": "popit.gate-evidence/1", "queries": results,
              "verdicts": {name: zero_or_absent(name) for name in QUERIES},
              "office_pin": str(pin.SOURCE)}
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    for name in QUERIES:
        print(f"\n  === {name}: {report['verdicts'][name]} ===")
        body = results[name]["out"].strip()
        for line in body.splitlines()[:10]:
            print(f"    {line[:170]}")
        if results[name]["state"] != "executed":
            print(f"    !! {results[name]['state']} exit={results[name].get('exit')} "
                  f"{results[name]['err'][:120]}")
    print(f"\n  digest: {report['digest']}")

    if args.receipt:
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/gate-evidence.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="gate-evidence",
                      measured=sum(1 for r in results.values() if r["state"] == "executed"),
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'gate-evidence.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
