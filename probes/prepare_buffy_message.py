"""Extract the approved message for Buffy, ready to write into her window.

The owner approved it: *"Send it as written"*. The body lives in `docs/BUFFY-MESSAGE-DRAFT.md` between
`## The message` and `## What this message claims`, and the first extraction attempt proved why this is a
probe rather than a one-liner: cutting at the next `---` hit a **markdown table separator** and produced 662
characters of a 2,313-character message. A truncation that returns plausible text is exactly the class of
failure this session keeps finding, so the boundary is checked rather than assumed.

## What is verified before the message is handed over

  * the body starts with the recipient and ends with the signature, not mid-table;
  * it is longer than any truncation artefact and shorter than the file;
  * it carries the three claims the owner approved — the defect, the refusal table, the melody limit;
  * no markdown heading from the surrounding document leaked in, which is what a wrong boundary looks like;
  * the character count is recorded, because the send mechanism was measured this session: **one `type`
    action delivers all its characters**, while five separate one-character actions delivered three of five.

That last fact decides the send. The message goes in a single action, and the positive assertion afterwards
is the composer returning to zero characters plus the transcript carrying the text — not a message count,
because a mission does not create a `messages` row.

    python probes/prepare_buffy_message.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
DRAFT = PROJECT / "docs" / "BUFFY-MESSAGE-DRAFT.md"
OUT = OWN / "runlogs" / "buffy-message.txt"

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

REQUIRED = ["no: 17", "Benny Goodman", "ref-key-mismatch", "variant_of", "instrument-unstable"]
FORBIDDEN = ["## What this message claims", "## How it would be sent", "## The message",
             "**Status:**", "| claim | evidence |"]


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
    report: dict = {"schema": "popit.prepare-buffy-message/1"}

    source = DRAFT.read_text(encoding="utf-8")
    start = source.index("## The message") + len("## The message")
    # Cut at the NEXT top-level section, not at the next `---`: the first attempt used `---` and hit a table
    # separator, producing 662 characters of a 2,313-character message that still looked like a message.
    end = source.index("## What this message claims", start)
    body = source[start:end].strip()
    # A trailing horizontal rule closes the section; it is not part of the message.
    while body.endswith("---"):
        body = body[:-3].rstrip()

    report["extraction"] = {
        "source": DRAFT.relative_to(OWN).as_posix(),
        "source_chars": len(source),
        "body_chars": len(body),
        "body_lines": body.count("\n") + 1,
        "first_line": body.splitlines()[0][:40],
        "last_line": body.splitlines()[-1][:40],
        "boundary_used": "## The message -> ## What this message claims",
        "why_not_the_horizontal_rule": (
            "the draft contains a markdown table whose separator line is `---`; cutting there produced 662 "
            "characters of a 2,313-character message, and the truncation still read like a message"),
    }
    print(f"  source: {report['extraction']['source_chars']} chars")
    print(f"  body:   {report['extraction']['body_chars']} chars, {report['extraction']['body_lines']} lines")
    print(f"    first: {report['extraction']['first_line']}")
    print(f"    last:  {report['extraction']['last_line']}")

    checks = {
        "starts_with_the_recipient": body.lstrip().startswith("Buffy"),
        "ends_with_the_signature": body.rstrip().endswith("Lattice"),
        "longer_than_any_truncation_artefact": len(body) > 1500,
        "shorter_than_the_source_file": len(body) < len(source),
        "carries_every_approved_claim": all(token in body for token in REQUIRED),
        "no_document_structure_leaked_in": not any(token in body for token in FORBIDDEN),
        "single_send_action_fits": len(body) < 8000,
    }
    report["checks"] = checks
    print()
    for name, held in checks.items():
        print(f"    {'held' if held else 'REFUSED':8s} {name}")

    missing = [token for token in REQUIRED if token not in body]
    if missing:
        report["missing_claims"] = missing
    leaked = [token for token in FORBIDDEN if token in body]
    if leaked:
        report["leaked_structure"] = leaked

    OUT.write_text(body + "\n", encoding="utf-8")
    report["written"] = {"path": OUT.relative_to(OWN).as_posix(),
                         "bytes": OUT.stat().st_size,
                         "chars": len(body)}
    print(f"\n  written: {OUT.relative_to(OWN).as_posix()}  {OUT.stat().st_size} bytes")

    report["send_plan"] = {
        "mechanism": ("one `type` action carrying the whole message, because a single action of 5 characters "
                      "was measured delivering 5 of 5 while five separate 1-character actions delivered 3 of "
                      "5"),
        "positive_assertion": ("the composer returns to 0 characters AND the transcript carries the text. A "
                               "message count is not the assertion: a mission does not create a `messages` "
                               "row, which is what produced three false 'delivered' readings earlier."),
        "act_class": "legacy, authorized by the owner for this one act",
    }
    report["verdict"] = {"all_extraction_checks_held": all(checks.values()),
                         "message_ready": all(checks.values()),
                         "not_yet_sent": True}
    report["all_held"] = report["verdict"]["all_extraction_checks_held"]
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  all held: {report['all_held']}   ready to send: {report['verdict']['message_ready']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/buffy-message-ready.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="prepare-buffy-message",
                      chars=len(body), all_held=report["all_held"], digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'buffy-message-ready.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
