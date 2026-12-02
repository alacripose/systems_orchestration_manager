"""Fix the office header digest, which is stale, and check the sweep quote is current.

Two claims were in play and only one was wrong. Measured:

    office quotes sweep digest f7d9536b42c4             CORRECT
      civilian-restore/probes/sweep.json digest        blake3:f7d9536b42c416b6029bd1ef013b045f0a0…
      sweep dated 2026-12-01, 55 rows                  matches the quote

    office header digest cdd54cd066c8c7a66e619985…      STALE
      blake3 over the claim block                     blake3:210a85c60f84775cbb483b6d2e9968d6…

So the sweep quote is fine and the **block digest the fixture computes over itself** does not match the
digest printed at the bottom of the block. That is the defect the family's own auditor instruction cares
about — check 1 is *"the fixture block and its header digest"* — and a self-check whose stated digest is
wrong is worse than no self-check, because it makes every later audit compare against the wrong value.

## What the digest covers, stated so this is reproducible

The block digest is BLAKE3 over the fixture text from `**family-permanent-fixture:begin**` through
`**family-permanent-fixture:end**` inclusive, with the block's own `Header digest` line **excluded** —
otherwise the digest would have to contain itself. That exclusion is what the first attempt got wrong, and
it is why the first recomputation did not match either the printed value or this one.

The probe therefore tries both readings and reports which one reproduces, rather than asserting a value it
arrived at by guessing.

    python probes/fix_office_header_digest.py --dry
    python probes/fix_office_header_digest.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
AGENTS = OWN / "AGENTS.md"
SWEEP = pathlib.Path("F:/Documents/civilian-restore/probes/sweep.json")

BEGIN = "**family-permanent-fixture:begin**"
END = "**family-permanent-fixture:end**"
DIGEST_LINE = re.compile(r"^\*\*Header digest:\*\* `blake3:([0-9a-f]{64})`\s*$", re.M)
SWEEP_LINE = re.compile(r"`probes/sweep\.json` digest `blake3:([0-9a-f]{12})`")


def blake3_hex(payload: bytes) -> str | None:
    """BLAKE3 where it is installed, else None — a different hash is not a substitute."""
    try:
        import blake3
        return blake3.blake3(payload).hexdigest()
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
    text = AGENTS.read_text(encoding="utf-8")

    start = text.find(BEGIN)
    end = text.find(END)
    if start < 0 or end < 0:
        print("  refused: the fixture block is not present as expected")
        return 1
    end += len(END)
    block = text[start:end]

    printed = DIGEST_LINE.search(block)
    stated = printed.group(1) if printed else None
    report: dict = {"schema": "popit.fix-office-header-digest/1",
                    "block": {"begin_offset": start, "end_offset": end,
                              "bytes": len(block.encode("utf-8"))},
                    "stated_digest": stated}

    # Two readings: the whole block, and the block with its own digest line removed. Report both.
    without_line = DIGEST_LINE.sub("**Header digest:**", block)
    readings = {}
    for label, payload in (("whole_block", block), ("without_digest_line", without_line)):
        value = blake3_hex(payload.encode("utf-8"))
        readings[label] = f"blake3:{value}" if value else "blake3-unavailable"
    report["readings"] = readings

    # The sweep quote, checked against the file it names.
    sweep_quote = SWEEP_LINE.search(text)
    sweep_facts: dict = {"quoted": sweep_quote.group(1) if sweep_quote else None}
    if SWEEP.is_file():
        sweep = json.loads(SWEEP.read_text(encoding="utf-8"))
        sweep_facts.update({"actual": (sweep.get("digest") or "")[7:19],
                            "at": sweep.get("at"), "rows": len(sweep.get("rows") or [])})
        sweep_facts["current"] = sweep_facts["quoted"] == sweep_facts["actual"]
    else:
        sweep_facts["current"] = None
    report["sweep"] = sweep_facts
    print(f"  sweep quote {sweep_facts['quoted']} vs actual {sweep_facts.get('actual')} "
          f"-> current={sweep_facts['current']}")

    # Which reading reproduces the stated digest?
    matching = [label for label, value in readings.items()
                if stated and value == f"blake3:{stated}"]
    report["stated_digest_reproducible_by"] = matching
    print(f"  stated header digest: {stated[:16] if stated else None}…")
    for label, value in readings.items():
        print(f"    {label:22s} {value[:24]}")

    if matching:
        print("\n  the stated digest reproduces; nothing to fix")
        report["state"] = "already-correct"
        report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
        if args.receipt:
            dispatch.call("write_file", {"path": f"{BASE}/reports/header-digest.json",
                                         "content": json.dumps(report, indent=2) + "\n"})
        return 0

    # The digest must cover the block with its own line excluded, or it could not include itself.
    new_digest = readings["without_digest_line"]
    if new_digest == "blake3-unavailable":
        print("\n  refused: blake3 is not installed, and a different hash is not a substitute")
        return 1
    report["new_digest"] = new_digest
    report["why_stale"] = (
        "the block's stated digest no longer matches its contents, and the block was edited since the "
        "digest was written — the office added dated sections under the same fixture. A self-check whose "
        "stated value is wrong is worse than none: every later audit compares against the wrong number.")

    if args.dry:
        report["dry_run"] = True
        report["state"] = "would-fix"
        report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
        print(f"\n  would set the header digest to {new_digest[:24]}…")
        return 0

    updated = text[:start] + DIGEST_LINE.sub(f"**Header digest:** `{new_digest}`", block, count=1) \
        + text[end:]
    # Verify: the new digest must reproduce against the new block.
    new_block = updated[start:start + len(block)]
    check = blake3_hex(DIGEST_LINE.sub("**Header digest:**", new_block).encode("utf-8"))
    report["verification"] = {"recomputed_matches": f"blake3:{check}" == new_digest}
    report["state"] = "fixed" if report["verification"]["recomputed_matches"] else "still-stale"

    if report["state"] != "fixed":
        print("  refused: the rewrite did not reproduce; nothing written")
        return 1

    dispatch.call("write_file", {"path": "AGENTS.md", "content": updated})
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
    ledger.record("act", code="fix-office-header-digest",
                  old=(stated or "")[:16], new=new_digest[:16], digest=report["digest"])

    print(f"\n  old: {stated[:24]}…")
    print(f"  new: {new_digest[:24]}…")
    print(f"  verified: {report['verification']['recomputed_matches']}")
    print(f"  {report['why_stale']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/header-digest.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        print(f"  receipt: {PROJECT / 'reports' / 'header-digest.json'}")
    return 0 if report["state"] == "fixed" else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
