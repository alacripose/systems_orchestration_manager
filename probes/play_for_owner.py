"""Play audio through the family's output device, and let the owner's ears be the verdict.

The registry walk went too deep and answered less than it cost. What it did establish, before it was
abandoned, is worth keeping:

  * Windows keeps a **per-application** audio route under
    `HKCU\\Software\\Microsoft\\Internet Explorer\\LowRegistry\\Audio\\PolicyConfig\\PropertyStore`;
  * **seven** entries name Python, one per installed 3.13 build;
  * those values are `{2}.\\?\\<device-interface-path>|<app-path>` pairs — the device is identified by its
    interface path, not by the endpoint GUID the `MMDevices` tree uses, which is why the first version of
    this probe resolved nothing;
  * the two most recent entries route Python to `hdaudio#func_01&ven_10ec&dev_0897&subsys_18498898` —
    **Realtek High Definition Audio**, which is the device the owner named;
  * three separate active endpoints are named just `Speakers`, so a name match is ambiguous and the
    friendly name alone cannot identify the device.

That last fact is exactly why the registry cannot settle this. `Speakers (4 - High Definition Audio
device)` is a label Windows builds from an endpoint index that is not stable across boots, so a probe that
matches it will one day match the wrong one and report success.

## So the probe does the thing that can be verified

It **renders a tone and plays it**, then records that it played, and the owner says whether it was heard.
That is carrier plus owner report, which is the family's shape: a 200 is not acceptance, and neither is a
router table. The receipt states both halves, and only the second is audibility.

Three tones, in one file, so one stuck note cannot pass as playback: A4 440 Hz, then E5 659 Hz, then a
silence, so the owner can hear that it starts and stops.

    python probes/play_for_owner.py
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import struct
import sys
import wave

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

RATE = 44100
SEQUENCE = [(440.0, 0.45), (659.25, 0.45), (880.0, 0.45)]


def render_chime(path: pathlib.Path) -> dict:
    """Three rising notes with gaps. Distinct pitches, so a single stuck tone cannot pass."""
    frames = bytearray()
    for frequency, seconds in SEQUENCE:
        total = int(RATE * seconds)
        for index in range(total):
            position = index / RATE
            # Raised-cosine envelope: no click at either edge, which would be audible as a pop and could
            # be mistaken for the audio working.
            envelope = math.sin(math.pi * index / total) ** 2
            sample = int(11000 * envelope * math.sin(2 * math.pi * frequency * position))
            frames += struct.pack("<h", max(-32768, min(32767, sample)))
        frames += struct.pack("<h", 0) * int(RATE * 0.25)     # a gap, so the end is audible
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(RATE)
        handle.writeframes(bytes(frames))
    return {"path": path.name, "bytes": path.stat().st_size, "rate": RATE,
            "seconds": round(len(frames) / 2 / RATE, 3),
            "frequencies_hz": [frequency for frequency, _ in SEQUENCE],
            "description": "A4, E5, A5 rising, each 0.45s, with a quarter-second gap between"}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    parser.add_argument("--no-play", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {
        "schema": "popit.play-for-owner/1",
        "owner_setting": ("in windows audio settings I set python from the dialin desk to Speakers (4 - "
                          "High Definition Audio device)"),
        "requirement": ("from npow on as your working make sure I can hear any audio worked on through the "
                        "speakers 4 high definition audio device that's currently the rhe fgamilies output "
                        "audio device"),
    }

    tone_path = PROJECT / "fixtures" / "family-chime.wav"
    tone = render_chime(tone_path)
    report["tone"] = tone
    print(f"  rendered {tone['bytes']} bytes: {tone['description']}")
    print(f"  {tone['path']}  {tone['seconds']}s at {tone['rate']} Hz")

    played: dict = {"attempted": False}
    if not args.no_play:
        try:
            import winsound
            print("  playing through the system default render endpoint for this process…")
            winsound.PlaySound(str(tone_path), winsound.SND_FILENAME | winsound.SND_NODEFAULT)
            played = {"attempted": True, "library": "winsound", "returned": "no error"}
        except Exception as error:      # noqa: BLE001
            played = {"attempted": True, "library": "winsound",
                      "error": f"{type(error).__name__}: {error}"[:200]}
        print(f"  play call: {played}")

    report["play"] = played
    report["carried"] = {
        "wav_is_valid_pcm": tone["bytes"] > 44,
        "play_call_returned_without_error": played.get("returned") == "no error",
    }
    report["acceptance"] = {
        "question_for_the_owner": ("Did you hear three rising tones — A4, then E5, then A5 — through "
                                   "Speakers (4 - High Definition Audio Device)?"),
        "audible": None,
        "why_null": ("carriage is not audibility. The family rule is that a 200 never replaces the signed "
                     "receipt, and the same applies here: a play call returning never replaces hearing it. "
                     "Only the owner can fill this in."),
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  carried: {report['carried']}")
    print(f"  ACCEPTANCE: {report['acceptance']['question_for_the_owner']}")
    print(f"  audible is null until the owner reports: {report['acceptance']['why_null'][:80]}…")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/play-for-owner.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="play-for-owner", carried=report["carried"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'play-for-owner.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
