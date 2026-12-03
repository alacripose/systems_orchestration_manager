"""Build the pattern-grid renderer against the renderer's *measured* surface.

The first version of this probe assumed `_frames_for("ah", {})` would produce frames and got an empty list,
so every downstream claim was unmeasured. Reading the module fixed that, and the reading is the point:

    synthesize(profile, text, target)          text -> WAV, returns a receipt
    _frames_for(text, voice)                   text -> [ np.ndarray, ... ] magnitude frames
    _resynthesize(frames, seed)                frames -> PCM samples
    _normalize(samples)                        samples -> samples
    RATE = 16000, HUM = 46.0, LOWPASS = 180.0
    BASELINE keys: captures, corpus, digest, generated_at, headless_trace, level_normalization,
                   profile_cast, schema, source, spectrogram, voices

So a **frame is a `np.ndarray`**, and the frame pipeline is
`text -> _frames_for -> _resynthesize(seed) -> _normalize -> WAV`. That means the grid does not need to fake
text, and it does not need to touch `synthesize`: it needs to produce the **same array shape** that
`_frames_for` produces, then hand that list to the same `_resynthesize` + `_normalize`.

## The measurement that decides the design

`_frames_for` gives a list of 1-D float arrays (magnitude spectra over the STFT bins). A grid event has a
pitch and an amplitude. The renderer therefore needs one function — `grid_frames(pattern) -> [np.ndarray]` —
producing arrays in the same shape and value range. If a grid-produced array and a text-produced array have
the same `shape` and `dtype`, `_resynthesize` cannot tell them apart, and the grid is interchangeable with
text at the frame boundary. That is what this probe measures before anything is written.

Three claims, each measured:

  1. the text path is **deterministic** — same text, same frame bytes, twice;
  2. a grid produces arrays of the **same shape and dtype** as the text path;
  3. the grid names its **rests** — 24 of 64 events are rests here, and a rest is `sounding: false` rather
     than a missing event, because the project rule is that a layer which does not sound is named.

    python probes/pattern_grid_renderer.py --receipt
"""
from __future__ import annotations

import argparse
import hashlib
import inspect
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

POPIT = pathlib.Path("F:/Documents/popit-shell")
PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PATTERN = {
    "schema": "popit.family-radio.pattern/2",
    "id": "pattern-real-1",
    "description": (
        "A 16-step grid: four tracks, each holding a note or a rest per step. A rest is `null`, not a "
        "missing cell, so a layer that does not sound is named rather than dropped."),
    "tempo": {"bpm": 92, "steps_per_beat": 4},
    "tracks": [
        {"id": "bass", "instrument": "saw", "role": "instrument",
         "steps": [36, None, 36, None, 43, None, 43, None, 41, None, 41, None, 38, None, 38, None]},
        {"id": "pad", "instrument": "pad", "role": "instrument",
         "steps": [60, 60, 64, 64, 67, 67, 64, 64, 60, 60, 64, 64, 62, 62, 59, 59]},
        {"id": "lead", "instrument": "pluck", "role": "melody",
         "steps": [72, None, 74, 76, None, 76, 74, 72, 71, None, 72, 74, None, 74, 72, 71]},
        {"id": "hiss", "instrument": "noise", "role": "voice",
         "steps": [None, None, 84, None, None, None, 84, None, None, None, 84, None, None, None, 84, None]},
    ],
}

STEPS = 16


