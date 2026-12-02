"""Where does the driver mention the devkit, and what does it do about it?

`/opt/cua-driver` is readable: 91 entries, its own `AGENTS.md`, `DECISIONS.md`, `TODOS.md`, `policy`
inside `tools/driver_surface.py` (class `Policy` with `allowed_scopes`). The two compound greps in the
previous pass both exited 1 — `grep -rl … | xargs grep -l …` fails when the first grep finds nothing,
and reporting that as "absent" would be the same false negative this session has now hit four times.

So: one plain, quoted grep per question, no pipes, no xargs, and each answer is read as its own exit
code. The driver's own prose is searched first, because an owner instruction to Buffy would leave a
trace in the driver's `TODOS.md` or `DECISIONS.md` even if the code was never finished.

    python probes/driver_devkit_trace.py --ticket <ticket> --receipt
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

# Every query is a single simple command. `; echo EXIT=$?` makes the exit code visible in stdout,
# because the driver reports `state` on the whole shell and a non-zero exit from one leg says nothing.
QUERIES = {
    "driver_grep_devkit": "grep -rn 'devkit' /opt/cua-driver --include='*.py' --include='*.md' "
                          "2>/dev/null | head -40; echo EXIT=$?",
    "driver_grep_gate": "grep -rni 'gater\\|outside the kit\\|off.kit' /opt/cua-driver "
                        "--include='*.py' --include='*.md' 2>/dev/null | head -40; echo EXIT=$?",
    "driver_todos": "cat /opt/cua-driver/TODOS.md 2>/dev/null | head -c 3000; echo; echo EXIT=$?",
    "driver_decisions": "grep -ni 'devkit\\|kit' /opt/cua-driver/DECISIONS.md 2>/dev/null "
                        "| head -30; echo EXIT=$?",
    "civilian_probes_devkit": "grep -rn 'devkit' /home/alacrity/civilian-restore/probes "
                              "--include='*.py' 2>/dev/null | head -30; echo EXIT=$?",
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
        body = run.get("stdout") or ""
        lines = [line for line in body.splitlines() if line.strip()]
        # The trailing `EXIT=` marker tells us whether the grep itself ran; the driver's `state` is
        # the aggregate and cannot distinguish "no match" from "command failed".
        marker = next((line.split("=", 1)[1] for line in reversed(lines)
                       if line.startswith("EXIT=")), "")
        content = [line for line in lines if not line.startswith("EXIT=")]
        results[name] = {"state": run.get("state"), "grep_exit": marker,
                         "lines": content}

    report = {"schema": "popit.driver-devkit-trace/1", "queries": results}
    report["verdict"] = {
        "driver_mentions_devkit": len(results["driver_grep_devkit"]["lines"]),
        "driver_mentions_gate": len(results["driver_grep_gate"]["lines"]),
        "civilian_probes_mention_devkit": len(results["civilian_probes_devkit"]["lines"]),
        "measured": all(bool(row["grep_exit"]) for row in results.values()),
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    for name in QUERIES:
        row = results[name]
        print(f"\n  === {name}: {len(row['lines'])} line(s), grep_exit={row['grep_exit']} "
              f"state={row['state']}")
        for line in row["lines"][:16]:
            print(f"    {line[:175]}")
    print(f"\n  verdict: {json.dumps(report['verdict'])}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/driver-devkit-trace.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="driver-devkit-trace", **report["verdict"])
        print(f"  receipt: {PROJECT / 'reports' / 'driver-devkit-trace.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
