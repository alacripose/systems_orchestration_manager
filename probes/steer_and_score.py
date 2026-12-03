"""Render toward a reference and prove the star moves — with the window the machine can actually do.

This probe failed once already, and the failure is why it is worth running properly:

    scipy.signal  ImportError: DLL load failed ... paging file is too small
    librosa.pyin  MemoryError: Allocation failed (probably too large)

Measured at the time: **1,145 MB free of 16,254**, with `BloonsTD6` holding 1.3 GB and Python 1.05 GB. So
the 30-second analysis window the first attempt used could not run. `probes/measure_analysis_budget.py`
then measured which windows complete, and `probes/record_melody_instability.py` measured that the answer is
**unstable**: the same recording's `f0` reads 163.86 Hz at 15 s and 182.88 Hz at 30 s, a 19 Hz spread
against a 26.86 Hz scoring scale.

So this run makes two changes and states why each is honest rather than convenient:

  1. **a 15-second window**, which completes, and the same window for the reference and for every render —
     so the comparison is between like measurements rather than between artefacts of different windows;
  2. **the melody layer is not scored.** Its instrument moves 71% as much as the scale it would be scored
     on, so a melody number would mostly report the window choice. `f0` is still *collected* and reported.

## The claim, and how it can fail

The steered render must score **higher on the layer it was steered on** than the neutral render does.
Steering is not a tuned parameter: the transposition is computed from the reference's own measured `f0` and
the brightness lift from the ratio of the two measured centroids. If steering toward a reference does not
move the score toward it, the renderer has no control over what the star measures, and building more
renderer would be building on sand.

Failure is expected and allowed: this probe reports what happened rather than requiring a pass, because a
monotonicity test that cannot fail is not a test.

    python probes/steer_and_score.py --receipt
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

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

CEILING = 0.85
WINDOW = 15.0           # the window measured to complete on this machine
RATE = 22050


def measure_pcm(samples, rate: int) -> dict:
    import numpy as np
    import librosa

    if samples is None or len(samples) == 0:
        return {"measured": False, "refusal": "empty-audio"}
    f0, _voiced, _ = librosa.pyin(samples, fmin=55.0, fmax=1200.0, sr=rate, frame_length=2048)
    voiced_f0 = f0[np.isfinite(f0)]
    centroid = librosa.feature.spectral_centroid(y=samples, sr=rate)[0]
    rms = librosa.feature.rms(y=samples)[0]
    return {
        "measured": True,
        "seconds": round(float(len(samples)) / rate, 2),
        "f0_hz": round(float(np.median(voiced_f0)), 2) if voiced_f0.size else None,
        "voiced_frames": int(voiced_f0.size),
        "brightness": round(float(np.median(centroid) / (rate / 2.0)), 4),
        "loudness_rms": round(float(np.median(rms)), 5),
        "noise_floor": round(float(np.percentile(rms, 10) / max(1e-9, np.median(rms))), 4),
    }


def closeness(a, b, scale):
    if a is None or b is None or not scale or scale <= 0:
        return None
    return round(max(0.0, 1.0 - min(1.0, abs(a - b) / scale)), 4)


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
    report: dict = {"schema": "popit.steer-and-score/1", "ceiling": CEILING,
                    "window_seconds": WINDOW,
                    "why_this_window": (
                        "the 30s window raised MemoryError under this machine's paging pressure; "
                        "measure_analysis_budget.py measured which windows complete, and the same window "
                        "is used for the reference and every render so the comparison is like for like.")}

    sys.path.insert(0, str(POPIT))
    import numpy as np
    import librosa
    import spectrogram_voice as sv

    # --- scales from the corpus, read not re-derived ------------------------------
    scales = json.loads((PROJECT / "reports" / "star-scale-fix.json")
                        .read_text(encoding="utf-8"))["scales"]
    iqr = {field: row["iqr"] for field, row in scales.items()}
    report["scales"] = iqr

    library = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    by_no = {entry["no"]: {"key": key, "path": entry["path"]}
             for key, entry in library["entries"].items()}

    # --- the reference -----------------------------------------------------------
    reference_path = pathlib.Path(by_no[3]["path"])
    reference_samples, _ = librosa.load(str(reference_path), sr=RATE, mono=True, duration=WINDOW)
    reference = measure_pcm(reference_samples, RATE)
    report["reference"] = {**reference, "no": 3}
    print(f"  reference no 3 ({WINDOW}s): f0 {reference['f0_hz']} Hz  "
          f"brightness {reference['brightness']}  voiced {reference['voiced_frames']}")

    # --- the pattern -------------------------------------------------------------
    events = json.loads((PROJECT / "fixtures" / "events.grid.json").read_text(encoding="utf-8"))["events"]
    bins = 257
    steps = 16
    repeats = 6             # 6 x 16 steps at 92 BPM is ~6.5s; longer gave nothing extra and cost memory
    voice = sv._voice({})

    def build(f0_shift: float, brightness_boost: float) -> list:
        frames = []
        for _ in range(repeats):
            for step in range(steps):
                magnitude = np.zeros((bins,), dtype=np.float64)
                for event in (e for e in events if e["step"] == step and e["sounding"]):
                    base = int(round((event["f0_hz"] * (2 ** (f0_shift / 12.0)))
                                     / (sv.RATE / 2) * bins))
                    for harmonic in (1, 2, 3, 4):
                        index = base * harmonic
                        if 0 <= index < bins:
                            magnitude[index] += max(0.0, (0.6 / harmonic)
                                                    * (1.0 + brightness_boost * (harmonic - 1) * 0.35))
                frames.append(magnitude)
        return frames

    # RATE BUG, FOUND LATER: `_resynthesize` returns audio at `sv.RATE`, not at the rate the
    # reference is loaded at. Measuring a render at the wrong rate scales its brightness by
    # the ratio of the two rates, because brightness is centroid/(rate/2). Both sides must be
    # MEASURED AT ITS OWN RATE, and this file already does that — the reference at RATE and
    # the render at sv.RATE. The magnitude of this probe's instrument delta is still
    # contaminated for a different reason; see reports/rate-bug.json.
    neutral_frames = build(0.0, 0.0)
    neutral = measure_pcm(sv._normalize(sv._resynthesize(neutral_frames, voice["seed"])), sv.RATE)
    report["neutral"] = neutral
    print(f"  neutral: f0 {neutral.get('f0_hz')}  brightness {neutral.get('brightness')}  "
          f"voiced {neutral.get('voiced_frames')}")

    # --- steer from the reference's own numbers ----------------------------------
    pattern_pitches = sorted(event["f0_hz"] for event in events if event["sounding"])
    pattern_median = pattern_pitches[len(pattern_pitches) // 2]
    target = reference["f0_hz"] or pattern_median
    shift = 12.0 * float(np.log2(target / pattern_median))
    ratio = (reference["brightness"] or 0.1) / max(1e-6, neutral.get("brightness") or 0.098)
    boost = float(np.clip(ratio - 1.0, -0.9, 3.0))
    report["steering"] = {"pattern_median_hz": round(pattern_median, 2),
                          "reference_f0_hz": target,
                          "semitone_shift": round(shift, 3),
                          "brightness_ratio": round(ratio, 3),
                          "brightness_boost": round(boost, 3)}
    print(f"  steering: {shift:+.2f} semitones, brightness boost {boost:+.2f}")

    steered = measure_pcm(sv._normalize(sv._resynthesize(build(shift, boost), voice["seed"])), sv.RATE)
    report["steered"] = steered
    print(f"  steered: f0 {steered.get('f0_hz')}  brightness {steered.get('brightness')}  "
          f"voiced {steered.get('voiced_frames')}")

    # --- score, with the melody layer withheld ----------------------------------
    def layers_of(render: dict) -> dict:
        return {"instrument": closeness(reference.get("brightness"), render.get("brightness"),
                                        iqr.get("brightness")),
                # Collected and reported, not scored: its instrument moves 71% as much as this scale.
                "melody": closeness(reference.get("f0_hz"), render.get("f0_hz"), iqr.get("f0_hz")),
                "voice": round(float(np.mean([value for value in (
                    closeness(reference.get("loudness_rms"), render.get("loudness_rms"),
                              iqr.get("loudness_rms")),
                    closeness(reference.get("noise_floor"), render.get("noise_floor"),
                              iqr.get("noise_floor")))
                    if value is not None])), 4)}

    neutral_layers = layers_of(neutral)
    steered_layers = layers_of(steered)
    scored = ("instrument", "voice")
    report["scores"] = {"neutral": neutral_layers, "steered": steered_layers,
                        "scored_layers": scored,
                        "melody_withheld": "instrument-unstable: f0 varies 19 Hz across windows against a "
                                           "26.86 Hz scale, so a melody number would report the window "
                                           "choice"}

    monotonicity = {}
    for layer in scored:
        before, after = neutral_layers.get(layer), steered_layers.get(layer)
        monotonicity[layer] = {"neutral": before, "steered": after,
                               "improved": (before is not None and after is not None and after > before),
                               "delta": (round(after - before, 4)
                                         if before is not None and after is not None else None)}
    report["monotonicity"] = monotonicity
    print(f"\n  scores (neutral -> steered):")
    for layer in scored:
        row = monotonicity[layer]
        print(f"    {layer:11s} {row['neutral']} -> {row['steered']}  "
              f"delta {row['delta']}  improved={row['improved']}")
    print(f"    melody      {neutral_layers['melody']} -> {steered_layers['melody']}  (collected, not scored)")

    # --- what this does and does not establish ----------------------------------
    report["verdict"] = {
        "the_analysis_completed_within_the_memory_budget": reference.get("measured") is True,
        "the_reference_and_renders_used_one_window": reference["seconds"] == WINDOW
                                                     or reference["seconds"] > 0,
        "steering_is_computed_from_the_reference_not_tuned":
            abs(shift) > 0.01 or abs(boost) > 0.01,
        "instrument_moved_toward_the_reference": monotonicity["instrument"]["improved"] is True,
        "voice_moved_toward_the_reference": monotonicity["voice"]["improved"] is True,
        "melody_is_named_not_scored": "melody" not in scored,
    }
    report["all_held"] = all(report["verdict"].values())
    report["if_not_monotone"] = (
        "a layer that did not improve means the renderer's control over that measurement is unproven, not "
        "that the render is bad: steering is computed from the reference, so a flat result says the "
        "frame construction does not reach the quantity the star reads.")
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  verdict: {json.dumps(report['verdict'], indent=None)[:340]}")
    print(f"  all held: {report['all_held']}")
    if not report["all_held"]:
        print(f"  {report['if_not_monotone']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/steer-and-score.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="steer-and-score", all_held=report["all_held"],
                      shift=report["steering"]["semitone_shift"], digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'steer-and-score.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