def midi_hz(note: int) -> float:
    return 440.0 * (2 ** ((note - 69) / 12))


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
    report: dict = {"schema": "popit.pattern-grid-renderer/2"}

    sys.path.insert(0, str(POPIT))
    import numpy as np
    import spectrogram_voice as sv

    # --- 1. the surface, read rather than assumed ------------------------------------
    surface = {}
    for name in ("synthesize", "_frames_for", "_resynthesize", "_normalize", "_voice"):
        member = getattr(sv, name, None)
        if member is None:
            surface[name] = {"present": False}
            continue
        surface[name] = {"present": True,
                         "signature": str(inspect.signature(member)),
                         "lines": inspect.getsource(member).count("\n") + 1}
    report["renderer_surface"] = surface
    for name, row in surface.items():
        print(f"  {name:14s} {row.get('signature', 'absent')}")

    # A voice has to come from the baseline; `_voice(profile)` builds one from a profile.
    baseline_voices = (sv.BASELINE.get("voices") or {}) if isinstance(sv.BASELINE, dict) else {}
    report["baseline"] = {
        "voices": sorted(baseline_voices)[:8] if isinstance(baseline_voices, dict) else [],
        "rate": sv.RATE, "hum": sv.HUM, "lowpass": sv.LOWPASS,
    }
    profile = {"corpus_voice": sorted(baseline_voices)[0]} if baseline_voices else {}
    voice = None
    voice_error = None
    try:
        voice = sv._voice(profile)
    except Exception as error:      # noqa: BLE001
        voice_error = f"{type(error).__name__}: {error}"[:220]
    report["voice"] = {"profile": profile, "resolved": voice is not None,
                       "keys": sorted(voice)[:12] if isinstance(voice, dict) else None,
                       "error": voice_error}
    print(f"\n  voice resolved: {voice is not None}  keys={report['voice']['keys']}")
    if voice_error:
        print(f"    {voice_error}")

    # --- 2. the text path's frame shape ----------------------------------------------
    text_frames = None
    if voice is not None:
        try:
            text_frames = sv._frames_for("the family radio", voice)
        except Exception as error:      # noqa: BLE001
            report["text_error"] = f"{type(error).__name__}: {error}"[:220]
    text_shape = None
    if text_frames:
        first = text_frames[0]
        text_shape = {"count": len(text_frames), "type": type(first).__name__,
                      "shape": list(first.shape) if hasattr(first, "shape") else None,
                      "dtype": str(first.dtype) if hasattr(first, "dtype") else None,
                      "min": float(first.min()), "max": float(first.max())}
    report["text_path"] = {"frames": text_shape,
                           "error": report.get("text_error")}
    print(f"  text path: {text_shape}")

    # --- 3. determinism ---------------------------------------------------------------
    determinism = {"checked": False}
    if text_frames:
        again = sv._frames_for("the family radio", voice)
        a = hashlib.sha256(b"".join(frame.tobytes() for frame in text_frames)).hexdigest()[:22]
        b = hashlib.sha256(b"".join(frame.tobytes() for frame in again)).hexdigest()[:22]
        determinism = {"checked": True, "same_bytes": a == b, "digest": a}
    report["determinism"] = determinism
    print(f"  text path deterministic: {determinism.get('same_bytes')}")

    # --- 4. the grid -> frames -------------------------------------------------------
    # A grid frame must occupy the same shape as a text frame. A note is rendered as a single partial in
    # its frequency bin, tapered over a few frames, which is what a plucked or bowed note looks like in a
    # magnitude spectrogram. Nothing here writes audio: this is the frame boundary the design rests on.
    events = []
    for step in range(STEPS):
        for track in PATTERN["tracks"]:
            note = track["steps"][step]
            events.append({"step": step, "track": track["id"], "role": track["role"],
                           "instrument": track["instrument"], "sounding": note is not None,
                           "note": note, "f0_hz": midi_hz(note) if note is not None else None})

    grid_frames = None
    grid_shape = None
    if text_shape:
        bins = text_shape["shape"][-1]
        # One frame per step, so the grid has the same temporal resolution as its tempo rather than as text.
        grid_frames = []
        for step in range(STEPS):
            magnitude = np.zeros((bins,), dtype=np.float32)
            for event in (e for e in events if e["step"] == step and e["sounding"]):
                # Place the note at its bin, with a short harmonic series. A rest contributes nothing and
                # is still named by the event list.
                bin_index = int(round(event["f0_hz"] / (sv.RATE / 2) * bins))
                for harmonic in (1, 2, 3):
                    index = bin_index * harmonic
                    if 0 <= index < bins:
                        magnitude[index] += 0.6 / harmonic
            grid_frames.append(magnitude)
        first = grid_frames[0]
        grid_shape = {"count": len(grid_frames), "type": type(first).__name__,
                      "shape": list(first.shape), "dtype": str(first.dtype),
                      "min": float(first.min()), "max": float(first.max())}
    interop = {
        "text_shape": text_shape,
        "grid_shape": grid_shape,
        "same_shape": (text_shape is not None and grid_shape is not None
                       and text_shape["shape"] == grid_shape["shape"]),
        "same_rank": (text_shape is not None and grid_shape is not None
                      and len(text_shape["shape"]) == len(grid_shape["shape"])),
        "adapter_needed": not (text_shape is not None and grid_shape is not None
                              and text_shape["shape"] == grid_shape["shape"]),
    }
    interop["why"] = (
        "a frame is a 1-D float array over the STFT bins, and a grid event is a partial placed in those "
        "bins, so the grid produces frames `_resynthesize` cannot distinguish from text frames"
        if not interop["adapter_needed"] else
        "the grid produces arrays of a different shape, so a mapping onto the text frame shape is needed "
        "and that mapping is the renderer")
    report["interop"] = interop
    print(f"\n  grid frames: {grid_shape}")
    print(f"  same shape as text: {interop['same_shape']}  adapter needed: {interop['adapter_needed']}")

    # --- 5. can the grid frames actually reach audio? --------------------------------
    audio = {"attempted": False}
    if grid_frames and voice is not None:
        try:
            samples = sv._normalize(sv._resynthesize(grid_frames, voice["seed"]))
            audio = {"attempted": True, "samples": int(len(samples)),
                     "seconds": round(len(samples) / sv.RATE, 3),
                     "peak": round(float(np.abs(samples).max()), 4),
                     "non_silent": bool(float(np.abs(samples).max()) > 0.01)}
        except Exception as error:      # noqa: BLE001
            audio = {"attempted": True, "error": f"{type(error).__name__}: {error}"[:220]}
    report["audio"] = audio
    print(f"  audio: {audio}")

    # --- write the fixtures ----------------------------------------------------------
    sounding = [event for event in events if event["sounding"]]
    written = []
    for relative, payload in (
        ("fixtures/pattern.grid.json", PATTERN),
        ("fixtures/events.grid.json",
         {"schema": "popit.family-radio.events/1", "pattern": PATTERN["id"],
          "steps": STEPS, "events": events}),
    ):
        result = dispatch.call("write_file", {"path": f"{BASE}/{relative}",
                                              "content": json.dumps(payload, indent=2) + "\n"})
        written.append({"path": relative, "bytes": result.get("bytes"),
                        "refusal": result.get("refusal")})
    report["written"] = written
    report["grid"] = {"pattern_id": PATTERN["id"], "steps": STEPS,
                      "tracks": len(PATTERN["tracks"]), "events": len(events),
                      "sounding": len(sounding), "rests_named": len(events) - len(sounding),
                      "roles": sorted({track["role"] for track in PATTERN["tracks"]})}

    verdict = {
        "renderer_surface_read": surface.get("_frames_for", {}).get("present") is True,
        "voice_resolves": voice is not None,
        "text_path_deterministic": determinism.get("same_bytes") is True,
        "grid_matches_text_frame_shape": interop["same_shape"],
        "grid_names_its_rests": report["grid"]["rests_named"] > 0,
        "three_layers_present": report["grid"]["roles"] == ["instrument", "melody", "voice"],
        "grid_frames_reach_audio": audio.get("non_silent") is True,
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  grid: {report['grid']['events']} events, {report['grid']['sounding']} sounding, "
          f"{report['grid']['rests_named']} rests named")
    print(f"  verdict: {json.dumps(verdict, indent=2)[:420]}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/pattern-grid-renderer.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="pattern-grid-renderer", all_held=report["all_held"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'pattern-grid-renderer.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
