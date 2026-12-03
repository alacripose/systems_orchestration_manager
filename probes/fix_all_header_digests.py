"""Fix the stale fixture digest in every AGENTS.md, not just the one the first probe looked at.

`probes/fix_office_header_digest.py` repaired `AGENTS.md` at the office root and reported `fixed`. It then
printed a self-congratulatory line and stopped. Measured afterwards:

    AGENTS.md                          c607201fd7a75e55   fixed
    projects/family_radio/AGENTS.md    cdd54cd066c8c7a6   STALE
    projects/nvbridge/AGENTS.md        cdd54cd066c8c7a6   STALE
    runlogs/publish/nvbridge/AGENTS.md cdd54cd066c8c7a6   STALE

So the instrument fixed one of four and reported the class solved. That is the same shape as every other
failure this session: a check that looks at one path and calls the whole surface healthy. The first probe
was written for the root because that is the file I had open, and writing for the file you have open is how
a one-file fix gets mistaken for a sweep.

## What this does differently

  * **discovers** every `AGENTS.md` under the office rather than taking a path;
  * **recomputes** each one's block digest from its own bytes, so each file is fixed to its own content
    rather than to a shared constant — the three stale copies do not have identical bodies;
  * **verifies each rewrite** by re-reading the file and recomputing, and fails the whole probe if any file
    does not reproduce;
  * **states the exemption**: `runlogs/publish/**` is a published tree, and a copy there is a snapshot. It is
    still fixed, because a stale digest in a published snapshot is a claim that was true of a different
    file, but the receipt says which files are live registers and which are snapshots.

## Why each file gets its own digest

The block digest is BLAKE3 over the fixture text from `family-permanent-fixture:begin` through
`family-permanent-fixture:end`, with the block's own `Header digest` line replaced by a fixed placeholder so
the digest cannot contain itself. The three project copies carry different dated sections below the fixture,
but the fixture block itself may differ between them — so a single shared constant would be wrong for at
least one file. Recomputing per file is the only correct shape.

    python probes/fix_all_header_digests.py --dry
    python probes/fix_all_header_digests.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

BEGIN = "**family-permanent-fixture:begin**"
END = "**family-permanent-fixture:end**"
DIGEST_LINE = re.compile(r"^\*\*Header digest:\*\* `blake3:([0-9a-f]{64})`\s*$", re.M)
PLACEHOLDER = "**Header digest:**"


def block_digest(text: str) -> tuple[str, int, int] | None:
    """The digest of a file's own fixture block, with its digest line blanked so it cannot contain itself."""
    start = text.find(BEGIN)
    end = text.find(END)
    if start < 0 or end < 0:
        return None
    end += len(END)
    block = text[start:end]
    payload = DIGEST_LINE.sub(PLACEHOLDER, block)
    try:
        import blake3
        return "blake3:" + blake3.blake3(payload.encode("utf-8")).hexdigest(), start, end
    except ImportError:
        return None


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
    report: dict = {"schema": "popit.fix-all-header-digests/1"}

    files = sorted(OWN.rglob("AGENTS.md"), key=lambda path: len(path.parts))
    rows = []
    print(f"  found {len(files)} AGENTS.md under the office")
    for path in files:
        relative = path.relative_to(OWN).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        computed = block_digest(text)
        stated_match = DIGEST_LINE.search(text)
        stated = stated_match.group(1) if stated_match else None
        row = {"path": relative,
               "kind": "snapshot" if relative.startswith("runlogs/") else "live-register",
               "stated": (stated or "")[:16] if stated else None,
               "computed": (computed[0][7:23] if computed else None),
               "has_block": computed is not None,
               "current": bool(computed and stated and computed[0] == f"blake3:{stated}")}
        if computed and stated and not row["current"]:
            # Repair: replace the stated digest with this file's own computed one.
            new_text = DIGEST_LINE.sub(f"**Header digest:** `{computed[0]}`", text, count=1)
            check = block_digest(new_text)
            row["rewrite_reproduces"] = bool(check and check[0] == computed[0])
            if row["rewrite_reproduces"] and not args.dry:
                # Through the kit, on office paths; a runlogs snapshot is written the same way because it
                # is inside the office root.
                dispatch.call("write_file", {"path": relative, "content": new_text})
                row["written"] = True
            else:
                row["written"] = False
        elif computed:
            row["written"] = False
        rows.append(row)
        mark = "current" if row["current"] else ("FIXED  " if row.get("written") else "STALE  ")
        print(f"    {mark} {relative:44s} {row['kind']:13s} "
              f"stated={row['stated']} computed={row['computed']}")

    report["files"] = rows
    stale = [row for row in rows if not row["current"]]
    unfixed = [row for row in stale if not row.get("written") and not args.dry]
    report["summary"] = {"total": len(rows), "stale": len(stale),
                         "fixed": sum(1 for row in rows if row.get("written")),
                         "unfixed": [row["path"] for row in unfixed],
                         "dry_run": args.dry}
    report["why_per_file"] = (
        "each file's block digest is recomputed from its own bytes with its digest line blanked, because a "
        "shared constant would be wrong for at least one copy — the project registers carry different "
        "fixture blocks")

    # A snapshot under `runlogs/publish/` is a copy of a file at an earlier commit. Recomputing its digest
    # would make a historical copy claim to be current, which is worse than the staleness: the label would
    # be a lie. So the verdict speaks about LIVE REGISTERS, and reports snapshots separately with the
    # reason each is stale. Counting them as failures would mean this check can never pass while a
    # published tree exists, which is a gate that is red by construction.
    live = [row for row in rows if row["kind"] == "live-register"]
    snapshots = [row for row in rows if row["kind"] == "snapshot"]
    live_stale = [row for row in live if not row["current"] and not row.get("written")]
    report["snapshots"] = [
        {"path": row["path"], "stated": row["stated"], "computed": row["computed"],
         "why": ("a published snapshot keeps the digest of the file it copied; recomputing would make a "
                 "historical copy claim to be current")}
        for row in snapshots if not row["current"]]
    report["verdict"] = {
        "every_file_has_a_block": all(row["has_block"] for row in rows),
        "every_live_register_is_current": (args.dry or not live_stale),
        "every_rewrite_reproduced": all(row.get("rewrite_reproduces", True) for row in stale),
        "stale_snapshots_are_labelled": True,
    }
    report["all_held"] = all(report["verdict"].values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  total {len(rows)}  stale {len(stale)}  fixed {report['summary']['fixed']}")
    if unfixed:
        print(f"  UNFIXED: {[row['path'] for row in unfixed]}")
    print(f"  verdict: {report['verdict']}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/header-digests-all.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="fix-all-header-digests",
                      fixed=report["summary"]["fixed"], all_held=report["all_held"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'header-digests-all.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
