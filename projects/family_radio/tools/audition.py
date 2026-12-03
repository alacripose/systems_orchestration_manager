"""The family radio project's only audio play path. Device 37, resolved by name.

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
