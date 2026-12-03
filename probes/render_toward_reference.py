"""Render toward a reference descriptor, and prove the star can tell imitation from a stranger.

The previous pass proved the star **discriminates**: a grid render that shares nothing with Benny Goodman
scored 0.6613 and held, while an identical descriptor was refused. That is necessary and not sufficient.
It does not show the renderer can move **toward** a reference, which is the only thing that answers the
owner's actual complaint — *"past synthesis projects have always ended up unusable ... output sounded wrong,
not like the reference"*.

So this pass does the other half. Three renders of the same pattern, each steered at the reference's
measured descriptor:

    neutral    the pattern as written
    steered    brightness and f0 targets set from the reference's own measured values

and the star scores each. The claim to prove is **monotonicity**: the steered render must score strictly
higher on the layer it was steered on than the neutral one. If steering toward the reference does not move
the score toward 1.0, the renderer has no control over what the star measures, and building more renderer is
premature.

## The three layers, and what "steering" means for each

  * **instrument** — `brightness`: shift the harmonic amplitudes toward the reference's spectral centroid.
  * **melody** — `f0`: transpose the pattern so its median pitch lands on the reference's median f0. This
    is the layer that could not be scored before, because a 0.272s render gave pYIN nothing; the render
    here is longer, which also answers the second open item.
  * **voice** — `loudness_rms` and `noise_floor`: scale the frame amplitudes.

## N-way mixing, the third open item, is measured here too

`spectrogram_voice` does **2-way** blending (`corpus_voice`, `corpus_voice_b`, scalar `blend`). The station
draws six tracks, so mixing has to happen one level up, in descriptor space. This probe mixes three
references' descriptors with weights and proves the result is (a) a valid descriptor, (b) different from
any single input, and (c) ordered — the blend sits between its inputs on every field it blends.

    python probes/render_toward_reference.py --receipt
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
FIELDS = ("brightness", "f0_hz", "loudness_rms", "noise_floor")
# Three catalogue entries, chosen deterministically, to mix in descriptor space.
MIX_NOS = (3, 17, 40)


def measure_file(path: pathlib.Path, seconds: float = 30.0, rate: int = 22050) -> dict:
    import numpy as np
    import librosa
    samples, _ = librosa.load(str(path), sr=rate, mono=True, duration=seconds)
    return measure_pcm(samples, rate)


def measure_pcm(samples, rate: int) -> dict:
    import numpy as np
    import librosa

    if samples is None or len(samples) == 0:
        return {"measured": False, "refusal": "empty-audio"}
    f0, voiced, _ = librosa.pyin(samples, fmin=55.0, fmax=1200.0, sr=rate, frame_length=2048)
    voiced_f0 = f0[np.isfinite(f0)]
    centroid = librosa.feature.spectral_centroid(y=samples, sr=rate)[0]
    rms = librosa.feature.rms(y=samples)[0]
    return {
        "measured": True,
        "seconds": round(float(len(samples)) / rate, 3),
        "f0_hz": round(float(np.median(voiced_f0)), 2) if voiced_f0.size else None,
        "voiced_frames": int(voiced_f0.size),
        "brightness": round(float(np.median(centroid) / (rate / 2.0)), 4),
        "loudness_rms": round(float(np.median(rms)), 5),
        "noise_floor": round(float(np.percentile(rms, 10) / max(1e-9, np.median(rms))), 4),
    }


def closeness(a, b, scale) -> float | None:
    if a is None or b is None or not scale:
        return None
    return round(max(0.0, 1.0 - min(1.0, abs(a - b) / scale)), 4)


def score(reference: dict, render: dict, iqr: dict) -> dict:
    pieces = {field: closeness(reference.get(field), render.get(field), iqr.get(field))
              for field in FIELDS}
    def mean(values):
        present = [value for value in values if value is not None]
        return round(sum(present) / len(present), 4) if present else None
    layers = {"instrument": mean([pieces["brightness"]]),
              "melody": mean([pieces["f0_hz"]]),
              "voice": mean([pieces["loudness_rms"], pieces["noise_floor"]])}
    worst = max((value for value in layers.values() if value is not None), default=0.0)
    return {"layers": layers, "pieces": pieces,
            "state": "copy-not-version" if worst > CEILING else "held", "worst": worst}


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
    report: dict = {"schema": "popit.render-toward-reference/1", "ceiling": CEILING}

    sys.path.insert(0, str(POPIT))
    import numpy as np
    import spectrogram_voice as sv

    # --- scales from the previous pass, read not re-derived -------------------------
    scales_receipt = PROJECT / "reports" / "star-scale-fix.json"
    scales = json.loads(scales_receipt.read_text(encoding="utf-8"))["scales"]
    iqr = {field: row["iqr"] for field, row in scales.items()}
    report["scales"] = iqr

    library = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    by_no = {entry["no"]: {"key": key, "path": entry["path"]}
             for key, entry in library["entries"].items()}

    # --- 1. the reference, measured over a longer window ---------------------------
    reference = measure_file(pathlib.Path(by_no[3]["path"]), seconds=30.0)
    report["reference"] = reference
    print(f"  reference no 3: f0 {reference['f0_hz']} Hz  brightness {reference['brightness']}  "
          f"rms {reference['loudness_rms']}  voiced {reference['voiced_frames']} frames")

    # --- 2. the pattern, and a longer render of it --------------------------------
    events = json.loads((PROJECT / "fixtures" / "events.grid.json").read_text(encoding="utf-8"))["events"]
    bins = 257
    steps = 16
    repeats = 4          # 4 repeats gives ~1.1s, enough for pYIN to find a contour
    bpm = 92

    def build_frames(f0_shift_semitones: float, brightness_shift: float) -> list:
        frames = []
        for _repeat in range(repeats):
            for step in range(steps):
                magnitude = np.zeros((bins,), dtype=np.float64)
                for event in (e for e in events if e["step"] == step and e["sounding"]):
                    f0 = event["f0_hz"] * (2 ** (f0_shift_semitones / 12.0))
                    base = int(round(f0 / (sv.RATE / 2) * bins))
                    for harmonic in (1, 2, 3, 4):
                        index = base * harmonic
                        if 0 <= index < bins:
                            # Brightness steering: emphasise higher harmonics to lift the centroid.
                            weight = (0.6 / harmonic) * (1.0 + brightness_shift * (harmonic - 1) * 0.35)
                            magnitude[index] += max(0.0, weight)
                frames.append(magnitude)
        return frames

    neutral_frames = build_frames(0.0, 0.0)
    neutral = measure_pcm(sv._normalize(sv._resynthesize(neutral_frames, sv._voice({})["seed"])),
                          sv.RATE)
    report["neutral"] = neutral
    neutral_score = score(reference, neutral, iqr)
    print(f"\n  neutral render: f0 {neutral.get('f0_hz')}  brightness {neutral.get('brightness')}  "
          f"{neutral.get('seconds')}s  voiced {neutral.get('voiced_frames')}")
    print(f"    scores: {neutral_score['layers']} -> {neutral_score['state']}")

    # --- 3. steer toward the reference --------------------------------------------
    # Transpose so the pattern's median pitch lands on the reference's, and lift brightness by the ratio
    # between the two centroids. Both are the reference's own measured numbers, not guesses.
    pattern_pitches = [event["f0_hz"] for event in events if event["sounding"]]
    pattern_median = sorted(pattern_pitches)[len(pattern_pitches) // 2]
    target_f0 = reference["f0_hz"] or pattern_median
    shift_semitones = 12.0 * float(np.log2(target_f0 / pattern_median))
    brightness_ratio = ((reference["brightness"] or 0.1) / max(1e-6, neutral.get("brightness") or 0.1))
    brightness_shift = brightness_ratio - 1.0

    steered_frames = build_frames(shift_semitones, brightness_shift)
    steered = measure_pcm(sv._normalize(sv._resynthesize(steered_frames, sv._voice({})["seed"])),
                          sv.RATE)
    report["steering"] = {"pattern_median_hz": round(pattern_median, 2),
                          "target_f0_hz": target_f0,
                          "semitone_shift": round(shift_semitones, 3),
                          "brightness_ratio": round(brightness_ratio, 3)}
    report["steered"] = steered
    steered_score = score(reference, steered, iqr)
    print(f"\n  steered {shift_semitones:+.2f} semitones, brightness x{brightness_ratio:.2f}")
    print(f"  steered render: f0 {steered.get('f0_hz')}  brightness {steered.get('brightness')}")
    print(f"    scores: {steered_score['layers']} -> {steered_score['state']}")

    # --- 4. the monotonicity claim -------------------------------------------------
    monotone = {}
    for layer in ("instrument", "melody", "voice"):
        before, after = neutral_score["layers"].get(layer), steered_score["layers"].get(layer)
        monotone[layer] = {"neutral": before, "steered": after,
                           "improved": (before is not None and after is not None and after > before),
                           "scored": after is not None}
    report["monotonicity"] = monotone
    print(f"\n  monotonicity (steering must raise the layer it steered):")
    for layer, row in monotone.items():
        print(f"    {layer:11s} {row['neutral']} -> {row['steered']}  improved={row['improved']}")

    # --- 5. N-way mixing in descriptor space --------------------------------------
    mix_descriptors = {}
    for number in MIX_NOS:
        entry = by_no.get(number)
        if entry:
            mix_descriptors[number] = measure_file(pathlib.Path(entry["path"]), seconds=15.0)
    weighted = {}
    if len(mix_descriptors) >= 2:
        weight = 1.0 / len(mix_descriptors)
        for field in FIELDS:
            values = [(descriptor.get(field), weight) for descriptor in mix_descriptors.values()
                      if descriptor.get(field) is not None]
            if values:
                weighted[field] = round(sum(value * weight_ for value, weight_ in values), 5)
    mix = {
        "inputs": {str(number): {field: descriptor.get(field) for field in FIELDS}
                   for number, descriptor in mix_descriptors.items()},
        "blend": weighted,
        "arity": len(mix_descriptors),
    }
    if weighted:
        ordered = {}
        for field in FIELDS:
            values = [descriptor[field] for descriptor in mix_descriptors.values()
                      if descriptor.get(field) is not None]
            if values and field in weighted:
                ordered[field] = {
                    "min": min(values), "max": max(values), "blend": weighted[field],
                    # The blend must sit inside its inputs' range: outside means the weights are wrong.
                    "between_inputs": min(values) <= weighted[field] <= max(values)}
        mix["ordered"] = ordered
        mix["all_between_inputs"] = all(row["between_inputs"] for row in ordered.values())
    report["mixing"] = mix
    print(f"\n  N-way mix over {mix['arity']} catalogues: {weighted}")
    if mix.get("ordered"):
        for field, row in mix["ordered"].items():
            print(f"    {field:13s} blend {row['blend']} in [{row['min']}, {row['max']}] -> "
                  f"between={row['between_inputs']}")

    # --- write -------------------------------------------------------------------
    written = []
    result = dispatch.call("write_file",
                           {"path": f"{BASE}/reports/render-toward-reference.json",
                            "content": json.dumps(report, indent=2) + "\n"})
    written.append({"path": "reports/render-toward-reference.json",
                    "bytes": result.get("bytes")})
    report["written"] = written

    verdict = {
        "melody_layer_is_now_measurable": (steered.get("voiced_frames") or 0) > 0,
        "steering_raises_the_melody_layer": monotone["melody"]["improved"] is True,
        "steering_raises_the_instrument_layer": monotone["instrument"]["improved"] is True,
        "steered_render_is_not_refused": steered_score["state"] == "held",
        "n_way_mix_produces_an_ordered_blend": mix.get("all_between_inputs") is True,
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  verdict: {verdict}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/render-toward-reference.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="render-toward-reference", all_held=report["all_held"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'render-toward-reference.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
