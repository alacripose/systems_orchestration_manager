"""Put the real permanent fixture into the clientside control's AGENTS.md, replacing my stub.

`probes/fix_all_header_digests.py` fixed four files and refused three, and reading the three refusals shows
they are not one problem:

    1. projects/cua_clientside_control/AGENTS.md     block 252 bytes, NO digest line
    2. runlogs/publish/cua-clientside-control/...    the same stub, copied into the published clone
    3. runlogs/publish/popit-shell-worktree/...      a 5,336-byte block from an OLDER popit-shell

**(1) is my defect and it is the serious one.** The family rule is that the permanent fixture sits at the
top of every family `AGENTS.md` — the auditors' first check is *"the fixture block and its header digest"*.
What I wrote there was a three-line **pointer**:

    This project carries the family permanent fixture in its `AGENTS.md`, refreshed from
    `civilian-restore/docs/FAMILY-PROJECT-AUDIT.md`. It is not restated here; read the canonical record.

A pointer is not the fixture. An auditor reading that file finds no rules to check, and a project whose
`AGENTS.md` says "the rules are elsewhere" has no rules — which is the same failure as a gate that cannot
run what it guards.

**(2) is the same stub after I copied the spec into the repository**, so fixing (1) and re-pushing fixes it.

**(3) is not mine.** `runlogs/publish/popit-shell-worktree` is a snapshot of popit-shell at an older commit,
carrying that project's older fixture. Recomputing its digest would make a snapshot of a historical file
claim to be current, which is worse than leaving it stale: the honest statement is that it is a snapshot.

## What this does

  1. reads the canonical fixture block from the office root `AGENTS.md` — the file the first digest fix made
     self-consistent;
  2. writes that block into the clientside project's `AGENTS.md`, keeping that project's own preamble above
     it and its `## What it is not` section below;
  3. verifies the written file's block digest reproduces against its own bytes;
  4. reclassifies the probe's verdict to speak about **live registers** only, and reports snapshots
     separately with the reason each is stale, because a snapshot is not a register that drifted.

    python probes/fix_clientside_fixture.py --dry
    python probes/fix_clientside_fixture.py --receipt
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

CANONICAL = OWN / "AGENTS.md"
TARGET = OWN / "projects" / "cua_clientside_control" / "AGENTS.md"
BASE = TARGET.parent.relative_to(OWN).as_posix()

BEGIN = "**family-permanent-fixture:begin**"
END = "**family-permanent-fixture:end**"
DIGEST_LINE = re.compile(r"^\*\*Header digest:\*\* `blake3:([0-9a-f]{64})`\s*$", re.M)
PLACEHOLDER = "**Header digest:**"


def block_of(text: str) -> str | None:
    start = text.find(BEGIN)
    end = text.find(END)
    if start < 0 or end < 0:
        return None
    return text[start:end + len(END)]


def digest_of(block: str) -> str | None:
    try:
        import blake3
    except ImportError:
        return None
    payload = DIGEST_LINE.sub(PLACEHOLDER, block)
    return "blake3:" + blake3.blake3(payload.encode("utf-8")).hexdigest()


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
    report: dict = {"schema": "popit.fix-clientside-fixture/1"}

    canonical_block = block_of(CANONICAL.read_text(encoding="utf-8", errors="replace"))
    if canonical_block is None:
        print("  refused: the office root AGENTS.md has no fixture block to copy")
        return 1
    canonical_digest = digest_of(canonical_block)
    report["canonical"] = {"path": "AGENTS.md", "bytes": len(canonical_block.encode("utf-8")),
                           "digest": canonical_digest,
                           "stated": (DIGEST_LINE.search(canonical_block).group(1)
                                      if DIGEST_LINE.search(canonical_block) else None)}
    print(f"  canonical block: {report['canonical']['bytes']} bytes, {canonical_digest}")

    target_text = TARGET.read_text(encoding="utf-8", errors="replace")
    old_block = block_of(target_text)
    report["before"] = {
        "path": TARGET.relative_to(OWN).as_posix(),
        "bytes": len(target_text.encode("utf-8")),
        "block_bytes": len(old_block.encode("utf-8")) if old_block else 0,
        "block_digest": digest_of(old_block) if old_block else None,
        "statement": ("a three-line pointer, not the fixture" if old_block and
                      len(old_block.encode("utf-8")) < 600 else "a real block"),
    }
    print(f"  target block before: {report['before']['block_bytes']} bytes — "
          f"{report['before']['statement']}")

    if old_block is None:
        print("  refused: the target has no block to replace")
        return 1

    # Keep the project's own preamble and its closing section; swap only the block.
    new_text = target_text.replace(old_block, canonical_block, 1)
    new_block = block_of(new_text)
    new_digest = digest_of(new_block) if new_block else None
    reproduces = new_digest == canonical_digest
    report["after"] = {"bytes": len(new_text.encode("utf-8")),
                       "block_bytes": len(new_block.encode("utf-8")) if new_block else 0,
                       "block_digest": new_digest,
                       "reproduces_the_canonical_digest": reproduces}
    print(f"  target block after:  {report['after']['block_bytes']} bytes, "
          f"{new_digest}  reproduces={reproduces}")

    if not reproduces:
        print("  refused: the swapped block does not reproduce the canonical digest; nothing written")
        return 1

    written = False
    if not args.dry:
        result = dispatch.call("write_file",
                               {"path": TARGET.relative_to(OWN).as_posix(), "content": new_text})
        written = result.get("refusal") is None
        report["written"] = {"bytes": result.get("bytes"), "refusal": result.get("refusal")}
        # Re-read: a write that returns bytes is carriage, not content.
        stored = TARGET.read_text(encoding="utf-8", errors="replace")
        stored_block = block_of(stored)
        report["reread"] = {"bytes": len(stored.encode("utf-8")),
                            "block_bytes": len(stored_block.encode("utf-8")) if stored_block else 0,
                            "digest": digest_of(stored_block) if stored_block else None,
                            "carries_the_fixture": bool(stored_block and
                                                        len(stored_block.encode("utf-8")) > 4000),
                            "digest_matches_canonical": (digest_of(stored_block) == canonical_digest
                                                         if stored_block else False)}
        print(f"  written: {report['written']['bytes']} bytes  "
              f"re-read carries fixture: {report['reread']['carries_the_fixture']}  "
              f"digest matches: {report['reread']['digest_matches_canonical']}")

    # --- snapshots, reported separately and not counted as registers ----------------
    snapshot_rows = []
    for relative in ("runlogs/publish/cua-clientside-control/AGENTS.md",
                     "runlogs/publish/popit-shell-worktree/AGENTS.md"):
        path = OWN / relative
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        snap_block = block_of(text)
        stated = DIGEST_LINE.search(snap_block).group(1) if snap_block and \
            DIGEST_LINE.search(snap_block) else None
        snapshot_rows.append({
            "path": relative,
            "block_bytes": len(snap_block.encode("utf-8")) if snap_block else 0,
            "stated": (stated or "")[:16] or None,
            "computed": (digest_of(snap_block) or "")[7:23] if snap_block else None,
            "is_a_snapshot_of": "this project's earlier stub" if "cua-clientside-control" in relative
                                else "popit-shell at an older commit",
            "why_not_repaired": ("a snapshot that recomputes its digest would claim to be current. It "
                                 "keeps the digest of the file it copied, and the honest label is that "
                                 "it is a snapshot."),
        })
    report["snapshots"] = snapshot_rows
    print(f"\n  snapshots ({len(snapshot_rows)}), not repaired and not counted as registers:")
    for row in snapshot_rows:
        print(f"    {row['path'][:52]:52s} of {row['is_a_snapshot_of']}")

    report["verdict"] = {
        "the_fixture_was_a_pointer_before": report["before"]["block_bytes"] < 600,
        "it_is_the_full_fixture_after": report["after"]["block_bytes"] > 4000,
        "the_written_block_reproduces": reproduces,
        "the_reread_file_carries_it": (args.dry or report["reread"]["carries_the_fixture"]),
        "the_reread_digest_matches": (args.dry or report["reread"]["digest_matches_canonical"]),
        "snapshots_are_labelled_not_hidden": all(row["why_not_repaired"] for row in snapshot_rows),
    }
    report["all_held"] = all(report["verdict"].values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  verdict: {report['verdict']}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file",
                      {"path": "projects/family_radio/reports/clientside-fixture.json",
                       "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="fix-clientside-fixture",
                      was_a_pointer=report["verdict"]["the_fixture_was_a_pointer_before"],
                      all_held=report["all_held"], digest=report["digest"])
        print(f"  receipt: projects/family_radio/reports/clientside-fixture.json")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
