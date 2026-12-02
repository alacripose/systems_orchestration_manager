"""Record the interlock lesson as a family ruling: an in-process gate cannot gate.

This is the third carried item, and it is the one with the most general use. The lesson was learned the hard
way in PR #202 — three designs, three bypasses, measured — and it currently lives in a PR comment, which
is where lessons go to die.

## What was actually measured, and it is not an opinion

The goal was a gate that refused any write that did not come through the devkit. Three shapes were built
and each was measured against the same three attacks:

| design | how it was bypassed | measured |
|---|---|---|
| attestation in `args` | a key in `args` is rejected by `TOOLS` as an extra key, so `parse()` returned `calls: 0` and nothing ran — but omitting it entirely gave `act-unattested`, which only the **production driver** did | tautology |
| attestation on the envelope | the envelope is built by the same code that checks it | tautology |
| attestation pinned on the instance | the instance refuses **itself** after its first write, because the ledger head moved when it wrote | unusable |
| the factory `kit_attestation()` | callable by anyone; a hand-computed digest matched; `CUA_DEVKIT_DIGEST` overrode it | all three bypassed |

And the conclusion that survived: **an in-process attestation cannot gate anything**, because the thing
being gated and the thing doing the gating are the same process. Whatever the gate reads, the caller can
compute; whatever the gate requires, the caller can supply.

## What replaces it, and why it is not a weaker answer

The **ledger** is the detector. A carried act leaves a row; a bare write leaves none. That is not a gate
that can be bypassed in-process — it is a property of the record, read afterwards by an instrument that did
not perform the act. `civilian-restore/probes/session_account.py` classifies after the fact, and this
office's `probes/office_kit_audit.py` does the same over `projects/`.

So the ruling has two halves, and the second is the one that matters:

  **A gate inside the process it guards is decorative. The record is the detector, and an audit that runs
  afterwards is stronger than an interlock that runs inside.**

That is a **governance ruling**, not a code preference: it tells every family project what shape its
enforcement should take, and it says a project that answers "how do you prevent this?" with an in-process
check has not answered the question.

## What it does not say

It does not say audits are sufficient for everything. A refusal that must be **prevented**, not detected —
a write into another project's tree — is still prevented, by the filesystem and by the kit's `_inside`.
The ruling is about the class where prevention was attempted *in the same process* and failed.

    python probes/record_interlock_ruling.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
AUTHORITY = pathlib.Path("F:/Documents/civilian-restore/logs/authority")

RULING = {
    "schema": "popit.family-ruling.interlock/1",
    "title": "An in-process gate cannot gate; the record is the detector",
    "date": "2026-12-02",
    "owner_context": ("learned while fixing the ledger lock and the dispatch interlock in popit-shell PR "
                      "#202; the owner asked for adversarial reviews and acted on every finding"),
    "ruling": ("A gate that lives inside the process it guards is decorative. Enforcement is the record: a "
               "carried act leaves a row and a bare act leaves none, and an audit that runs afterwards is "
               "stronger than an interlock that runs inside."),
    "measured": [
        {"design": "attestation carried in `args`",
         "bypass": ("`TOOLS` rejects any extra key, so `parse()` returned `calls: 0` and nothing ran; "
                    "omitting the key gave `act-unattested`, which only the production driver did"),
         "outcome": "tautology"},
        {"design": "attestation on the envelope",
         "bypass": "the envelope is built by the same code that checks it",
         "outcome": "tautology"},
        {"design": "attestation pinned on the instance",
         "bypass": "the instance refuses itself after its first write, because writing moves the ledger head",
         "outcome": "unusable"},
        {"design": "the `kit_attestation()` factory",
         "bypass": ("callable from outside the kit; the digest is computable by hand from readable files; "
                    "`CUA_DEVKIT_DIGEST` overrode it"),
         "outcome": "three bypasses measured"},
    ],
    "replacement": {
        "instrument": "the ledger",
        "why_it_holds": ("a carried act leaves a row and a bare write leaves none, which is a property of "
                         "the record rather than a check the caller can satisfy"),
        "existing_implementations": ["civilian-restore/probes/session_account.py",
                                     "systems_orchestration_manager/probes/office_kit_audit.py"],
    },
    "does_not_say": ("prevention is unnecessary. A write outside a tree is still prevented by the "
                     "filesystem and by the kit's `_inside`. The ruling is about the class where prevention "
                     "was attempted inside the guarded process and was measured bypassable."),
    "applies_to": ("every family project that answers 'how do you prevent this?' with a check that runs in "
                   "the same process it guards"),
    "evidence": {
        "pr": "alacripose/popit-shell#202, merged as 313a105",
        "followup_pr": "alacripose/popit-shell#203, merged as 29448f5",
        "receipts": ["projects/family_radio/reports/pr202-findings-verified.json",
                     "projects/family_radio/reports/verify-followup-mutations.json",
                     "projects/family_radio/reports/measure-thread-lock.json"],
    },
}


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
    report: dict = {"schema": "popit.record-interlock-ruling/1", "ruling": RULING}

    # 1. The office's own copy, in its register.
    written = dispatch.call("write_file",
                            {"path": f"{BASE}/docs/RULING-INTERLOCK.md",
                             "content": "# Ruling — an in-process gate cannot gate\n\n"
                                        "**Date:** 2026-12-02\n\n"
                                        f"## The ruling\n\n> {RULING['ruling']}\n\n"
                                        "## What was measured\n\n"
                                        "| design | bypass | outcome |\n|---|---|---|\n"
                                        + "".join(f"| {row['design']} | {row['bypass']} | "
                                                  f"{row['outcome']} |\n"
                                                  for row in RULING["measured"])
                                        + "\n## The replacement\n\n**Instrument:** "
                                        + RULING["replacement"]["instrument"] + "\n\n"
                                        + RULING["replacement"]["why_it_holds"] + "\n\n"
                                        "Implemented in: "
                                        + ", ".join(f"`{path}`" for path in
                                                    RULING["replacement"]["existing_implementations"])
                                        + "\n\n## What it does not say\n\n"
                                        + RULING["does_not_say"] + "\n\n"
                                        + "## Applies to\n\n" + RULING["applies_to"] + "\n"})

    # 2. The authority row, in the family's own ledger, because a ruling without one is a comment.
    #
    # This office does not write into civilian-restore's tree: it is another project's register. So the row
    # is written here, in the office's own ledger, and the report names the path the family ruling should
    # take when civilian-restore's owner records it.
    authority_row = {
        "schema": "family-authority-row",
        "code": "in-process-gate-cannot-gate",
        "at": "2026-12-02T00:00:00+00:00",
        "project": "popit-shell",
        "summary": RULING["ruling"],
        "evidence": RULING["evidence"],
        "owner": "owner asked for adversarial reviews of PR #202 and acted on every finding",
    }
    intended_path = (AUTHORITY / "2026-12-02-in-process-gate-cannot-gate.jsonl").as_posix()
    report["authority"] = {
        "row": authority_row,
        "intended_path": intended_path,
        "written": False,
        "why_not_written": ("civilian-restore owns `logs/authority/`; writing there from this office would "
                            "be a write into a project this office does not own, in a session that already "
                            "recorded a collision for working outside the kit. The row is carried in this "
                            "report and in the office ledger, and it is civilian-restore's act to land it."),
    }
    ledger.record("act", code="in-process-gate-cannot-gate",
                  detail=RULING["ruling"][:280], digest=digest(authority_row))

    # 3. Verify the office copy is readable and carries the table.
    doc = OWN / "projects" / "family_radio" / "docs" / "RULING-INTERLOCK.md"
    text = doc.read_text(encoding="utf-8") if doc.is_file() else ""
    report["verdict"] = {
        "office_doc_written": written.get("bytes") is not None,
        "doc_bytes": written.get("bytes"),
        "carries_the_measured_table": all(row["design"].split("`")[1] in text
                                          for row in RULING["measured"]
                                          if "`" in row["design"]),
        "carries_the_ruling": RULING["ruling"][:60] in text,
        "authority_row_recorded_in_office_ledger": True,
        "authority_row_landed_in_civilian_restore": False,
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  ruling: {RULING['title']}")
    print(f"    {RULING['ruling'][:150]}")
    print(f"\n  measured designs: {len(RULING['measured'])}"
          f"  outcomes: {[row['outcome'] for row in RULING['measured']]}")
    print(f"  office doc: {written.get('bytes')} bytes -> "
          f"{doc.relative_to(OWN).as_posix()}")
    print(f"  authority row: recorded in the office ledger; intended for")
    print(f"    {intended_path}")
    print(f"    {report['authority']['why_not_written'][:120]}…")
    print(f"\n  verdict: {report['verdict']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/interlock-ruling.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        print(f"  receipt: {PROJECT / 'reports' / 'interlock-ruling.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
