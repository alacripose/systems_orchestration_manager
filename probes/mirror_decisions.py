"""Mirror the family_radio owner answers into the family authority log, per convention.

The owner answered "**Both**" on where the decision record lives:

  * project-local `projects/family_radio/decisions.json` — already written, versioned with the schemas
    it constrains;
  * an append-only row under the family's authority log — which on this machine is
    `/home/alacrity/civilian-restore/logs/authority/`, the path the permanent fixture names for owner
    rulings ("Ruling paths: every owner-ruling path in this header is project-qualified").

The fixture's own naming convention is `YYYY-MM-DD-<slug>.jsonl`, one JSON row per line, and the
owner-rulings it cites are exactly that shape. So this appends one row in that shape rather than
inventing a new file type.

Two things this must not do:

  * it must not overwrite an existing authority row — the log is append-only;
  * it must not claim an authority it does not have. These are **design answers**, not owner rulings
    about family governance, so the row carries `authority: design-answer` and the project name.

    python probes/mirror_decisions.py --ticket <ticket> --receipt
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
AUTHORITY_DIR = "/home/alacrity/civilian-restore/logs/authority"
ROW_NAME = "2026-12-02-family-radio-renderer-design.jsonl"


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

    decisions_path = PROJECT / "decisions.json"
    if not decisions_path.is_file():
        print("  decisions.json is absent; run probes/family_radio_design_v2.py first")
        return 1
    decisions = json.loads(decisions_path.read_text(encoding="utf-8"))

    row = {
        "schema": "civilian-restore.authority-row/1",
        "at": "2026-12-02",
        "project": "family_radio",
        "authority": "design-answer",
        "source": "owner, in the systems orchestration office session, 2026-12-02",
        "subject": "family radio renderer design decisions",
        "answers": decisions.get("answers") or {},
        "decision_digest": decisions.get("digest", ""),
        "note": ("design answers for a project, recorded for auditability; not a governance ruling. "
                 "The renderer is popit-shell/spectrogram_voice.py, measured in use, and the corpus "
                 "is a descriptor source rather than an audio source."),
    }
    row["digest"] = digest({k: v for k, v in row.items() if k != "digest"})
    line = json.dumps(row, sort_keys=True, ensure_ascii=False)

    ledger = Ledger(OWN)
    debian = Debian(ledger)

    # Append-only: refuse to clobber. `>>` and nothing else, and the check runs first.
    exists = debian.run(f"test -f {AUTHORITY_DIR}/{ROW_NAME} && echo EXISTS || echo ABSENT",
                        ticket=args.ticket)
    present = "EXISTS" in (exists.get("stdout") or "")

    # The row goes through a file so nothing has to survive shell quoting, then over the carrier as
    # base64 — one line, no quotes, no `>` inside a quoted string, so the driver's shell cannot mangle
    # it. This is the append itself, not a preparation of one.
    local = PROJECT / "reports" / "authority-row.jsonl"
    dispatch = Dispatch(OWN, ledger)
    # Through the kit, not beside it: this probe's earlier version wrote this file with a bare
    # `write_text` and the office audit caught it as `act-outside-kit`. The row is office data, so it
    # belongs in the office's ledger of writes like every other byte here.
    dispatch.call("write_file", {"path": f"{BASE}/reports/authority-row.jsonl",
                                 "content": line + "\n"})
    import base64
    payload_b64 = base64.b64encode((line + "\n").encode("utf-8")).decode("ascii")

    append = {"state": "not-attempted", "refusal": ""}
    if not present:
        command = (f"mkdir -p {AUTHORITY_DIR} && "
                   f"printf '%s' '{payload_b64}' | base64 -d >> {AUTHORITY_DIR}/{ROW_NAME} && "
                   f"tail -1 {AUTHORITY_DIR}/{ROW_NAME} | head -c 200 && echo && "
                   f"wc -l < {AUTHORITY_DIR}/{ROW_NAME}")
        run = debian.run(command, ticket=args.ticket)
        append = {"state": run.get("state"), "exit": run.get("exit"),
                  "check": (run.get("stdout") or "")[-400:],
                  "refusal": run.get("refusal") or "",
                  "driver_task": run.get("driver_task")}
    else:
        append = {"state": "skipped-existing",
                  "refusal": "append-only: the row file already exists"}

    written = {"schema": "popit.mirror-decisions/1",
               "target": f"{AUTHORITY_DIR}/{ROW_NAME}",
               "existing": present, "row_digest": row["digest"],
               "decision_digest": decisions.get("digest", ""),
               "append": append,
               "state": "held" if append["state"] in ("executed", "skipped-existing") else "refused"}
    written["digest"] = digest({k: v for k, v in written.items() if k != "digest"})
    dispatch.call("write_file", {"path": f"{BASE}/reports/mirror-decisions.json",
                                 "content": json.dumps(written, indent=2) + "\n"})
    ledger.record("act", code="mirror-decisions", target=written["target"],
                  existing=present, append_state=append["state"],
                  digest=written["digest"])

    print(f"  authority dir: {AUTHORITY_DIR}")
    print(f"  row file:      {ROW_NAME}")
    print(f"  already there: {present}")
    print(f"  append:        {append['state']}  {append.get('refusal', '')}")
    if append.get("check"):
        print(f"  verified:      {append['check'][:240]}")
    print(f"  row digest:    {row['digest']}")
    print(f"  state:         {written['state']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
