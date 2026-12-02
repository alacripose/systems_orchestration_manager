"""Fix driver_turn's ordering: clear the artifact *before* the turn, not after.

The review's defect (D2) was that `driver_turn()` read the call's **arguments** as evidence instead of
the artifact on disk. My first fix added the file check but placed the `unlink` **after** the turn, so the
artifact was always absent and the check refused a working tree. The half-fix then broke the clean run,
which is its own lesson: a check placed in the wrong order is as wrong as no check.

The correct shape, in order:

  1. **before** the turn runs — remove `artifacts/cua-devkit/driver_turn.txt`, so a stale file from an
     earlier run cannot stand in for this one;
  2. run the driver turn;
  3. **after** — `artifact_present = artifact.is_file()`, and `state` requires it, along with the
     existing checks that the leaked JSON was refused and the frames were stripped.

That makes the check falsifiable in both directions: a no-op writer leaves no file (measured: the review's
mutation now yields `"driver-turn": false`), and a working turn leaves one.

    python probes/fix_driver_turn_order.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
WORKTREE = OWN / "runlogs" / "publish" / "popit-shell-followup"
REPRODUCE = WORKTREE / "tools" / "cua_devkit" / "reproduce.py"

CLEAR_BLOCK = (
    "    # Clear the artifact BEFORE the turn runs. Reading it afterwards cannot distinguish \"this turn\n"
    "    # wrote it\" from \"an earlier run left it\", which is how a no-op writer still reported held.\n"
    "    (ROOT / \"artifacts\" / \"cua-devkit\" / \"driver_turn.txt\").unlink(missing_ok=True)\n"
)
READ_BLOCK = (
    "    # The artifact is the evidence, not the call's arguments: a handler that silently does nothing,\n"
    "    # or that returns a refusal payload, still yields an `executed` entry naming the path it was\n"
    "    # asked to write. Cleared before the turn, so its presence now means THIS turn wrote it.\n"
    "    artifact = ROOT / \"artifacts\" / \"cua_devkit\".replace(\"_\", \"-\") / \"driver_turn.txt\"\n"
    "    artifact_present = artifact.is_file()\n"
)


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
    notes: list[str] = []

    text = REPRODUCE.read_text(encoding="utf-8")
    start = text.find("def driver_turn(")
    if start < 0:
        print("  refused: no driver_turn")
        return 1
    end = text.find("\ndef ", start + 10)
    end = len(text) if end < 0 else end
    body = text[start:end]

    # 1. remove any clear/read block a previous pass inserted, so this is idempotent.
    for marker in ("    # Clear the artifact BEFORE the turn runs.",
                   "    # Clear it FIRST.",
                   "    artifact = ROOT / \"artifacts\" / \"cua-devkit\" / \"driver_turn.txt\"",
                   "    artifact.unlink(missing_ok=True)",
                   "    artifact_present = artifact.is_file()",
                   "    # A stale artifact from an earlier run satisfied this check once"):
        if marker in body:
            lines = body.splitlines(keepends=True)
            kept = []
            skipping = False
            for line in lines:
                if marker in line:
                    skipping = True
                    continue
                if skipping and line.startswith(("    #", "    artifact", "    (ROOT")):
                    continue
                skipping = False
                kept.append(line)
            body = "".join(kept)

    # 2. insert the clear at the top, before the temporary directory / turn.
    anchor = "    with tempfile.TemporaryDirectory() as folder:"
    if anchor not in body:
        print("  refused: no anchor to place the clear before")
        return 1
    body = body.replace(anchor, CLEAR_BLOCK + anchor, 1)
    notes.append("clear placed before the turn")

    # 3. insert the read immediately before the return dict.
    return_at = body.find("    return {\n        \"present\": True,")
    if return_at < 0:
        print("  refused: no return block")
        return 1
    body = body[:return_at] + READ_BLOCK + body[return_at:]
    notes.append("artifact read placed after the turn, before the return")

    REPRODUCE.write_text(text[:start] + body + text[end:], encoding="utf-8")

    # 4. verify: clean run must be held, the no-op mutation must be refused.
    clean = subprocess.run([sys.executable, "-m", "tools.cua_devkit.reproduce"],
                           cwd=str(WORKTREE), capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=400)
    clean_out = (clean.stdout or "") + (clean.stderr or "")
    driver_line = next((line.strip() for line in clean_out.splitlines()
                        if '"driver-turn"' in line), "")
    report: dict = {"schema": "popit.fix-driver-turn-order/1", "notes": notes,
                    "clean": {"exit": clean.returncode,
                              "held": '"state": "held"' in clean_out,
                              "driver_turn": driver_line}}

    # The mutation that motivated the check.
    dispatch_path = WORKTREE / "tools" / "cua_devkit" / "dispatch.py"
    pristine = dispatch_path.read_text(encoding="utf-8")
    method = pristine.find("    def _write_file(")
    method_end = pristine.find("\n    def ", method + 10)
    head = pristine[method:method_end].split("\n")[0] + "\n"
    noop = (head
            + '        """The review\'s mutation: a handler that reports success and writes nothing."""\n'
            + '        return {"state": "written", "bytes": 0}\n')
    dispatch_path.write_text(pristine[:method] + noop + pristine[method_end:], encoding="utf-8")
    try:
        mutated = subprocess.run([sys.executable, "-m", "tools.cua_devkit.reproduce"],
                                 cwd=str(WORKTREE), capture_output=True, text=True,
                                 encoding="utf-8", errors="replace", timeout=400)
        mutated_out = (mutated.stdout or "") + (mutated.stderr or "")
        mutated_line = next((line.strip() for line in mutated_out.splitlines()
                             if '"driver-turn"' in line), "")
        report["mutation"] = {"exit": mutated.returncode, "driver_turn": mutated_line,
                              "refused": '"driver-turn": true' not in mutated_out}
    finally:
        dispatch_path.write_text(pristine, encoding="utf-8")

    tests = subprocess.run([sys.executable, "-m", "pytest",
                            "tools/cua_devkit/test_interlock.py", "-q"],
                           cwd=str(WORKTREE), capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=600)
    report["tests"] = {"exit": tests.returncode,
                       "tail": ((tests.stdout or "") + (tests.stderr or ""))[-240:]}

    verdict = {
        "clean_run_held": report["clean"]["exit"] == 0 and report["clean"]["held"],
        "noop_write_now_refused": report["mutation"]["refused"],
        "tests_pass": report["tests"]["exit"] == 0,
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    for note in notes:
        print(f"    {note}")
    print(f"\n  clean:     exit={report['clean']['exit']} held={report['clean']['held']}")
    print(f"    {driver_line}")
    print(f"  mutation:  {report['mutation']['driver_turn']}  "
          f"refused={report['mutation']['refused']}")
    print(f"  tests:     exit={report['tests']['exit']}")
    print(f"\n  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/fix-driver-turn-order.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="fix-driver-turn-order", all_held=report["all_held"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'fix-driver-turn-order.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
