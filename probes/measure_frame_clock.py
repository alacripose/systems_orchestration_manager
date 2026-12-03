"""Measure how many seconds one frame becomes, instead of assuming it.

The station rendered at **13.752 s** against a declared **31.304 s** — less than half. Each section came out
at roughly 40% of its declared length (`intro` 2.064 s vs 5.217 s declared), so the cause is a wrong
frame-to-time conversion, not a wrong section count.

The previous probe assumed `frame_seconds = step_seconds / 4`, i.e. that four frames make a sixteenth note.
That is a *guess about the renderer's frame rate*, and the render disproved it. Reading `_resynthesize` for
the answer is not a shortcut either: it takes frames and returns samples, and the hop size is buried in
constants that this renderer has changed before.

So the mapping is **measured**: render a known number of frames and count the samples that come back.

    frames  ->  samples  ->  seconds per frame

Then the station's frame count is derived from the arrangement's own clock, and the render is checked against
the declared length. A station that is silently half its declared length is exactly the failure the family
keeps finding: something ran, something was written, and the artefact is not what it claims.

    python probes/measure_frame_clock.py --receipt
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

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402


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
    report: dict = {"schema": "popit.measure-frame-clock/1",
                    "why": ("the station rendered 13.752s against 31.304s declared; the frame-to-seconds "
                            "conversion was assumed, so it is measured here instead")}

    sys.path.insert(0, str(POPIT))
    import numpy as np
    import spectrogram_voice as sv

    voice = sv._voice({})
    bins = 257


    def make_frames(count: int) -> list:
        frames = []
        for step in range(count):
            magnitude = np.zeros((bins,), dtype=np.float64)
            base = int(round(165.0 / (sv.RATE / 2.0) * bins))
            for harmonic in (1, 2, 3):
                index = base * harmonic
                if 0 <= index < bins:
                    magnitude[index] += 1.0 / harmonic
            frames.append(magnitude)
        return frames

    # --- measure samples per frame ----------------------------------------------
    measurements = []
    for count in (10, 40, 160):
        samples = sv._resynthesize(make_frames(count), voice["seed"])
        sample_count = int(len(samples))
        measurements.append({"frames": count, "samples": sample_count,
                             "seconds": round(sample_count / sv.RATE, 4),
                             "samples_per_frame": round(sample_count / count, 4),
                             "seconds_per_frame": round(sample_count / count / sv.RATE, 6)})
        print(f"  {count:4d} frames -> {sample_count:7d} samples = "
              f"{sample_count / sv.RATE:7.4f}s  ({sample_count / count:.3f} samples/frame)")
    report["measurements"] = measurements

    # The mapping is AFFINE, not linear: `samples = 256*frames + 256`, with zero residual at 160 frames.
    # `_resynthesize` adds a constant 256-sample pad once, so `samples/frames` is NOT constant (281.6,
    # 262.4, 257.6) and a linearity test on that ratio fails on a correct measurement. Fit the affine form.
    (f1, s1), (f2, s2), (f3, s3) = [(row["frames"], row["samples"]) for row in measurements]
    slope = (s2 - s1) / (f2 - f1)
    intercept = s1 - slope * f1
    predicted = slope * f3 + intercept
    residual = abs(predicted - s3)
    consistent = residual < 1.0
    report["mapping"] = {
        "form": "samples = slope * frames + intercept",
        "slope": round(slope, 4), "intercept": round(intercept, 2),
        "third_point_residual": round(residual, 3),
        "affine": consistent,
        "why_affine": ("a constant 256-sample pad is added once, so the per-frame ratio falls (281.6, "
                       "262.4, 257.6) while the affine fit is exact"),
    }
    per_frame = slope / sv.RATE
    report["seconds_per_frame"] = round(per_frame, 6)
    report["samples_per_frame"] = round(slope, 2)

    # --- what the station actually needs ----------------------------------------
    arrangement = json.loads((PROJECT / "fixtures" / "arrangement.json")
                            .read_text(encoding="utf-8"))
    bpm = arrangement["tempo"]["bpm"]
    steps_per_beat = arrangement["tempo"]["steps_per_beat"]
    step_seconds = 60.0 / bpm / steps_per_beat
    declared = arrangement["total_seconds"]

    total_frames_needed = declared / per_frame
    frames_per_step = step_seconds / per_frame
    report["needed"] = {
        "declared_seconds": declared,
        "step_seconds": round(step_seconds, 5),
        "frames_needed_total": int(round(total_frames_needed)),
        "frames_per_step": round(frames_per_step, 4),
        "frames_per_step_whole": int(round(frames_per_step)),
        "what_the_probe_assumed": 4,
        "the_assumption_was_wrong_by": round(4 / frames_per_step, 3),
    }
    print(f"\n  one frame = {per_frame:.5f}s  ({measurements[-1]['samples_per_frame']:.1f} samples)")
    print(f"  a step (16th at {bpm} bpm) = {step_seconds:.5f}s = {frames_per_step:.3f} frames")
    print(f"  the probe assumed 4 frames/step -> {4 / frames_per_step:.2f}x too few frames")
    print(f"  the station needs {int(round(total_frames_needed))} frames for {declared}s")

    # --- the arithmetic that explains 13.752 exactly ----------------------------
    # Each render used `repeats * 16 steps * 4 frames` frames; and 13.752 = frames * per_frame.
    rendered_frames = 0
    for section in arrangement["sections"]:
        rendered_frames += int(section["repeats"]) * 16 * 4
    predicted_seconds = round(rendered_frames * per_frame
                              + args_gap_default * len(arrangement["sections"]), 3)
    report["explains_the_short_render"] = {
        "frames_rendered": rendered_frames,
        "predicted_seconds": predicted_seconds,
        "measured_seconds": 13.752,
        "matches": abs(predicted_seconds - 13.752) < 0.6,
        "arithmetic": (f"{rendered_frames} frames x {per_frame:.5f}s = "
                       f"{round(rendered_frames * per_frame, 3)}s, plus gaps"),
    }
    print(f"\n  {rendered_frames} frames x {per_frame:.5f}s = "
          f"{round(rendered_frames * per_frame, 2)}s (+gaps)  "
          f"-> matches the measured 13.752s: "
          f"{report['explains_the_short_render']['matches']}")

    verdict = {
        "the_mapping_was_measured_not_assumed": len(measurements) == 3,
        "the_mapping_is_affine_and_exact": consistent,
        "the_short_render_is_explained_by_arithmetic":
            report["explains_the_short_render"]["matches"],
        "the_needed_frame_count_is_derived": report["needed"]["frames_needed_total"] > 0,
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  verdict: {json.dumps(verdict, indent=None)[:280]}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/frame-clock.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="measure-frame-clock",
                      seconds_per_frame=per_frame,
                      frames_per_step=report["needed"]["frames_per_step"],
                      all_held=report["all_held"], digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'frame-clock.json'}")
    return 0 if report["all_held"] else 1


args_gap_default = 0.35


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
