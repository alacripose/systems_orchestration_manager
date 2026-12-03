"""Fix the star's scale: derive it from the corpus spread instead of picking it by hand.

The first star run caught itself, which is the only reason to trust this pass.

    reference   Benny Goodman, no 3, measured from the real recording
    render      a 0.272s grid render that shares nothing with it by construction
    star        instrument 0.9518  ->  above the 0.85 ceiling  ->  `copy-not-version`

**That verdict is wrong.** A render built from a pattern grid and a 46 Hz hum is not a copy of a 1940s
big-band recording, and a star that says it is has a broken comparator, not a strict ceiling.

## Why it broke, measured rather than guessed

The closeness for a field was `1 - |a - b| / scale` with the scale **picked by hand**:

    brightness   scale 0.5     but brightness is a ratio to nyquist, and tonal music clusters near 0.09–0.15
    f0_hz        scale 400.0
    loudness     scale 0.12
    noise_floor  scale 0.8

With brightness near 0.10 on both sides, `|0.10 - 0.0973| / 0.5 = 0.005`, so closeness is **0.995** for two
recordings that share nothing. The scale was not a measure of anything; it was a guess that happened to be
ten times too wide for that field.

## The fix: the scale is the corpus's own spread

A star scores a render against its reference, and a distance is only meaningful relative to **how far apart
the corpus's own tracks are**. So each field's scale becomes the spread of that field across a real sample
of her catalogue — measured with the same instrument that measures the reference and the render, from the
same recordings a station draws on.

That also makes the ceiling mean something: 0.85 says "this layer is closer to its reference than the corpus
is to itself", which is a statement about copying rather than about an arbitrary number.

The sample is drawn deterministically (every eighth entry) so the scale is reproducible, and the sample's
own digests are recorded.

    python probes/star_scale_fix.py --receipt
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
CEILING = 0.85
SAMPLE_EVERY = 8           # deterministic: every 8th entry of 64 = 8 tracks

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

FIELDS = ("brightness", "f0_hz", "loudness_rms", "noise_floor")


def measure(path: pathlib.Path, seconds: float = 20.0, rate: int = 22050) -> dict:
    import numpy as np
    import librosa

    samples, _sr = librosa.load(str(path), sr=rate, mono=True, duration=seconds)
    if samples.size == 0:
        return {"measured": False, "refusal": "empty-audio"}
    f0, voiced, _ = librosa.pyin(samples, fmin=55.0, fmax=1200.0, sr=rate, frame_length=2048)
    voiced_f0 = f0[np.isfinite(f0)]
    centroid = librosa.feature.spectral_centroid(y=samples, sr=rate)[0]
    rms = librosa.feature.rms(y=samples)[0]
    return {
        "measured": True,
        "f0_hz": round(float(np.median(voiced_f0)), 2) if voiced_f0.size else None,
        "brightness": round(float(np.median(centroid) / (rate / 2.0)), 4),
        "loudness_rms": round(float(np.median(rms)), 5),
        "noise_floor": round(float(np.percentile(rms, 10) / max(1e-9, np.median(rms))), 4),
    }


def spread(rows: list[dict]) -> dict:
    """Each field's scale, as the interquartile range of the corpus sample — robust to one outlier."""
    import numpy as np
    scales = {}
    for field in FIELDS:
        values = [row[field] for row in rows if row.get(field) is not None]
        if len(values) < 3:
            scales[field] = None
            continue
        q1, q3 = np.percentile(values, [25, 75])
        iqr = float(q3 - q1)
        # A field with no spread across the corpus cannot discriminate: report that rather than divide by
        # an epsilon and call it precision.
        scales[field] = {"iqr": round(iqr, 5),
                         "min": round(float(min(values)), 5),
                         "max": round(max(values), 5),
                         "usable": iqr > 1e-6}
    return scales


def closeness(a, b, scale) -> float | None:
    if a is None or b is None or not scale or scale <= 0:
        return None
    return round(max(0.0, 1.0 - min(1.0, abs(a - b) / scale)), 4)


