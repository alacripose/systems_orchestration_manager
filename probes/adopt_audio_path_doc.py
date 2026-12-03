"""Adopt the corrected audio path doc through the kit, and record the three-transport finding.

`projects/family_radio/docs/AUDIO-OUTPUT-PATH.md` was rewritten with the editor to correct a claim that was
wrong: it named `ffplay` as the transport when `ffplay` was measured playing to the **default** endpoint
rather than the family speaker. So the file needs to come back through `Dispatch` (the audit would otherwise
refuse it as `act-outside-kit`), and the finding needs a row.

## The finding, as one sentence

Three transports tried, three reported success, and only the third reached the device the owner named — and
the two failures were different failures:

    winsound     returned "no error"   ->  played nothing audible
    ffplay       exit 0                ->  played, into the default endpoint
    sounddevice  sd.wait() returned    ->  played, into device 37

The second is the one worth recording. A transport that plays **something** sounds like a fix while
addressing the wrong device, and nothing in the transport's return value distinguishes it. The device index
had to be named.

    python probes/adopt_audio_path_doc.py --receipt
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
DOC = PROJECT / "docs" / "AUDIO-OUTPUT-PATH.md"

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

TRANSPORTS = [
    {"transport": "winsound.PlaySound", "reported": "no error", "audible": False,
     "destination": "unknown; produced silence", "verdict": "wrong"},
    {"transport": "ffplay -nodisp -autoexit", "reported": "exit 0", "audible": True,
     "destination": "the process default render endpoint, NOT the family speaker",
     "verdict": "wrong device"},
    {"transport": "sounddevice.play(device=37) + wait()", "reported": "wait() returned after buffer drained",
     "audible": True, "destination": "Speakers (4- High Definition Audio Device)", "verdict": "correct"},
]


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
    report: dict = {"schema": "popit.adopt-audio-path-doc/1",
                    "transports": TRANSPORTS,
                    "owner_text": [
                        "speakers 4 high definition audio device that's currently the rhe fgamilies output "
                        "audio device",
                        "in windows audio settings I set python from the dialin desk to Speakers (4 - High "
                        "Definition Audio device)",
                        "it plays but you're playing through my default endpoint now instead of the family "
                        "speaker",
                        "Do not play it on both paths just the specified speaker",
                    ]}

    text = DOC.read_text(encoding="utf-8")
    result = dispatch.call("write_file", {"path": f"{BASE}/docs/AUDIO-OUTPUT-PATH.md",
                                          "content": text})

    # Verify the doc now says the correct thing, by checking it against the transports it records.
    correct = "(4- High Definition Audio Device)"
    report["verification"] = {
        "names_device_37": "37" in text and correct in text,
        "names_sounddevice_as_the_transport": "sounddevice" in text and
                                              "Transport: `sounddevice`" in text,
        "does_not_claim_ffplay_is_correct": "ffplay` is not used" in text
                                            or "`ffplay` is not used" in text,
        "records_that_winsound_played_silence": "silence" in text,
        "carries_the_owner_words": all(word in text for word in
                                       ("speakers 4 high definition", "default endpoint",
                                        "Do not play it on both paths")),
    }
    report["written"] = {"path": "docs/AUDIO-OUTPUT-PATH.md", "bytes": result.get("bytes"),
                         "refusal": result.get("refusal")}
    print(f"  doc: {result.get('bytes')} bytes -> docs/AUDIO-OUTPUT-PATH.md")
    for name, held in report["verification"].items():
        print(f"    {'held' if held else 'REFUSED':8s} {name}")

    report["verdict"] = {
        "doc_carried_by_write_file": result.get("refusal") is None,
        **report["verification"],
    }
    report["all_held"] = all(report["verdict"].values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/audio-path-adopted.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="adopt-audio-path-doc",
                      transports_tried=len(TRANSPORTS), all_held=report["all_held"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'audio-path-adopted.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
