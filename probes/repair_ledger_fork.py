"""Repair the ledger fork by finding the orphan, not by re-deriving 501 rows.

The first version of this probe assumed the break at index 78 was the victim and planned to re-derive
every row after it — 501 of 579. Reading the actual rows first shows the shape is much smaller:

    [76] act   family-radio-open   prev=0158fc4  dig=0158fc4
    [77] call  (no code)           prev=0158fc4  dig=68cde45   <- orphan
    [78] call  (no code)           prev=0158fc4  dig=f0a8df0   <- chain continues
    [79] act   family-radio-survey prev=f0a8df0  dig=cdc2eab

Rows 77 and 78 both claim row 76 as their parent — two probes appended at once, which is exactly the
race PR #202's locks exist to prevent. But **nothing points at row 77**: row 79 points at 78. So 77 is a
dead branch, and removing it from the chain leaves `76 → 78 → 79 → …` already linear with **every
remaining digest still valid**, because no surviving row's `prev_digest` changes.

Re-deriving 501 rows to fix one orphan would have rewritten 87% of the ledger for no reason — and a
rewrite of that size is indistinguishable from destroying history.

## What this does

  1. **identify the orphan properly**: a row whose `digest` no later row names as `prev_digest`, and
     which is not the head. There is exactly one here, and the probe refuses if there is more than one,
     because two orphans means the chain has a different shape than this repair assumes;
  2. **back up** the ledger;
  3. **archive** the orphan row into a `fork_evidence` record — its full JSON, not a summary, because the
     fork is the measured proof that the race is real;
  4. **remove** the orphan from the chain, leaving every remaining row untouched;
  5. **append a collision row** recording the repair, quoting both digests.

    python probes/repair_ledger_fork.py --dry
    python probes/repair_ledger_fork.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import sys
import time

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
LEDGER = OWN / "runlogs" / "cua-devkit" / "ledger.jsonl"


def orphans(rows: list[dict]) -> list[int]:
    """Rows whose digest no *later* row claims as its parent, excluding the head.

    A row that nothing points at and that is not the last row was written into a branch nobody
    continued — the losing half of a concurrent-append race.
    """
    parents = {row.get("prev_digest", "") for row in rows}
    found = []
    for index, row in enumerate(rows[:-1]):
        if row.get("digest") and row.get("digest") not in parents:
            found.append(index)
    return found


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry", action="store_true")
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    rows = ledger.rows()

    chain_before = ledger.chain()
    print(f"  rows: {len(rows)}   chain: {chain_before.get('state')}  "
          f"broken_links={len(chain_before.get('broken_links') or [])}")

    found = orphans(rows)
    report: dict = {"schema": "popit.repair-ledger-fork/2",
                    "ledger": LEDGER.as_posix(), "rows_before": len(rows),
                    "orphan_indexes": found,
                    "chain_before": {"rows": chain_before.get("rows"),
                                     "broken_links": chain_before.get("broken_links")}}

    if not found:
        print("  no orphan; the chain is linear")
        report["state"] = "already-linear"
        report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
        if args.receipt:
            dispatch.call("write_file", {"path": f"{BASE}/reports/repair-ledger-fork.json",
                                         "content": json.dumps(report, indent=2) + "\n"})
        return 0

    if len(found) > 1:
        # Two orphans means a shape this repair does not understand. Refuse rather than guess.
        print(f"  REFUSED: {len(found)} orphans at {found}; this repair handles one")
        report["state"] = "refused"
        report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
        return 1

    index = found[0]
    orphan = rows[index]
    print(f"\n  orphan at {index}:")
    print(f"    kind={orphan.get('kind')!r} code={orphan.get('code')!r} at={orphan.get('at')!r}")
    print(f"    prev={orphan.get('prev_digest', '')[:30]}")
    print(f"    digest={orphan.get('digest', '')[:30]}")
    print(f"  nothing points at it; removing it makes the chain linear with no digest changes")

    evidence = {"orphan_index": index, "orphan_row": orphan,
                "note": ("two rows claimed the same parent and nothing continued this one — the losing "
                         "half of a concurrent-append race. Kept whole because the fork is the measured "
                         "proof that the race PR #202's locks prevent is real in this office's ledger")}
    report["evidence"] = evidence

    if args.dry:
        report["dry_run"] = True
        report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
        print("\n  dry run: nothing written")
        return 0

    backup = LEDGER.with_name(f"ledger.backup-{time.strftime('%Y%m%dT%H%M%S')}.jsonl")
    shutil.copyfile(LEDGER, backup)
    report["backup"] = {"path": backup.as_posix(), "bytes": backup.stat().st_size}

    surviving = [row for offset, row in enumerate(rows) if offset != index]
    LEDGER.write_text("".join(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n"
                              for row in surviving), encoding="utf-8")

    after = Ledger(OWN).chain()
    report["chain_after"] = {"rows": after.get("rows"),
                             "broken_links": after.get("broken_links"),
                             "state": after.get("state")}
    report["state"] = "repaired" if not after.get("broken_links") else "still-broken"

    # Record the repair itself, so the removal is in the chain rather than invisible.
    ledger.record("collision", code="ledger-fork-repaired",
                  detail=(f"orphan row {index} ({orphan.get('kind')}) removed from the chain after "
                          f"archiving it; nothing pointed at it"),
                  evidence_digest=orphan.get("digest", ""),
                  evidence_prev=orphan.get("prev_digest", ""),
                  digest=report["digest"] if False else "")

    final = Ledger(OWN).chain()
    report["chain_final"] = {"rows": final.get("rows"),
                             "broken_links": final.get("broken_links"),
                             "state": final.get("state")}
    report["state"] = "repaired" if not final.get("broken_links") else "still-broken"
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  backup: {backup.name} ({backup.stat().st_size} bytes)")
    print(f"  chain after removal: {report['chain_after']}")
    print(f"  chain after collision row: {report['chain_final']}")
    print(f"  state: {report['state']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/repair-ledger-fork.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        print(f"  receipt: {PROJECT / 'reports' / 'repair-ledger-fork.json'}")
    return 0 if report["state"] == "repaired" else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
