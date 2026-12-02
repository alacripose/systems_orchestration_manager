"""Search the driver itself and every family root for the devkit gate.

Three searches failed before this one, and each failure narrowed the target:

  1. a **module** named `gater` — none;
  2. a **service** named `gater` — none, though eight CUA services run;
  3. the refusal codes `work-outside-devkit` in four family repos — only the three `AGENTS.md`
     headers, and a header that *names* a refusal is not a probe that *raises* it.

The owner's wording is the clue I kept under-reading: *"a **cua driver** probe"*. The driver is not in
those four repos — it runs from `/opt/cua-driver` on the machine. A probe the driver runs, or that
audits the driver's acts, would live beside it.

So this searches `/opt/cua-driver`, `/opt`, `/usr/local` and the whole `/home/alacrity` and `/srv`
trees for files whose **contents** join "devkit" to an enforcement word, and lists the driver's own
probe and tool directories.

    python probes/find_gate_in_driver.py --ticket <ticket> --receipt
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

# Plain greps, no shell variables, no escaped parens: both broke earlier in this session.
QUERIES = {
    "driver_tree": "ls -1 /opt/cua-driver 2>/dev/null; echo ---; ls -1 /opt/cua-driver/tools 2>/dev/null",
    "driver_probes": "find /opt/cua-driver -name '*.py' -path '*probe*' 2>/dev/null | head -40",
    "devkit_and_outside": ("grep -rl 'devkit' /opt/cua-driver /opt /usr/local /home/alacrity /srv "
                           "2>/dev/null | xargs grep -l 'outside\\|bypass\\|ungoverned' 2>/dev/null "
                           "| head -30"),
    "gater_anywhere": ("grep -rli 'gater\\|gate_devkit\\|devkit_gate\\|kit_gate' /opt /usr/local "
                       "/home/alacrity /srv 2>/dev/null | grep -v '\\.pyc' | head -30"),
    "driver_tools_list": "grep -n 'def ' /opt/cua-driver/tools/driver_surface.py 2>/dev/null | head -40",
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
                         "lines": [line for line in (run.get("stdout") or "").splitlines()
                                   if line.strip()]}

    report = {"schema": "popit.find-gate-in-driver/1", "queries": results,
              "verdict": {
                  "driver_tree_readable": bool(results["driver_tree"]["lines"]),
                  "gater_named": results["gater_anywhere"]["lines"],
                  "devkit_plus_enforcement": results["devkit_and_outside"]["lines"],
                  "measurable": all(row["state"] == "executed" for row in results.values()),
              }}
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    for name in QUERIES:
        row = results[name]
        print(f"\n  === {name}: {len(row['lines'])} line(s), state={row['state']} exit={row['exit']}")
        for line in row["lines"][:20]:
            print(f"    {line[:175]}")
    print(f"\n  measurable: {report['verdict']['measurable']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/find-gate-in-driver.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="find-gate-in-driver",
                      gater_named=len(report["verdict"]["gater_named"]),
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'find-gate-in-driver.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
