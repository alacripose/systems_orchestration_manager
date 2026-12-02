"""Find the CUA driver probe that Gates work outside the devkit.

The owner's correction: *"the gater was already something implemented, it was a cua driver probe in
the family that I told buffy to make to ensure that it didn't do work outside of the devkit"*.

That explains every negative result this session, and the error was mine twice over:

  * I searched for a **module** named `gater`, then for a **service** named `gater`, then for a
    `dual_signature` gate in the kit's write path. The thing is a **probe**, and a probe is named
    after what it *measures*, not after the nickname the owner gave it.
  * The right search key is therefore the **refusal code**, not the nickname. The family already has
    the vocabulary: `work-outside-devkit`, `read-outside-devkit`, `outside-devkit`. A probe that
    ensures an agent does not work outside the kit must mention at least one of those, or it is not
    doing that job.

So this searches family source and probe trees for the **codes**, on the Debian machine through the
kit's carrier, and reports every file that speaks them together with a probe-ish path.

    python probes/find_devkit_gate_probe.py --ticket <ticket> --receipt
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

# Roots the family keeps driver probes and devkit policy in. Named, so a miss is checkable.
ROOTS = ("/srv/popit-shell", "/home/alacrity/civilian-restore",
         "/home/alacrity/cua-devkit", "/home/alacrity/popit-driver")

# Each query is one grep with no shell variable in it, because the driver's shell expands `$x`
# outside a loop — a lesson this session already paid for once.
QUERIES = {
    "work_outside_devkit": "grep -rl 'work-outside-devkit' " + " ".join(ROOTS) + " 2>/dev/null | head -25",
    "read_outside_devkit": "grep -rl 'read-outside-devkit' " + " ".join(ROOTS) + " 2>/dev/null | head -25",
    "outside_devkit_bare": "grep -rl 'outside.devkit' " + " ".join(ROOTS) + " 2>/dev/null | head -25",
    "probes_dirs": "ls -d /srv/popit-shell/probes /home/alacrity/civilian-restore/probes "
                   "/home/alacrity/cua-devkit/probes /home/alacrity/popit-driver/probes 2>/dev/null",
    "probe_files": "find /srv/popit-shell /home/alacrity/civilian-restore "
                   "/home/alacrity/cua-devkit /home/alacrity/popit-driver "
                   "-maxdepth 3 -path '*probes*' -name '*.py' -o -maxdepth 3 -path '*probes*' "
                   "-name '*.sh' 2>/dev/null | sort | head -80",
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

    # A code-speaking file is a candidate gate; a file whose name says probe is a stronger one.
    candidates: dict[str, list[str]] = {}
    for name in ("work_outside_devkit", "read_outside_devkit", "outside_devkit_bare"):
        for path in results[name]["lines"]:
            candidates.setdefault(path, []).append(name)

    report = {"schema": "popit.find-devkit-gate/1", "roots": list(ROOTS),
              "queries": results, "candidates": candidates,
              "probe_files": results["probe_files"]["lines"],
              "verdict": {
                  "files_speaking_the_codes": len(candidates),
                  "measurable": all(row["state"] == "executed" for row in results.values()),
              }}
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  measurable: {report['verdict']['measurable']}")
    for name in QUERIES:
        row = results[name]
        print(f"\n  === {name}: {len(row['lines'])} line(s), state={row['state']} exit={row['exit']}")
        for line in row["lines"][:12]:
            print(f"    {line[:170]}")
    print(f"\n  files speaking the codes: {len(candidates)}")
    for path, codes in sorted(candidates.items()):
        print(f"    {path}  <- {','.join(codes)}")
    print(f"\n  digest: {report['digest']}")

    if args.receipt:
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/find-devkit-gate.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="find-devkit-gate",
                      candidates=len(candidates), digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'find-devkit-gate.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
