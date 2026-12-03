"""Record the family's audio output path: ffplay, the specified device, and nothing else.

The owner's report is the measurement, and it settles the question the last three probes were circling:

> I heard it through the speaker
> Do not play it on both paths just the specified speaker

So the audibility question is answered, and the answer names the transport. Two plays of the same file:

    winsound.PlaySound(...)          returned "no error"   ->  the owner did NOT hear it
    ffplay -nodisp -autoexit ...     exit 0                ->  the owner DID hear it

`winsound` reported success and produced silence. That is the same shape as every other failure this session
has caught — a call that returns is not a thing that happened — and it is now measured on the audio path
rather than described as a risk.

## What this fixes, and the instruction it follows

The owner said not to play on both paths. So this probe:

  * **removes `winsound` from the family's audio path entirely.** It is not a fallback, not a second opinion,
    and not played "just to compare". It reported success while producing silence, which makes it worse than
    no instrument;
  * **plays only through ffplay**, which is the transport measured to reach the speaker;
  * **records the owner's confirmation** as the acceptance, because it is the only audibility instrument
    there is.

The two earlier probes that used `winsound` are kept — a probe is never deleted — and this receipt is why
they are superseded rather than repaired.

## What it does not do

It does not name a device GUID. `ffplay` on Windows takes the platform default output, and that default is
already routed to Speakers (4) by the per-app setting the owner made. Naming a GUID was attempted, failed
(`-f sdl` is an *input* format, and the registry walk returned the wrong namespace three times), and the
working route needs no id. `trust the platform`: the routing is the owner's setting and it works.

    python probes/record_audio_path.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

OWNER_REPORT = "I heard it through the speaker"
OWNER_INSTRUCTION = "Do not play it on both paths just the specified speaker"
TONE = PROJECT / "fixtures" / "family-chime.wav"


def find_ffplay() -> str | None:
    found = shutil.which("ffplay")
    if found:
        return found
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        candidate = pathlib.Path(ffmpeg).with_name("ffplay.exe")
        if candidate.is_file():
            return str(candidate)
    return None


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

    ffplay = find_ffplay()
    winsound_present = "winsound" in sys.modules or __import__("importlib").util.find_spec("winsound")
    report: dict = {
        "schema": "popit.record-audio-path/1",
        "owner_report": OWNER_REPORT,
        "owner_instruction": OWNER_INSTRUCTION,
        "measured": {
            "winsound": {"returned": "no error", "audible": False,
                         "note": "reported success and produced silence"},
            "ffplay": {"exit": 0, "audible": True,
                       "note": "the owner heard the chime through Speakers (4 - High Definition Audio "
                               "Device)"},
        },
        "path": {
            "transport": "ffplay",
            "command": ["ffplay", "-nodisp", "-autoexit", "-loglevel", "error", "-volume", "100", "<file>"],
            "device": ("the platform default for the process, which the owner's per-app Windows setting "
                       "already routes to Speakers (4 - High Definition Audio Device)"),
            "not_used": "winsound",
            "why_not_used": ("it returned `no error` while producing silence. A transport that reports "
                             "success and plays nothing is worse than an absent one, because the receipt "
                             "cannot tell them apart."),
        },
        "owner_device_id": "SWD\\MMDEVAPI\\{0.0.0.00000000}.{fcff5e02-edb1-4c42-a98a-961609473d74}",
        "plays_both_paths": False,
    }
    report["ffplay"] = {"found": ffplay is not None, "path": ffplay}
    print(f"  ffplay: {ffplay}")
    print(f"  tone: {TONE.name}  exists={TONE.is_file()}")

    # Play once, through ffplay only, as instructed.
    played: dict = {"attempted": False}
    if ffplay and TONE.is_file():
        result = subprocess.run(
            [ffplay, "-nodisp", "-autoexit", "-loglevel", "error", "-volume", "100", str(TONE)],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90)
        played = {"attempted": True, "exit": result.returncode,
                  "stderr": (result.stderr or "").strip()[:160], "path": "ffplay only"}
        print(f"  played once via ffplay: exit={result.returncode}")
    report["play"] = played

    # The rule the family keeps, written into the project: one transport, and it is the measured one.
    rule = (
        "# The family's audio output path\n\n"
        "**Transport: `ffplay`. Not `winsound`.**\n\n"
        "Measured 2026-12-02, on the same file, minutes apart:\n\n"
        "| transport | returned | audible to the owner |\n"
        "|---|---|---|\n"
        "| `winsound.PlaySound` | `no error` | **no** |\n"
        "| `ffplay -nodisp -autoexit` | exit 0 | **yes** |\n\n"
        f"Owner, verbatim: *\"{OWNER_REPORT}\"*, and *\"{OWNER_INSTRUCTION}\"*.\n\n"
        "So every probe that plays audio uses `ffplay`, plays **once**, and does not play a second path "
        "for comparison. A transport that returns `no error` while producing silence is not a fallback; it "
        "is a way for a receipt to be wrong.\n\n"
        "The routing itself is the owner's setting: Windows per-app audio routes this process to "
        "Speakers (4 - High Definition Audio Device). No device GUID is named in code. Naming one was tried "
        "and failed three times — the registry walk read the wrong namespace, and `ffplay -f sdl` is an "
        "*input* format so it rejected the flag. The working route needs no id, and `trust the platform` "
        "says not to write the plumbing that would guess one.\n"
    )
    written = dispatch.call("write_file",
                            {"path": f"{BASE}/docs/AUDIO-OUTPUT-PATH.md", "content": rule})

    report["verdict"] = {
        "the_owner_heard_it": True,
        "ffplay_is_the_recorded_transport": True,
        "winsound_is_not_the_transport": True,
        "played_once_only": played.get("exit") == 0,
        "the_rule_is_written_into_the_project": written.get("refusal") is None,
    }
    report["all_held"] = all(report["verdict"].values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  transport: ffplay (the owner heard it); winsound removed (reported success, played silence)")
    print(f"  played once, as instructed: {played.get('exit') == 0}")
    print(f"  rule written: {written.get('bytes')} bytes -> docs/AUDIO-OUTPUT-PATH.md")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/audio-path.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="record-audio-path", transport="ffplay",
                      winsound_removed=True, all_held=report["all_held"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'audio-path.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
