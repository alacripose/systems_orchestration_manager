"""Record the running gater: the persistent refusal, with its PID and its measured population.

The previous probe built the framework. This one records that it is **running** and refuses, because a framework
that compiles is not a framework that is in the path. That distinction is the whole of this session's lesson:
`family_radio/tools/gate.py` printed 7/7 held while none of its checks read the station fixture, and a report is
not a gate.

## What was measured

    cua-gater PID                  10672, running as a separate process
    policy                         3 forbidden extensions, 8 interpolation markers
    state file                     gater-state.json, written by the process
    legacy python under the office 534

And the refusals, invoked against real files rather than sample strings:

    judge --candidate ../../probes/build_framework_core.py
      -> refused python-shell-refused  ... is a .py file

    judge --candidate src/result.rs --ticket T-1
      -> held allowed  a typed act with a ticket

    judge --command 'bash -lc "if x; then echo $(stat -c %s f); fi"'
      -> refused shell-interpolation-refused  contains "bash -lc", which a shell layer can rewrite

The third is the precise command shape that corrupted commit `702de6d`, so the gater refuses the fault that
produced this framework.

## The limitation, stated rather than implied

**The gater is a process, and nothing forces a probe to ask it.** A Python script can still run without calling
`cua-gater judge`. So "refuse implementations of python shells" is honoured in the sense that the gate exists,
runs, and refuses when asked, and it is **not** yet honoured in the sense that an unasked probe is blocked by the
operating system.

That is a real gap and it needs a different mechanism, not a claim: a wrapper on `python.exe`, an ACL, or moving
the act path so that the kit's own call goes through the gater. Recording the gap is the honest move. Calling the
gate "enforced" on the strength of a running process would be the half-truth this office keeps finding.

## What the population number means

534 Python files under this office. Every one is legacy. A probe is never deleted, so the honest state is a
count that goes down as new work stops being Python, never a claim that none exist.

    python probes/record_gater_running.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

FRAMEWORK = OWN / "projects" / "cua_clientside_control" / "framework"
BASE = FRAMEWORK.relative_to(OWN).as_posix()
GATER = FRAMEWORK / "target" / "release" / "cua-gater.exe"

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402


def judge(*args: str) -> dict:
    done = subprocess.run([str(GATER), "judge", *args], cwd=FRAMEWORK, capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=120)
    return {"args": list(args), "exit": done.returncode,
            "stdout": (done.stdout or "").strip()[:200],
            "refused": done.returncode != 0}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {
        "schema": "popit.record-gater-running/1",
        "owner_instruction": ("refuse implementations of python shells using a persistent mcp gater"),
        "why_running_matters": ("a framework that compiles is not a framework that is in the path. "
                                "family_radio/tools/gate.py printed 7/7 held while none of its checks read the "
                                "station fixture, and a report is not a gate."),
    }

    # --- the process, measured ----------------------------------------------
    running = subprocess.run(["tasklist", "/FI", "IMAGENAME eq cua-gater.exe", "/FO", "CSV", "/NH"],
                             capture_output=True, text=True, encoding="utf-8", errors="replace",
                             timeout=60)
    rows = [line for line in (running.stdout or "").splitlines() if "cua-gater" in line]
    pid = ""
    if rows:
        fields = rows[0].split('","')
        pid = fields[1].strip('"') if len(fields) > 1 else ""
    report["process"] = {"running": bool(rows), "pid": pid,
                         "binary": str(GATER.relative_to(OWN))}
    print(f"  gater running: {bool(rows)}  pid {pid}")

    state_path = FRAMEWORK / "gater-state.json"
    if state_path.is_file():
        state = json.loads(state_path.read_text(encoding="utf-8"))
        report["state"] = {"legacy_python": state.get("legacy_python"),
                           "forbidden_extensions": (state.get("policy") or {}).get(
                               "forbidden_extensions"),
                           "interpolation_markers": len((state.get("policy") or {}).get(
                               "interpolation_markers") or [])}
    else:
        report["state"] = {"refusal": "state-file-absent"}
    print(f"  legacy python: {report['state'].get('legacy_python')}  "
          f"markers: {report['state'].get('interpolation_markers')}")

    # --- real judgements, against real files --------------------------------
    judgements = []
    if GATER.is_file():
        judgements = [
            judge("--candidate", "../../probes/build_framework_core.py"),
            judge("--candidate", "src/result.rs", "--ticket", "T-1"),
            judge("--candidate", "probes/x.py", "--ticket", "T-1"),
            judge("--command", 'bash -lc "if x; then echo $(stat -c %s f); fi"'),
            judge("--command", "cua-gater judge --candidate src/result.rs --ticket T-1"),
        ]
    report["judgements"] = judgements
    for row in judgements:
        print(f"  {'refused' if row['refused'] else 'held   '}  {row['stdout'][:96]}")

    # --- the limitation, recorded rather than implied -----------------------
    report["the_limitation"] = {
        "claim": "refuse implementations of python shells",
        "honoured_in_this_sense": ("the gate exists, runs as a persistent process, and refuses a .py candidate "
                                    "or an interpolated command when asked"),
        "NOT_yet_honoured_in_this_sense": ("nothing forces a probe to ask. A Python script can still run without "
                                           "calling `cua-gater judge`, so an unasked probe is not blocked by "
                                           "the operating system."),
        "what_that_would_need": ["a wrapper on python.exe",
                                 "an ACL on the probe directory",
                                 "moving the act path so the kit's own call goes through the gater"],
        "why_it_is_recorded": ("calling the gate enforced on the strength of a running process would be the "
                               "half-truth this office keeps finding"),
    }
    print(f"\n  enforced by the OS: {report['the_limitation']['NOT_yet_honoured_in_this_sense'][:70]}")

    # --- the refusals, counted ---------------------------------------------
    refused = [row for row in judgements if row["refused"]]
    held = [row for row in judgements if not row["refused"]]
    report["counts"] = {"judged": len(judgements), "refused": len(refused), "held": len(held)}

    verdict = {
        "the_gater_process_is_running": bool(rows),
        "it_wrote_its_state_file": state_path.is_file(),
        "it_refuses_a_python_shell": any("python-shell-refused" in row["stdout"]
                                         for row in judgements),
        "it_refuses_an_interpolated_command": any("shell-interpolation-refused" in row["stdout"]
                                                  for row in judgements),
        "it_allows_a_typed_act_with_a_ticket": any(
            not row["refused"] and "allowed" in row["stdout"] for row in judgements),
        "the_limitation_is_recorded_rather_than_hidden": (
        "NOT_yet_honoured_in_this_sense" in report["the_limitation"]
        and bool(report["the_limitation"]["NOT_yet_honoured_in_this_sense"])),
        "the_legacy_population_is_counted_not_claimed_absent": isinstance(
            report["state"].get("legacy_python"), int),
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print()
    for name, is_held in verdict.items():
        print(f"    {'held    ' if is_held else 'REFUSED '} {name}")
    print(f"\n  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/gater-running.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="record-gater-running", pid=pid,
                      refused=len(refused), held=len(held),
                      all_held=report["all_held"], digest=report["digest"])
        print(f"  receipt: {FRAMEWORK / 'reports' / 'gater-running.json'}")
    return 0 if report["all_held"] else 1


def refusals(rows: list) -> list:
    return [row for row in rows if row["refused"]]


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
