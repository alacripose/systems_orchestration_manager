"""Play the chime through device 37 — Speakers (4- High Definition Audio Device) — and nothing else.

Enumerated by `sounddevice.query_devices()`:

    37  Speakers (4- High Definition Audio Device)   out=2  host=Windows WASAPI

That is the device the owner named, three times:

    "speakers 4 high definition audio device that's currently the rhe fgamilies output audio device"
    "in windows audio settings I set python from the dialin desk to Speakers (4 - High Definition Audio device)"
    "it plays but you're playing through my default endpoint now instead of the family speaker"

`sounddevice` takes the device **by index**, so the transport can name it. `winsound` and `ffplay` both
play to whatever the process default is, which is why both walked away from the device: `winsound` returned
`no error` into silence, and `ffplay` played into the default endpoint and sounded right enough to be
mistaken for success.

    python probes/play_device_37.py          # plays once, through device 37
"""
from __future__ import annotations

import argparse
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

PROJECT = OWN / "projects" / "family_radio"
DEVICE = 37
NAME = "Speakers (4- High Definition Audio Device)"


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    from devkit.dispatch import Dispatch
    from devkit.ledger import Ledger, digest

    import soundfile as sf
    import sounddevice as sd

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)

    tone = PROJECT / "fixtures" / "family-chime.wav"
    samples, rate = sf.read(str(tone), dtype="float32")

    # Refuse if the index is not the device the owner named: an index is stable for this machine but not
    # across a replug, so the name is checked every time rather than trusted once.
    info = sd.query_devices(DEVICE)
    report: dict = {"schema": "popit.play-device-37/1",
                    "device": {"index": DEVICE, "name": info["name"],
                               "requested_name": NAME,
                               "matches": NAME.lower() in info["name"].lower()},
                    "tone": {"path": tone.name, "rate": rate,
                             "seconds": round(len(samples) / rate, 2)}}
    if not report["device"]["matches"]:
        print(f"  refused: device {DEVICE} is {info['name']!r}, not {NAME!r}")
        report["refusal"] = "device-index-moved"
        return 1

    print(f"  device {DEVICE}: {info['name']}  ({info['hostapi']} host api)")
    print(f"  tone: {len(samples)} samples at {rate} Hz = {report['tone']['seconds']}s")

    sd.play(samples, rate, device=DEVICE)
    sd.wait()
    print("  played, and sd.wait() returned after the buffer drained")

    report["played"] = True
    report["note"] = ("`sd.play` + `sd.wait()` blocks until the device has consumed the buffer, so the "
                      "play is not a fire-and-forget call the way `winsound.PlaySound` was")
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    if args.receipt:
        dispatch.call("write_file", {"path": "projects/family_radio/reports/play-device-37.json",
                                     "content": __import__("json").dumps(report, indent=2) + "\n"})
        ledger.record("act", code="play-device-37", device=DEVICE, digest=report["digest"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
