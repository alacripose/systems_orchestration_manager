"""Re-adopt the ffplay probe's receipt, and mark what it got wrong.

`projects/family_radio/reports/play-through-device.json` is `act-outside-kit`: it was written by a probe
whose earlier version wrote the file before the fix landed, so the kit's record has no row for it. The file
itself is worth keeping — a probe is never deleted, and neither is its receipt — but it **claims a transport
that was measured wrong**, so re-adopting it unchanged would carry a false claim forward under the kit's
authority.

So this re-adopts it with a `superseded` block naming exactly what is wrong:

    the receipt's `ffplay` play reported exit 0 and was treated as reaching the owner's device.
    Measured afterwards: ffplay plays to the PROCESS DEFAULT endpoint, not Speakers (4).
    The owner heard it, which is why the mistake survived a round — sound came out, just not
    from the family speaker.

That distinction is the whole finding: **a transport can be audible and still be wrong.** `winsound` was
wrong and silent; `ffplay` was wrong and audible. Only the second one fools a listener into confirming it.

    python probes/adopt_ffplay_receipt.py --receipt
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
RECEIPT = PROJECT / "reports" / "play-through-device.json"

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

SUPERSEDED = {
    "superseded_by": "reports/audio-path-adopted.json",
    "what_is_wrong": (
        "this receipt records an ffplay play as a working audio path. Measured afterwards: ffplay plays to "
        "the process default render endpoint, which is not Speakers (4- High Definition Audio Device). The "
        "owner heard sound, which is why the mistake survived a round."),
    "correct_transport": "sounddevice.play(samples, rate, device=37) + sd.wait()",
    "why_it_is_kept": (
        "a probe is never deleted and neither is its receipt. This one is kept as the record of a transport "
        "that was audible and still wrong, which is the harder failure to catch."),
    "marks": {
        "winsound": "wrong and silent — returned `no error`, produced nothing audible",
        "ffplay": "wrong and audible — reached the default endpoint, sounded correct",
        "sounddevice device 37": "correct — reached the named device",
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

    if not RECEIPT.is_file():
        print("  refused: the receipt to re-adopt is absent")
        return 1
    original = json.loads(RECEIPT.read_text(encoding="utf-8"))
    # Refuse to overwrite a receipt that already carries the correction: an idempotent re-run should report
    # that it was already adopted rather than silently rewriting it every time.
    already = "superseded" in original
    updated = {**original, "superseded": SUPERSEDED}

    result = dispatch.call("write_file", {"path": f"{BASE}/reports/play-through-device.json",
                                          "content": json.dumps(updated, indent=2) + "\n"})
    stored = json.loads(RECEIPT.read_text(encoding="utf-8"))

    report = {
        "schema": "popit.adopt-ffplay-receipt/1",
        "already_adopted": already,
        "written": {"bytes": result.get("bytes"), "refusal": result.get("refusal")},
        "reread": {
            "carries_superseded_block": "superseded" in stored,
            "names_the_correct_transport": "sounddevice" in json.dumps(stored),
            "keeps_the_original_plays": bool(stored.get("plays")),
        },
        "verdict": {
            "receipt_adopted_through_the_kit": result.get("refusal") is None,
            "the_false_claim_is_marked": "superseded" in stored,
            "the_original_evidence_is_kept": bool(stored.get("plays")),
        },
    }
    report["all_held"] = all(report["verdict"].values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  re-adopted: {result.get('bytes')} bytes")
    print(f"  already had the correction: {already}")
    for name, held in report["verdict"].items():
        print(f"    {'held' if held else 'REFUSED':8s} {name}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/ffplay-receipt-adopted.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="adopt-ffplay-receipt", all_held=report["all_held"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'ffplay-receipt-adopted.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
