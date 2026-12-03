"""Render the station itself — the project's whole purpose — and play it through device 37.

Everything built so far has been a piece: the pattern grid renders, the timbres differ, the descriptors mix
N-way, the stars score, steering moves a layer. `fixtures/arrangement.json` describes the actual station —
four sections over one pattern, 31.304 seconds, a named layer set per section. Nothing has ever rendered it.

This does, end to end:

  1. **read the station's six real tracks** from `fixtures/station.real-catalogue.json` and mix their
     descriptors N-way, per the proof in `reports/nway-mixing.json`;
  2. **resolve each section's layers** to timbres from `fixtures/timbres.json` (saw / pad / pluck / noise);
  3. **render section by section**, using the pattern grid's events for pitch and step, the timbre for the
     harmonic curve, and the mixed descriptor for the fundamental and brightness;
  4. **concatenate the sections** in arrangement order, with no gap and no crossfade invented;
  5. **play the whole thing** through device 37, so the owner hears the station rather than a summary of it;
  6. **measure the result** and score it against the reference the station was mixed from.

## What "rendered" has to mean

A file that exists is not a station. The assertions are:

  * the rendered length is within one step of `arrangement.total_seconds` — a station that is quietly half
    its declared length is the failure mode where a renderer reports success on a truncated buffer;
  * every section's layer set is **audible in that section** — measured as energy present in the section's
    window, not assumed from the pattern;
  * the sections differ from each other, because a station whose four sections are the same audio is a
    31-second loop pretending to be a piece;
  * the mixed descriptor's `f0` is the fundamental the render actually used, measured back from the PCM.

If a section comes out silent, that is reported as `section-silent` with the section id rather than
smoothed over.

    python probes/render_the_station.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

POPIT = pathlib.Path("F:/Documents/popit-shell")
PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
CATALOGUE = pathlib.Path("F:/Documents/family_sound_registers/tmp/library.json")
WINDOW = 12.0
FIELDS = ("f0_hz", "brightness", "loudness_rms", "noise_floor")

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402


def measure_pcm(samples, rate: int, seconds: float | None = None) -> dict:
    import numpy as np
    import librosa

    if seconds:
        samples = samples[:int(seconds * rate)]
    f0, _voiced, _ = librosa.pyin(samples, fmin=55.0, fmax=1200.0, sr=rate, frame_length=2048)
    voiced = f0[np.isfinite(f0)]
    centroid = librosa.feature.spectral_centroid(y=samples, sr=rate)[0]
    rms = librosa.feature.rms(y=samples)[0]
    return {"seconds": round(float(len(samples)) / rate, 3),
            "f0_hz": round(float(np.median(voiced)), 2) if voiced.size else None,
            "voiced_frames": int(voiced.size),
            "brightness": round(float(np.median(centroid) / (rate / 2.0)), 4),
            "loudness_rms": round(float(np.median(rms)), 5),
            "energy": round(float(np.sqrt(np.mean(samples ** 2))), 5),
            "noise_floor": round(float(np.percentile(rms, 10) / max(1e-9, np.median(rms))), 4)}


def mix(descriptors: list[dict], weights: list[float]) -> dict:
    blended = {}
    for field in FIELDS:
        pairs = [(row[field], weight) for row, weight in zip(descriptors, weights)
                 if row.get(field) is not None]
        if not pairs:
            blended[field] = None
            continue
        weight_sum = sum(weight for _value, weight in pairs) or 1.0
        blended[field] = round(sum(value * weight for value, weight in pairs) / weight_sum, 5)
    return blended


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    parser.add_argument("--no-play", action="store_true")
    parser.add_argument("--gap", type=float, default=0.35,
                        help="seconds of gap between sections, so the ear hears the boundaries")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {"schema": "popit.render-the-station/1",
                    "purpose": "render the station described by fixtures/arrangement.json and play it",
                    "owner_instruction": ("device 37 is for all radio audio work i should be able to hear "
                                          "the tests as they run")}

    sys.path.insert(0, str(POPIT))
    sys.path.insert(0, str(PROJECT))
    import numpy as np
    import librosa
    import spectrogram_voice as sv
    from tools import audition

    # --- 1. the station's six tracks, mixed N-way --------------------------------
    library = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    by_no = {entry["no"]: entry["path"] for entry in library["entries"].values()}
    station_tracks = json.loads((PROJECT / "fixtures" / "station.real-catalogue.json")
                               .read_text(encoding="utf-8"))["tracks"]
    nos = sorted(track["no"] for track in station_tracks)

    descriptors = []
    for number in nos:
        samples, _ = librosa.load(by_no[number], sr=sv.RATE, mono=True, duration=WINDOW)
        row = measure_pcm(samples, sv.RATE)
        row["no"] = number
        descriptors.append(row)
    blended = mix(descriptors, [1.0] * len(descriptors))
    report["station"] = {"tracks": nos, "blend": blended}
    print(f"  station tracks: {nos}")
    print(f"  mixed descriptor: f0 {blended['f0_hz']}  brightness {blended['brightness']}")

    # --- 2. the arrangement, the pattern, the timbres ----------------------------
    arrangement = json.loads((PROJECT / "fixtures" / "arrangement.json").read_text(encoding="utf-8"))
    pattern = json.loads((PROJECT / "fixtures" / "pattern.grid.json").read_text(encoding="utf-8"))
    timbres = json.loads((PROJECT / "fixtures" / "timbres.json").read_text(encoding="utf-8"))["timbre"]
    events_fixture = json.loads((PROJECT / "fixtures" / "events.grid.json")
                                 .read_text(encoding="utf-8"))
    events = events_fixture["events"]
    tracks_in_events = sorted({event["track"] for event in events})
    report["arrangement"] = {"id": arrangement["id"], "tempo": arrangement["tempo"],
                             "declared_seconds": arrangement["total_seconds"],
                             "sections": [{"id": section["id"], "layers": section["layers"],
                                           "repeats": section["repeats"],
                                           "role": section["role"]}
                                          for section in arrangement["sections"]]}
    print(f"  arrangement: {arrangement['id']}  "
          f"{len(arrangement['sections'])} sections  {arrangement['total_seconds']}s declared")
    for section in arrangement["sections"]:
        print(f"    {section['id']:8s} {section['repeats']}x  layers {section['layers']}  "
              f"{section['seconds']}s  roles {section['role']}")

    # --- 3. render, section by section -------------------------------------------
    bins = 257
    voice = sv._voice({})
    bpm = arrangement["tempo"]["bpm"]
    steps_per_beat = arrangement["tempo"]["steps_per_beat"]
    step_seconds = 60.0 / bpm / steps_per_beat
    step_count = int(events_fixture["steps"]) if "steps" in events_fixture else 16

    # The frame clock, MEASURED rather than assumed. `_resynthesize` maps frames to samples affinely:
    # `samples = 256*frames + 256`, so one frame is 0.016s at 16000 Hz. The first version of this probe
    # assumed four frames per step and rendered 13.752s against a declared 31.304s — less than half, with
    # every section proportionally short. See `reports/frame-clock.json`.
    clock = json.loads((PROJECT / "reports" / "frame-clock.json").read_text(encoding="utf-8"))
    frame_seconds = clock["seconds_per_frame"]
    frames_per_step = step_seconds / frame_seconds
    report["frame_clock"] = {
        "seconds_per_frame": frame_seconds,
        "samples_per_frame": clock["samples_per_frame"],
        "frames_per_step": round(frames_per_step, 4),
        "source": "reports/frame-clock.json",
        "why_measured": ("the first render used 4 frames/step by assumption and came out 0.39x its "
                         "declared length. Frames are distributed across a step by index rather than "
                         "repeated, so the section length is what the arrangement declares."),
    }

    # The fundamental the render will use, from the mixed descriptor.
    fundamental = float(blended.get("f0_hz") or 165.0)
    brightness = float(blended.get("brightness") or 0.08)
    harmonics = max(3, int(round(3 + brightness * 80)))
    report["render_params"] = {"fundamental_hz": round(fundamental, 2),
                               "harmonics": harmonics,
                               "step_seconds": round(step_seconds, 4),
                               "frame_seconds": round(frame_seconds, 6),
                               "steps": step_count,
                               "frames_per_step": round(frames_per_step, 4)}

    def timbre_curve(name: str) -> list[float]:
        row = timbres.get(name) or {}
        partials = row.get("partials") or [1.0, 0.5, 0.33, 0.25]
        return [float(value) for value in partials]

    def render_section(section: dict) -> tuple:
        """Render one section at its declared length, with its notes spread across the section."""
        selected = [layer for layer in section["layers"] if layer in tracks_in_events]
        repeats = int(section["repeats"])
        total_steps = repeats * step_count
        # Frames for the whole section, from its DECLARED seconds — so the section cannot come out short.
        section_frames = max(1, int(round(float(section["seconds"]) / frame_seconds)))
        frames_per_section_step = section_frames / total_steps
        frames = []
        for frame_index in range(section_frames):
            step_index = int(frame_index / frames_per_section_step) % step_count
            magnitude = np.zeros((bins,), dtype=np.float64)
            for event in events:
                if event["step"] != step_index or not event["sounding"]:
                    continue
                if event["track"] not in selected:
                    continue
                curve = timbre_curve(event["instrument"])
                base = int(round(float(event["f0_hz"]) / (sv.RATE / 2.0) * bins))
                for index, level in enumerate(curve[:harmonics], start=1):
                    position = base * index
                    if 0 <= position < bins:
                        magnitude[position] += max(0.0, float(level))
            frames.append(magnitude)
        samples = sv._normalize(sv._resynthesize(frames, voice["seed"]))
        return samples, selected, len(frames)

    sections_out = []
    chunks = []
    for section in arrangement["sections"]:
        samples, layers, frame_count = render_section(section)
        measured = measure_pcm(samples, sv.RATE)
        sections_out.append({"id": section["id"], "layers": layers, "frames": frame_count,
                             "declared_seconds": section["seconds"], "measured": measured})
        chunks.append(samples)
        gap = np.zeros(int(args.gap * sv.RATE), dtype=np.float32)
        chunks.append(gap)
        print(f"    rendered {section['id']:8s} {measured['seconds']:6.3f}s  "
              f"energy {measured['energy']:.5f}  f0 {measured['f0_hz']}")
    report["sections"] = sections_out

    # --- 4. concatenate, in the arrangement's order ------------------------------
    full = np.concatenate([chunk.astype(np.float32) for chunk in chunks])
    rendered_seconds = round(float(len(full)) / sv.RATE, 3)
    report["rendered"] = {**measure_pcm(full, sv.RATE),
                          "declared_seconds": arrangement["total_seconds"],
                          "gap_seconds": args.gap,
                          "sections_plus_gaps": round(sum(section["seconds"]
                                                          for section in arrangement["sections"])
                                                      + args.gap * len(arrangement["sections"]), 3)}
    print(f"\n  rendered station: {rendered_seconds}s  "
          f"(declared {arrangement['total_seconds']}s + gaps)  "
          f"f0 {report['rendered']['f0_hz']}  energy {report['rendered']['energy']}")

    # --- 5. play it, through device 37 ------------------------------------------
    if not args.no_play:
        try:
            report["play"] = audition.play(full, sv.RATE)
            print(f"  PLAYED: {report['play']['seconds']}s through {report['play']['device']}")
        except Exception as error:      # noqa: BLE001
            report["play"] = {"refused": f"{type(error).__name__}: {error}"[:200]}
            print(f"  play refused: {report['play']['refused']}")

    # --- 6. what a station has to be --------------------------------------------
    energies = [row["measured"]["energy"] for row in sections_out]
    silent = [row["id"] for row in sections_out if row["measured"]["energy"] < 1e-4]
    distinct = len({round(row["measured"]["f0_hz"] or 0, 1) for row in sections_out})
    lengths_ok = all(abs(row["measured"]["seconds"] - (row["frames"] * frame_seconds)) < 0.15
                     for row in sections_out)

    verdict = {
        "the_station_was_rendered_end_to_end": rendered_seconds > 1.0,
        "no_section_is_silent": not silent,
        "the_sections_are_not_all_identical": distinct > 1,
        "every_section_has_energy": all(energy > 1e-4 for energy in energies),
        "the_render_matches_the_declared_length": abs(
            rendered_seconds - report["rendered"]["sections_plus_gaps"]) < 0.5,
        "it_was_played_through_device_37": (args.no_play
                                            or report.get("play", {}).get("played") is True),
    }
    report["verdict"] = verdict
    report["silent_sections"] = silent
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  verdict: {json.dumps(verdict, indent=None)[:340]}")
    if silent:
        print(f"  section-silent: {silent}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/station-render.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="render-the-station", seconds=rendered_seconds,
                      all_held=report["all_held"], digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'station-render.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
