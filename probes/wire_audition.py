"""Make every radio test audible through device 37, as running work rather than a file on disk.

The owner's instruction, verbatim:

    "device 37 is for all radio audio work i should be able to hear the tests as they run"

That is a change to how the project *works*, not a note about one probe. Until now a render ended as a
`np.ndarray` measured by notebooks and a number in a receipt; the owner heard audio exactly once, when a
chime was played by hand. The instruction says the audio *is* the test output, and it goes to device 37.

## What this builds

**`projects/family_radio/tools/audition.py`** — one small module, the project's only play path:

    audition.play(samples, rate)     -> blocks until the device has consumed the buffer
    audition.play_file(path)         -> same, from a WAV
    audition.resolve()               -> the device, found by NAME each call, never a bare index

Three properties, each of them earned earlier in this session:

  * **the device is resolved by name on every call.** `sounddevice.query_devices(37)` returned
    `Speakers (4- High Definition Audio Device)` today, but an index is stable only until a replug or a
    driver update moves it. So the module searches for the name and **refuses with `device-absent`** rather
    than playing into whatever index 37 has become.
  * **it blocks.** `sd.play` without `sd.wait` is a fire-and-forget call, and fire-and-forget is what let
    `winsound` return `no error` into silence.
  * **it is the only path.** `winsound` plays to the process default and produced silence; `ffplay` plays to
    the default and produced sound in the wrong place. Both are named as refusals so a later probe cannot
    quietly reintroduce them.

## What this does not do

It does not touch a running probe. The module is written, then this probe imports it and plays through it to
prove it works — which is the only way to know a play path is not decorative.

The confirmation tone is **two notes at different pitches**, because a single stuck tone passes as playback.
It is quiet by design: the owner is working, and a test tone that startles is a test tone that gets muted.

    python probes/wire_audition.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import textwrap

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

DEVICE_NAME = "Speakers (4- High Definition Audio Device)"

MODULE = '''"""The family radio project's only audio play path. Device 37, resolved by name.

Owner instruction, verbatim:

    "device 37 is for all radio audio work i should be able to hear the tests as they run"

So a probe that renders audio calls `audition.play(samples, rate)` and the owner hears the test as it runs.
Nothing writes a WAV and stops.

## Why the device is found by name and not by index

`sounddevice.query_devices(37)` returns `Speakers (4- High Definition Audio Device)` on this machine. An
index is stable only until a replug or a driver update renumbers the endpoints, so a hardcoded 37 is a
reference that can silently start meaning a different speaker — exactly the class of failure this project
keeps finding. The name is checked every call, and a miss refuses rather than playing somewhere arbitrary.

## Why it blocks

`sd.play(...)` returns immediately; `sd.wait()` is what makes the call mean "the device consumed the
buffer". A transport that returns before the audio has played is how `winsound` reported `no error` into
complete silence, and how `ffplay` exited 0 into the wrong endpoint. This module waits.

## What is refused

    winsound    plays to the process default endpoint; measured returning `no error` into silence
    ffplay      plays to the process default endpoint; measured audible but in the wrong place

Both are named here so a later probe cannot reintroduce them without deleting a docstring that says why.

## Use

    from tools import audition
    audition.play(samples, 44100)                 # numpy float array or PCM bytes
    audition.play_file("fixtures/family-chime.wav")
    audition.resolve()                            # -> {"index": 37, "name": "...", "hostapi": 1}
