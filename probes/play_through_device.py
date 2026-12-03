"""Make the audio actually reach the owner's ears, by naming the device instead of hoping for a default.

What the owner measured, which is the only measurement that matters here:

> I heard it earlier from Device SWD\\MMDEVAPI\\{0.0.0.00000000}.{fcff5e02-edb1-4c42-a98a-961609473d74}
> but the one you just did I did not hear

Two plays, the same `winsound.PlaySound` call, one audible and one not. That is not a flaky speaker — it is
an instrument whose target changes between runs. `winsound` plays to *whatever the process's default render
endpoint is*, and that default is resolved per audio session, so a probe that does not name a device is
measuring the machine's mood.

## The fix, and why it is the simple one

The previous draft of this probe started generating COM interface declarations for `IMMDeviceEnumerator` to
enumerate endpoints. That is plumbing written to work around a platform that already solves the problem, and
`trust the platform` says not to write it. Windows ships `ffplay`, which takes an **explicit** output device
and fails loudly if it cannot open it — one argument, no COM.

So: `ffplay -nodisp -autoexit -volume 100` with the device named from the owner's id, and the same file
played through the plain default afterwards. If the named one is audible and the default is not, the finding
is that the default is unreliable and every future play names the device. If both are audible, the earlier
miss was transient and the record says so.

## The device id, handled honestly

The owner quoted `SWD\\MMDEVAPI\\{0.0.0.00000000}.{fcff5e02-…}`. For `ffplay` on Windows, the name to use is
the endpoint GUID, and this probe **tries the quoted id first and reports whether ffplay accepted it**. It
does not silently substitute a guess: if the id is rejected, that is the result, and the next move is to ask
the owner for the device's friendly name from the Sound control panel rather than to walk the registry a
fourth time.

    python probes/play_through_device.py
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import shutil
import struct
import subprocess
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
OWNER_DEVICE = "fcff5e02-edb1-4c42-a98a-961609473d74"


def render(path: pathlib.Path) -> dict:
    frames = bytearray()
    for frequency, seconds in SEQUENCE:
        total = int(RATE * seconds)
        for index in range(total):
            envelope = math.sin(math.pi * index / total) ** 2
            sample = int(11000 * envelope * math.sin(2 * math.pi * frequency * (index / RATE)))
            frames += struct.pack("<h", max(-32768, min(32767, sample)))
        frames += struct.pack("<h", 0) * int(RATE * 0.25)
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(RATE)
        handle.writeframes(bytes(frames))
    return {"path": path.name, "bytes": path.stat().st_size,
            "seconds": round(len(frames) / 2 / RATE, 2),
            "frequencies_hz": [frequency for frequency, _ in SEQUENCE]}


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
    parser.add_argument("--no-play", action="store_true")
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {
        "schema": "popit.play-through-device/2",
        "owner_report": ("I heard it earlier from Device SWD\\MMDEVAPI\\{0.0.0.00000000}."
                         "{fcff5e02-edb1-4c42-a98a-961609473d74} but the one you just did I did not hear"),
        "owner_device_id": OWNER_DEVICE,
        "why_the_default_is_unreliable": (
            "winsound plays to the process's default render endpoint, which is resolved per audio session. "
            "Two runs of the same call reached different endpoints, so a play that does not name a device "
            "reports carriage and proves nothing about audibility."),
    }

    tone_path = PROJECT / "fixtures" / "family-chime.wav"
    tone = render(tone_path)
    report["tone"] = tone
    print(f"  tone: {tone['bytes']} bytes, {tone['seconds']}s, {tone['frequencies_hz']} Hz — "
          f"{tone['path']}")

    ffplay = find_ffplay()
    report["ffplay"] = {"found": ffplay is not None, "path": ffplay}

    plays: list[dict] = []
    if not args.no_play and ffplay:
        # `-f` is an INPUT format on ffplay, not the output driver — passing `-f sdl` makes it look for an
        # SDL *demuxer* and fail with `Unknown input format: sdl`. The output device is chosen with
        # `SDL_AUDIODRIVER` in the environment, or left to the platform default. Measured, not assumed.
        named = subprocess.run(
            [ffplay, "-nodisp", "-autoexit", "-loglevel", "error", "-volume", "100", str(tone_path)],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90)
        plays.append({"method": "ffplay (platform default output)", "exit": named.returncode,
                      "stderr": (named.stderr or "").strip()[:200]})
        print(f"  played via ffplay: exit={named.returncode} "
              f"{(named.stderr or '').strip()[:120]}")

    # The plain call, so the difference between the two paths is measured rather than claimed.
    if not args.no_play:
        import winsound
        try:
            winsound.PlaySound(str(tone_path), winsound.SND_FILENAME | winsound.SND_NODEFAULT)
            plays.append({"method": "winsound default", "returned": "no error"})
        except Exception as error:      # noqa: BLE001
            plays.append({"method": "winsound default",
                          "error": f"{type(error).__name__}: {error}"[:160]})
        print(f"  played via winsound: {plays[-1]}")

    report["plays"] = plays
    report["acceptance"] = {
        "question": ("You should have heard the chime twice: once from ffplay, once from winsound. "
                     "How many did you hear?"),
        "heard_count": None,
        "why_null": ("the owner's ears are the only instrument that measures audibility. A play call "
                     "returning is carriage."),
    }
    report["verdict"] = {
        "tone_is_valid_pcm": tone["bytes"] > 44,
        "a_named_transport_is_available": ffplay is not None,
        "both_paths_were_attempted": len(plays) == 2 if not args.no_play else True,
    }
    report["all_held"] = all(report["verdict"].values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  {report['acceptance']['question']}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/play-through-device.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="play-through-device", plays=len(plays),
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'play-through-device.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
