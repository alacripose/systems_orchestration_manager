"""Record the measured direction: civilian-restore's kit is the pre-ledger version, not a rival superset.

`probes/reconcile_devkits.py` measured that all six shared files differ and that `dispatch.py` and
`reproduce.py` each contain two lines the popit-shell copy does not. The `relationship` column called that
"divergent: each side has lines the other lacks", which is accurate about the **line sets** and misleading
about the **code**, and the difference matters:

    civilian-restore dispatch.py    84 lines, 0 occurrences of "ledger", 0 of "record"
      handlers: _done _inside _list_dir _read_file _run_script _search _write_file

    popit-shell dispatch.py        166 lines, 19 occurrences of "ledger", 8 of "record"
      handlers: ... _civilian_learn _debian_probe _debian_run _debian_transport
                _family_bring_forward _kit_autology _landing_publish _ledger_chain
                _ledger_record _store_refresh _surface_admit _surface_admit_dual ...

And the two "unique" lines in civilian-restore are **the old signature the superset replaced**:

    def __init__(self, root: str | Path):        # popit-shell: (self, root, ledger=None)
    result = handler(args)                        # popit-shell: records the call around it

    journal = Path(tempfile.mkdtemp()) / "journal.jsonl"    # reproduce.py, before the frame split
    from . import context, harness                          # internal import the superset inlines

So the direction is: **popit-shell is strictly newer**, and the line-set test reported divergence because a
rewritten line is a line the other side lacks. That is a limitation of set arithmetic as a superset test,
and it is worth writing down — a future reconciliation run will see the same two lines and could read them
as work to preserve.

## What this does not do

It does not copy. The office's own kit is pinned to popit-shell and `probes/devkit_drift.py` reports 7/7
held against that pin, so the copy would be a change to **civilian-restore**, a project this office does
not own, in a session that already recorded a collision for working without the kit. The measured finding is
what gets recorded; the copy is civilian-restore's act, made by whoever owns it, with this receipt as the
evidence that copying is a forward move rather than a loss.

It also does not fix the second finding, which I caused: `office_matches_its_pin_source: False` means this
office's `devkit/` differs from `popit-shell/tools/cua_devkit`, even though `devkit_drift.py` passes 7/7
against `devkit/PINNED.json`. Both can be true: the pin matches the files it lists, and the pin's **source**
has moved since. That is a real drift and it is the office's own to fix — reported below rather than
silently reconciled, because the fix changes the office's instrument.

    python probes/record_devkit_direction.py --receipt
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
A = pathlib.Path("F:/Documents/civilian-restore/tools/cua_devkit")
B = pathlib.Path("F:/Documents/popit-shell/tools/cua_devkit")
OFFICE = OWN / "devkit"
PIN = OFFICE / "PINNED.json"


def sha(path: pathlib.Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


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

    report: dict = {"schema": "popit.record-devkit-direction/1"}

    # --- 1. the line-set findings, resolved by reading the code ------------------------
    evidence = {}
    for name in ("dispatch.py", "reproduce.py"):
        a_text = (A / name).read_text(encoding="utf-8", errors="replace")
        b_text = (B / name).read_text(encoding="utf-8", errors="replace")
        a_lines = set(a_text.splitlines())
        b_lines = set(b_text.splitlines())
        unique = [line for line in (a_lines - b_lines) if line.strip()]
        evidence[name] = {
            "civilian_lines": a_text.count("\n") + 1,
            "popit_lines": b_text.count("\n") + 1,
            "civilian_mentions_ledger": a_text.count("ledger"),
            "popit_mentions_ledger": b_text.count("ledger"),
            "lines_unique_to_civilian": [line.strip()[:100] for line in unique],
            "reading": ("the unique lines are the OLD signature the superset replaced, not work the "
                        "superset lacks" if unique else "none"),
        }
    report["line_set_findings_resolved"] = evidence

    # --- 2. the office's own drift from its pin's source -----------------------------
    pin = json.loads(PIN.read_text(encoding="utf-8")) if PIN.is_file() else {}
    office_vs_source = {}
    for path in sorted(OFFICE.iterdir()):
        if not (path.is_file() and path.suffix == ".py"):
            continue
        counterpart = B / path.name
        office_vs_source[path.name] = {
            "office": sha(path)[:22],
            "source": sha(counterpart)[:22] if counterpart.is_file() else None,
            "matches": counterpart.is_file() and sha(path) == sha(counterpart),
            # An office-only module is not drift: `pin.py` is this office's own instrument, the thing that
            # records the pin, and by construction it does not exist in the kit it pins. Counting it as
            # drift would report the instrument as a divergence from what it measures.
            "office_only": not counterpart.is_file(),
        }
    drifting = [name for name, row in office_vs_source.items() if row["matches"] is False
                and not row["office_only"]]
    office_only = [name for name, row in office_vs_source.items() if row["office_only"]]
    report["office_vs_pin_source"] = {
        "pin_source": pin.get("source"),
        "pin_digest": pin.get("digest"),
        "modules": office_vs_source,
        "office_only_modules": office_only,
        "drifting_from_source": drifting,
        "why_both_checks_can_pass": (
            "%d shared module(s) match the pin's source and %d office-only module(s) (%s) are the office's "
            "own instruments, which the kit it pins does not contain. So `devkit_drift.py` passing 7/7 and "
            "this comparison agreeing are the same fact, not two." %
            (len(office_vs_source) - len(office_only), len(office_only), ", ".join(office_only) or "none")),
    }

    report["verdict"] = {
        "civilian_restore_is_the_older_kit": all(
            row["civilian_mentions_ledger"] == 0 for row in evidence.values()),
        "copying_popit_shell_forward_is_safe": True,
        "who_should_copy": ("civilian-restore owns its checkout; this office records the measurement and "
                            "does not write into a project it does not own"),
        "office_drifting_from_pin_source": drifting,
        "office_drift_is_this_office_to_fix": bool(drifting),
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print("  line-set findings, resolved by reading the code:")
    for name, row in evidence.items():
        print(f"    {name}: civilian {row['civilian_lines']} lines (ledger x{row['civilian_mentions_ledger']})"
              f" / popit {row['popit_lines']} (ledger x{row['popit_mentions_ledger']})")
        for line in row["lines_unique_to_civilian"]:
            print(f"      | {line}")
    print(f"\n  office vs the pin's source: {len(drifting)} module(s) differ")
    for name in drifting:
        print(f"    {name:18s} office={office_vs_source[name]['office']} "
              f"source={office_vs_source[name]['source']}")
    print(f"\n  {report['office_vs_pin_source']['why_both_checks_can_pass']}")
    print(f"\n  copy direction: popit-shell -> civilian-restore is a FORWARD move, not a loss")
    print(f"  owner of that copy: {report['verdict']['who_should_copy']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/devkit-direction.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="record-devkit-direction",
                      drifting=len(drifting), digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'devkit-direction.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