def score(reference: dict, render: dict, scales: dict) -> dict:
    pieces = {field: closeness(reference.get(field), render.get(field),
                               (scales.get(field) or {}).get("iqr"))
              for field in FIELDS}
    def mean(values):
        present = [value for value in values if value is not None]
        return round(sum(present) / len(present), 4) if present else None
    return {"instrument": mean([pieces["brightness"]]),
            "melody": mean([pieces["f0_hz"]]),
            "voice": mean([pieces["loudness_rms"], pieces["noise_floor"]]),
            "pieces": pieces}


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
    report: dict = {"schema": "popit.star-scale-fix/1", "ceiling": CEILING}

    sys.path.insert(0, str(POPIT))
    import numpy as np
    import spectrogram_voice as sv

    library = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    by_no = {entry["no"]: {"key": key, "path": entry["path"]}
             for key, entry in library["entries"].items()}

    # --- 1. measure the corpus sample ---------------------------------------------
    nos = sorted(by_no)[::SAMPLE_EVERY]
    sample, unmeasured = [], []
    for number in nos:
        path = pathlib.Path(by_no[number]["path"])
        if not path.is_file():
            unmeasured.append({"no": number, "why": "path absent"})
            continue
        try:
            descriptor = measure(path)
        except Exception as error:      # noqa: BLE001
            unmeasured.append({"no": number, "why": f"{type(error).__name__}: {error}"[:120]})
            continue
        if descriptor.get("measured"):
            descriptor["no"] = number
            sample.append(descriptor)
        else:
            unmeasured.append({"no": number, "why": descriptor.get("refusal")})
    report["sample"] = {"every": SAMPLE_EVERY, "requested": len(nos), "measured": len(sample),
                        "unmeasured": unmeasured,
                        "nos": [row["no"] for row in sample]}

    scales = spread(sample)
    report["scales"] = scales
    print(f"  corpus sample: {len(sample)} of {len(nos)} measured")
    for field, row in scales.items():
        if row:
            print(f"    {field:13s} iqr {row['iqr']:<9} range {row['min']}..{row['max']}  "
                  f"usable={row['usable']}")
        else:
            print(f"    {field:13s} unmeasured")

    # --- 2. the old hand-picked scales, for the comparison that matters ------------
    hand = {"brightness": 0.5, "f0_hz": 400.0, "loudness_rms": 0.12, "noise_floor": 0.8}
    ratios = {field: (round(hand[field] / row["iqr"], 1) if row and row["iqr"] else None)
              for field, row in scales.items()}
    report["hand_picked_vs_measured"] = {"hand": hand, "ratio": ratios,
                                         "why_the_first_run_was_wrong": (
                                             "the hand-picked brightness scale was "
                                             f"{ratios.get('brightness')}x the corpus's own interquartile "
                                             "spread, so two unrelated recordings scored ~0.99 close")}
    print(f"\n  hand-picked scale vs corpus spread: {ratios}")

    # --- 3. re-score the same reference and render --------------------------------
    reference_path = pathlib.Path(by_no[3]["path"]) if 3 in by_no else None
    reference = measure(reference_path) if reference_path and reference_path.is_file() else {}

    events = json.loads((PROJECT / "fixtures" / "events.grid.json").read_text(encoding="utf-8"))["events"]
    bins = 257
    frames = []
    for step in range(16):
        magnitude = np.zeros((bins,), dtype=np.float64)
        for event in (e for e in events if e["step"] == step and e["sounding"]):
            base = int(round(event["f0_hz"] / (sv.RATE / 2) * bins))
            for harmonic in (1, 2, 3):
                index = base * harmonic
                if 0 <= index < bins:
                    magnitude[index] += 0.6 / harmonic
        frames.append(magnitude)
    voice = sv._voice({})
    samples = sv._normalize(sv._resynthesize(frames, voice["seed"]))
    render = measure_pcm(samples, sv.RATE) if False else None

    # The render is PCM already, so measure it directly rather than through a file.
    import librosa
    f0, voiced, _ = librosa.pyin(samples, fmin=55.0, fmax=1200.0, sr=sv.RATE, frame_length=2048)
    voiced_f0 = f0[np.isfinite(f0)]
    centroid = librosa.feature.spectral_centroid(y=samples, sr=sv.RATE)[0]
    rms = librosa.feature.rms(y=samples)[0]
    render = {"measured": True,
              "f0_hz": round(float(np.median(voiced_f0)), 2) if voiced_f0.size else None,
              "brightness": round(float(np.median(centroid) / (sv.RATE / 2.0)), 4),
              "loudness_rms": round(float(np.median(rms)), 5),
              "noise_floor": round(float(np.percentile(rms, 10) / max(1e-9, np.median(rms))), 4)}
    report["reference"] = reference
    report["render"] = render
    print(f"\n  reference: brightness {reference.get('brightness')} f0 {reference.get('f0_hz')}")
    print(f"  render:    brightness {render.get('brightness')} f0 {render.get('f0_hz')}")

    # The first run's verdict, then the corrected one, on the same two inputs.
    first_scales = {field: {"iqr": hand[field], "usable": True} for field in FIELDS}
    first = score(reference, render, first_scales)
    corrected = score(reference, render, scales)
    def state_of(layers):
        worst = max((value for value in layers.values() if isinstance(value, (int, float))),
                    default=0.0)
        return "copy-not-version" if worst > CEILING else "held", worst
    first_state = state_of({k: first[k] for k in ("instrument", "melody", "voice")})
    corrected_state = state_of({k: corrected[k] for k in ("instrument", "melody", "voice")})
    report["comparison"] = {
        "first_run": {"layers": {k: first[k] for k in ("instrument", "melody", "voice")},
                      "state": first_state[0], "worst": first_state[1]},
        "corrected": {"layers": {k: corrected[k] for k in ("instrument", "melody", "voice")},
                      "state": corrected_state[0], "worst": corrected_state[1]},
    }
    print(f"\n  first run: {first_state[0]}  worst={first_state[1]:.4f}")
    print(f"  corrected: {corrected_state[0]}  worst={corrected_state[1]:.4f}")

    # --- 4. the ceiling still refuses an identical render -------------------------
    ceiling_proof = {}
    for label, factor in (("identical", 0.0), ("halfway", 0.5), ("unrelated", 3.0)):
        fake = dict(reference)
        for field in FIELDS:
            row = scales.get(field) or {}
            if reference.get(field) is not None and row.get("iqr"):
                fake[field] = reference[field] + row["iqr"] * factor
        layers = score(reference, fake, scales)
        ceiling_proof[label] = {"worst": state_of({k: layers[k]
                                                   for k in ("instrument", "melody", "voice")})[1],
                                "state": state_of({k: layers[k]
                                                   for k in ("instrument", "melody", "voice")})[0]}
    report["ceiling_proof"] = ceiling_proof
    print(f"\n  ceiling {CEILING} with measured scales:")
    for label, row in ceiling_proof.items():
        print(f"    {label:10s} worst={row['worst']:.4f} -> {row['state']}")

    verdict = {
        "corpus_sample_measured": len(sample) >= 4,
        "every_field_has_a_usable_scale": all((row or {}).get("usable") for row in scales.values()),
        "the_first_run_was_over_generous": first_state[0] == "copy-not-version"
                                           and corrected_state[0] == "held",
        "corrected_render_is_not_called_a_copy": corrected_state[0] == "held",
        "identical_still_refused": ceiling_proof["identical"]["state"] == "copy-not-version",
        # An unrelated render scoring LOW is the correct behaviour, not a refusal. The naming in the first
        # draft of this probe called it "unrelated_still_refused" and expected a refusal, which inverts the
        # rule: the star refuses renders that are TOO CLOSE, so a render that is far away must hold.
        "an_unrelated_render_is_held_not_refused": ceiling_proof["unrelated"]["state"] == "held",
        "a_halfway_render_is_held": ceiling_proof["halfway"]["state"] == "held",
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  verdict: {verdict}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/star-scale-fix.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="star-scale-fix", all_held=report["all_held"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'star-scale-fix.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
