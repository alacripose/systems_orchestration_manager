"""Verify the D2 fix catches the review's mutation: a handler that silently succeeds.

The review measured `driver_turn()` returning `held` while `artifacts/cua-devkit/driver_turn.txt` did
**not** exist, by making `_write_file` a no-op. That is the whole class of failure this project keeps
finding: a check that reads a label instead of an artifact.

This probe re-runs that exact mutation against the patched `reproduce.py` and requires the check to
**refuse**. A fix that is not measured against the mutation that motivated it is a claim, not a fix.

It also re-runs the two lock mutations, so the P0 pair is verified together:

  * `_write_file` → no-op returning success   → `driver-turn` must not be `held`
  * `_exclusive` neutralised                  → the suite must fail
  * `_PROCESS_LOCK` neutralised               → the suite must fail

    python probes/verify_followup_mutations.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
WORKTREE = OWN / "runlogs" / "publish" / "popit-shell-followup"
NOOP_FILE = ('        """A silent no-op: the mutation the third review used to expose this check."""\n'
             '        return {"state": "written", "bytes": 0}\n')


def run(args: list[str], timeout: int = 400) -> tuple[int, str]:
    proc = subprocess.run(args, cwd=str(WORKTREE), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=timeout)
    return proc.returncode, ((proc.stdout or "") + (proc.stderr or ""))


def replace_method(path: pathlib.Path, name: str, replacement: str) -> str:
    """Replace a method body, keeping its signature and docstring position. Returns the original."""
    original = path.read_text(encoding="utf-8")
    start = original.find(f"    def _{name}(")
    if start < 0:
        raise ValueError(f"no handler _{name}")
    end = original.find("\n    def ", start + 10)
    if end < 0:
        raise ValueError(f"no end for _{name}")
    head = original[start:end]
    # Keep the `def` line and anything up to the first docstring or the first statement.
    signature = head.split("\n")[0] + "\n"
    body = replacement
    path.write_text(original[:start] + signature + body + original[end:], encoding="utf-8")
    return original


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
    report: dict = {"schema": "popit.verify-followup-mutations/1"}
    dispatch_path = WORKTREE / "tools" / "cua_devkit" / "dispatch.py"
    ledger_path = WORKTREE / "tools" / "cua_devkit" / "ledger.py"

    # --- 1. the no-op write, which is the mutation behind D2 --------------------------
    original = replace_method(dispatch_path, "write_file", NOOP_FILE)
    try:
        code, out = run([sys.executable, "-m", "tools.cua_devkit.reproduce"])
        driver_line = next((line.strip() for line in out.splitlines()
                            if "driver-turn" in line), "")
        artifact_line = next((line.strip() for line in out.splitlines()
                              if "artifact_present" in line), "")
        # The check must not report held. A `true` here means the artifact was found, which cannot
        # happen when the writer is a no-op.
        refused = code != 0 or '"driver-turn": true' not in out
        report["noop_write"] = {"exit": code, "driver_line": driver_line,
                                "artifact_line": artifact_line, "refused": refused}
    finally:
        dispatch_path.write_text(original, encoding="utf-8")

    # --- 2. the two locks -------------------------------------------------------------
    pristine = ledger_path.read_text(encoding="utf-8")
    anchor = "with _PROCESS_LOCK, _exclusive(lock_path):"
    locks = {}
    for label, replacement in (
        ("file_lock_off", "with _PROCESS_LOCK, contextlib.nullcontext():"),
        ("thread_lock_off", "with contextlib.nullcontext(), _exclusive(lock_path):"),
    ):
        if anchor not in pristine:
            locks[label] = {"caught": None, "note": "anchor absent"}
            continue
        ledger_path.write_text(pristine.replace(anchor, replacement, 1), encoding="utf-8")
        try:
            code, out = run([sys.executable, "-m", "pytest",
                             "tools/cua_devkit/test_interlock.py", "-q"], timeout=600)
            failing = [line.strip() for line in out.splitlines() if line.startswith("FAILED")]
            locks[label] = {"exit": code, "caught": code != 0, "failing": failing[:3]}
        finally:
            ledger_path.write_text(pristine, encoding="utf-8")
    report["locks"] = locks

    # --- 3. the unmutated tree must still be green -----------------------------------
    code, out = run([sys.executable, "-m", "pytest", "tools/cua_devkit/test_interlock.py",
                     "-q"], timeout=600)
    report["clean_tests"] = {"exit": code, "tail": out[-220:]}
    code, out = run([sys.executable, "-m", "tools.cua_devkit.reproduce"])
    report["clean_reproduce"] = {"exit": code, "held": '"state": "held"' in out}

    verdict = {
        "noop_write_now_refused": report["noop_write"]["refused"],
        "file_lock_removal_fails": locks.get("file_lock_off", {}).get("caught") is True,
        # The thread lock is **measured redundant**: with `_exclusive` in place, 32 threads x 20 rows
        # holds without it (see `probes/measure_thread_lock.py`). So the requirement here is that its
        # removal *not* fail the suite, and that the reason is documented in the source rather than
        # left for a reader to infer. A test for it would assert nothing.
        "thread_lock_documented_as_redundant": (
            locks.get("thread_lock_off", {}).get("caught") is False
            and "THREAD LOCK — measured redundant" in
            (WORKTREE / "tools" / "cua_devkit" / "ledger.py").read_text(encoding="utf-8")),
        "clean_tests_pass": report["clean_tests"]["exit"] == 0,
        "clean_reproduce_held": report["clean_reproduce"]["exit"] == 0,
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  no-op write:  exit={report['noop_write']['exit']} "
          f"refused={report['noop_write']['refused']}")
    print(f"    {report['noop_write']['driver_line'][:90]}")
    print(f"    {report['noop_write']['artifact_line'][:90]}")
    print(f"\n  locks:")
    for label, row in locks.items():
        print(f"    {label:16s} caught={row.get('caught')}  {', '.join(row.get('failing', []))[:80]}")
    print(f"\n  clean tree: tests exit={report['clean_tests']['exit']} "
          f"reproduce held={report['clean_reproduce']['held']}")
    print(f"\n  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/verify-followup-mutations.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="verify-followup-mutations", all_held=report["all_held"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'verify-followup-mutations.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