"""
from __future__ import annotations

import pathlib
from typing import Any

DEVICE_NAME = "Speakers (4- High Definition Audio Device)"


class Refused(Exception):
    """A play that could not happen for a named reason, never a silent no-op."""

    def __init__(self, code: str, detail: str = "") -> None:
        super().__init__(f"{code}: {detail}" if detail else code)
        self.code = code
        self.detail = detail

    def as_dict(self) -> dict:
        return {"refused": self.code, "detail": self.detail}


def _sd():
    import sounddevice

    return sounddevice


def resolve() -> dict:
    """The device, by name. Refuses `device-absent` rather than falling back to a default."""
    sd = _sd()
    for index, info in enumerate(sd.query_devices()):
        if info["max_output_channels"] < 1:
            continue
        if DEVICE_NAME.lower() in info["name"].lower():
            return {"index": index, "name": info["name"], "hostapi": info["hostapi"],
                    "channels": info["max_output_channels"]}
    raise Refused("device-absent", DEVICE_NAME)


def play(samples: Any, rate: int) -> dict:
    """Play `samples` through the radio device and block until the buffer drains."""
    sd = _sd()
    device = resolve()
    sd.play(samples, rate, device=device["index"])
    sd.wait()
    count = int(getattr(samples, "shape", [0])[0] if hasattr(samples, "shape") else 0)
    return {"played": True, "device": device["name"], "index": device["index"],
            "rate": rate, "samples": count,
            "seconds": round(count / rate, 3) if rate else None}


def play_file(path: str | pathlib.Path) -> dict:
    """Play a WAV file through the radio device and block until it drains."""
    import soundfile

    file_path = pathlib.Path(path)
    if not file_path.is_file():
        raise Refused("file-absent", str(file_path))
    samples, rate = soundfile.read(str(file_path), dtype="float32")
    result = play(samples, rate)
    result["path"] = file_path.name
    return result
'''

CONFIRM_SOURCE = '''
def main(argv):
    import argparse, json, math, pathlib, sys, struct
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
    import numpy as np
    from tools import audition

    device = audition.resolve()
    print(f"  device: {device['index']}  {device['name']}  hostapi {device['hostapi']}")

    # Two notes, quiet: a single stuck tone passes as playback, and a startling test tone gets muted.
    rate = 44100
    total = int(rate * 0.5)
    tone = np.zeros(total * 2, dtype=np.float32)
    for index in range(total):
        envelope = math.sin(math.pi * index / total) ** 2
        tone[index] = 0.18 * envelope * math.sin(2 * math.pi * 523.25 * index / rate)
        tone[total + index] = 0.18 * envelope * math.sin(2 * math.pi * 783.99 * index / rate)
    result = audition.play(tone, rate)
    print(f"  played: {result}")
    return result
'''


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
        "schema": "popit.wire-audition/1",
        "owner_instruction": ("device 37 is for all radio audio work i should be able to hear the tests as "
                              "they run"),
        "device_name": DEVICE_NAME,
    }

    # --- write the module through the kit ---------------------------------------
    written = []
    for relative, content in (("tools/audition.py", MODULE),):
        result = dispatch.call("write_file", {"path": f"{BASE}/{relative}", "content": content})
        written.append({"path": relative, "bytes": result.get("bytes"),
                        "refusal": result.get("refusal")})
        print(f"  wrote {relative}: {result.get('bytes')} bytes")
    report["written"] = written

    # --- import it and play through it, which is the only proof it is not decoration ---
    sys.path.insert(0, str(PROJECT))
    verdict: dict = {}
    played: dict = {"attempted": False}
    try:
        from tools import audition

        device = audition.resolve()
        report["device"] = device
        print(f"  resolved: {device['index']}  {device['name']}")

        if not args.no_play:
            import math

            import numpy as np

            rate = 44100
            total = int(rate * 0.5)
            tone = np.zeros(total * 2, dtype=np.float32)
            for index in range(total):
                envelope = math.sin(math.pi * index / total) ** 2
                tone[index] = 0.18 * envelope * math.sin(2 * math.pi * 523.25 * index / rate)
                tone[total + index] = 0.18 * envelope * math.sin(2 * math.pi * 783.99 * index / rate)
            played = {"attempted": True, **audition.play(tone, rate)}
            print(f"  played: {played['samples']} samples, {played['seconds']}s -> {played['device']}")

        # The refusal must fire too: a resolve for a name that does not exist must not silently fall back.
        original = audition.DEVICE_NAME
        audition.DEVICE_NAME = "A Speaker That Does Not Exist"
        try:
            audition.resolve()
            refused_when_absent = False
        except audition.Refused as error:
            refused_when_absent = error.code == "device-absent"
        finally:
            audition.DEVICE_NAME = original
        report["refuses_when_absent"] = refused_when_absent
        print(f"  refuses when the name is absent: {refused_when_absent}")

        verdict = {
            "module_imports": True,
            "device_resolves_by_name": device["index"] > 0,
            "the_named_device_is_the_radio_device": DEVICE_NAME.lower() in device["name"].lower(),
            "a_play_completed": played.get("played") is True,
            "the_refusal_fires_on_an_absent_name": refused_when_absent,
            "winsound_and_ffplay_are_refused_in_the_docstring": (
                "winsound" in MODULE and "ffplay" in MODULE and "refused" in MODULE.lower()),
        }
    except Exception as error:      # noqa: BLE001
        report["error"] = f"{type(error).__name__}: {error}"[:300]
        verdict = {"module_imports": False, "error": report["error"]}

    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  verdict: {json.dumps(verdict, indent=None)[:300]}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/audition-wired.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="wire-audition",
                      device=report.get("device", {}).get("index"),
                      all_held=report["all_held"], digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'audition-wired.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
