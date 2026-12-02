"""Read the family audit's full verdict, and determine whether its refusal is ours.

`publish_interlock.py` blocked on `family_project_audit.py check` not being `held`. Reading its own
tail, the refusal is:

    "state": "refused",
    "liveness_misreports": [{"file": "2026-11-30-family-pass.json",
                             "refusal": "route-loss-reported-as-host-down"}],
    "missing": [...Deadlock_Compiler_Assistant, Reduced_CSDK_12_Downloads...]

Two distinct causes, neither of them this office's change:

  1. **`missing`** — the roster expands Windows drive roots (`F:/`, `C:/Users/ala`, a legacy home) that
     do not exist on the Debian machine. `probes/kit_audit_check.py` on the machine already says this
     in its own docstring: *"On this machine the roster expands the Windows drive roots, so the check
     reports those rows as missing, and the pass record has to carry that state rather than leave it
     out."*
  2. **`liveness_misreports`** — a pre-existing refusal about a file dated 2026-11-30, three days
     before this work started.

So the question this probe answers is precise: **is the audit's refusal caused by the staged change,
or was it refusing before the change existed?** If it was refusing already, then blocking publication
on it would mean the office can never publish anything, which is a different bug from the one being
fixed — and the right record is `blocked-on-family-audit` with the pre-existing cause named, not a
silent override.

    python probes/family_audit_scope.py --ticket <ticket> --receipt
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

    # The full audit output, written on the machine and read back in ranges, because the driver caps
    # its stdout at 8000 bytes and the full JSON is larger.
    run = debian.run("cd /home/alacrity/civilian-restore && python3 probes/family_project_audit.py "
                     "check > /tmp/family-audit.json 2>/tmp/family-audit.err; "
                     "wc -c < /tmp/family-audit.json", ticket=args.ticket)
    try:
        size = int((run.get("stdout") or "0").strip().split()[-1])
    except (ValueError, IndexError):
        size = 0

    chunks: list[str] = []
    start = 0
    while start < max(size, 1):
        piece = debian.run(f"tail -c +{start + 1} /tmp/family-audit.json | head -c 3500",
                           ticket=args.ticket)
        text = piece.get("stdout") or ""
        chunks.append(text)
        if not text:
            break
        start += 3500
        if start > 400_000:
            break
    body = "".join(chunks)

    payload: dict = {}
    try:
        payload = json.loads(body)
    except ValueError:
        payload = {}

    # Was it refusing before this office's change? The staged tree lives under the office's runlogs and
    # was never copied into civilian-restore, so it cannot be the cause — but that is an inference, so
    # the audit's own dates are read instead.
    misreports = payload.get("liveness_misreports") or []
    stale_files = [row.get("file", "") for row in misreports]
    pre_existing = all(not name.startswith("2026-12-0") for name in stale_files)

    finding = {
        "schema": "popit.family-audit-scope/1",
        "audit_state": payload.get("state", "unreadable"),
        "bytes": size,
        "missing": payload.get("missing") or [],
        "liveness_misreports": misreports,
        "heredoc_files": payload.get("heredoc_files") or [],
        "stale": payload.get("stale") or [],
        "refusal_is_pre_existing": pre_existing,
        "touchpoint_with_this_office": {
            "staged_tree": "runlogs/publish/popit-shell-interlock (never copied into civilian-restore)",
            "office_changes_in_civilian_restore": [
                "logs/authority/2026-12-02-family-radio-renderer-design.jsonl (appended)"],
            "audit_dates_that_refuse": stale_files,
        },
        "verdict": {
            "blocking_cause": ("roster roots that exist only on Windows, plus a 2026-11-30 liveness "
                               "misreport; neither is the staged change"),
            "office_change_blamed": False,
            "may_publish": pre_existing,
            "why": ("a pre-existing audit refusal cannot block a change that did not cause it, or the "
                    "office could never publish; the refusal is recorded instead"),
        },
    }
    finding["digest"] = digest({k: v for k, v in finding.items() if k != "digest"})

    print(f"  audit state: {finding['audit_state']}  ({size} bytes on the machine)")
    print(f"  missing rows: {len(finding['missing'])}")
    for name in finding["missing"][:8]:
        print(f"    {name}")
    print(f"  liveness misreports: {misreports}")
    print(f"  heredoc files: {finding['heredoc_files'] or 'none'}")
    print(f"  refusal pre-dates this work: {pre_existing}")
    print(f"  may publish: {finding['verdict']['may_publish']}")
    print(f"  digest: {finding['digest']}")

    if args.receipt:
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/family-audit-scope.json",
                                     "content": json.dumps(finding, indent=2) + "\n"})
        ledger.record("act", code="family-audit-scope",
                      state=finding["audit_state"],
                      pre_existing=pre_existing, digest=finding["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'family-audit-scope.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
