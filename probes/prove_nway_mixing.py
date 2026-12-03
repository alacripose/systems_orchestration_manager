"""Prove N-way descriptor mixing, since the station draws six tracks and the blend is only 2-way.

`spectrogram_voice` blends **two** sources: `corpus_voice`, `corpus_voice_b` and a scalar `blend`. The
station picks six. So mixing has to happen either N times through a 2-way primitive — which loses the
meaning of the weights and is order-dependent — or **once, in descriptor space**, before the renderer ever
sees a voice.

This probe proves the second, and the proof has four parts, each of which can fail:

  1. **the blend is a valid descriptor** — every field the star reads survives the mix;
  2. **the blend sits between its inputs** — on every field, the mixed value is inside the input range. A
     blend outside its inputs means the weights are wrong, which is what a naive average of ratios gets;
  3. **the weights do the work** — equal weights land at the centroid, and pushing weight onto one input
     moves the blend toward it monotonically. That is what makes the weights meaningful rather than
     decorative;
  4. **it is not a 2-way primitive called twice** — an N-way mix whose result depends on input order is not
     a mix. The probe shuffles the inputs and requires the same result, which a chained 2-way blend fails.

## What this does not claim

A descriptor blend is not a validated render. It says the six tracks can be combined into one parameter set
that is measurable, ordered and order-independent. Whether that parameter set produces a station worth
listening to is the star's question, answered separately.

Every stage is auditioned through device 37, per the owner's instruction.

    python probes/prove_nway_mixing.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import random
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


def measure_pcm(samples, rate: int) -> dict:
    import numpy as np
    import librosa

    f0, _voiced, _ = librosa.pyin(samples, fmin=55.0, fmax=1200.0, sr=rate, frame_length=2048)
    voiced = f0[np.isfinite(f0)]
    centroid = librosa.feature.spectral_centroid(y=samples, sr=rate)[0]
    rms = librosa.feature.rms(y=samples)[0]
    return {"f0_hz": round(float(np.median(voiced)), 2) if voiced.size else None,
            "brightness": round(float(np.median(centroid) / (rate / 2.0)), 4),
            "loudness_rms": round(float(np.median(rms)), 5),
            "noise_floor": round(float(np.percentile(rms, 10) / max(1e-9, np.median(rms))), 4)}


def mix(descriptors: list[dict], weights: list[float]) -> dict:
    """A weighted mix in descriptor space. Weights are normalised, so they need not sum to one."""
    total = sum(weights) or 1.0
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
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {
        "schema": "popit.prove-nway-mixing/1",
        "why": ("`spectrogram_voice` blends two sources with a scalar. The station draws six, so mixing "
                "happens once in descriptor space rather than N times through a 2-way primitive, which "
                "would make the result order-dependent and the weights meaningless."),
        "n_way": 6,
    }

    sys.path.insert(0, str(POPIT))
    sys.path.insert(0, str(PROJECT))
    import numpy as np
    import librosa
    import spectrogram_voice as sv
    from tools import audition

    library = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    by_no = {entry["no"]: entry["path"] for entry in library["entries"].values()}
    station = json.loads((PROJECT / "fixtures" / "station.real-catalogue.json")
                         .read_text(encoding="utf-8"))
    nos = [track["no"] for track in station["tracks"]]
    report["station"] = {"path": "fixtures/station.real-catalogue.json", "nos": sorted(nos)}

    # --- measure each station track ----------------------------------------------
    descriptors = []
    for number in sorted(nos):
        samples, _ = librosa.load(by_no[number], sr=sv.RATE, mono=True, duration=WINDOW)
        row = measure_pcm(samples, sv.RATE)
        row["no"] = number
        descriptors.append(row)
        print(f"  no {number:3d}: f0 {row['f0_hz']}  brightness {row['brightness']}  "
              f"rms {row['loudness_rms']}  floor {row['noise_floor']}")
    report["inputs"] = descriptors

    # --- 1. the blend is a valid descriptor --------------------------------------
    equal = mix(descriptors, [1.0] * len(descriptors))
    report["equal_weight_blend"] = equal
    print(f"\n  equal-weight blend: {equal}")
    valid = all(equal.get(field) is not None for field in FIELDS)
    report["claim_1_valid"] = {"held": valid,
                               "detail": f"{sum(1 for f in FIELDS if equal.get(f) is not None)}/{len(FIELDS)} "
                                         f"fields present"}

    # --- 2. the blend sits between its inputs ------------------------------------
    between = {}
    for field in FIELDS:
        values = [row[field] for row in descriptors if row.get(field) is not None]
        if not values or equal.get(field) is None:
            continue
        between[field] = {"min": min(values), "max": max(values), "blend": equal[field],
                          "inside": min(values) <= equal[field] <= max(values)}
    report["claim_2_between"] = {"rows": between,
                                 "held": all(row["inside"] for row in between.values())}
    print(f"  all fields inside their input range: {report['claim_2_between']['held']}")
    for field, row in between.items():
        print(f"    {field:13s} blend {row['blend']:>9} in [{row['min']}, {row['max']}] "
              f"inside={row['inside']}")

    # --- 3. the weights move the blend, monotonically ----------------------------
    order = sorted(range(len(descriptors)),
                   key=lambda index: descriptors[index]["brightness"] or 0.0)
    low, high = order[0], order[-1]
    sweep = []
    for weight_high in (0.0, 0.25, 0.5, 0.75, 1.0):
        weights = [0.0] * len(descriptors)
        weights[low] = 1.0 - weight_high
        weights[high] = weight_high
        blended = mix(descriptors, weights)
        sweep.append({"weight_on_brightest": weight_high,
                      "brightness": blended["brightness"]})
    brightness_series = [row["brightness"] for row in sweep]
    monotone = all(later >= earlier - 1e-9
                   for earlier, later in zip(brightness_series, brightness_series[1:]))
    report["claim_3_weights"] = {"sweep": sweep, "monotone": monotone,
                                 "low_no": descriptors[low]["no"],
                                 "high_no": descriptors[high]["no"],
                                 "held": monotone and brightness_series[0] != brightness_series[-1]}
    print(f"\n  weight sweep (toward no {descriptors[high]['no']}, the brightest):")
    for row in sweep:
        print(f"    {row['weight_on_brightest']:.2f} -> brightness {row['brightness']}")
    print(f"    monotone: {monotone}  moves: {brightness_series[0] != brightness_series[-1]}")

    # --- 4. order independence --------------------------------------------------
    baseline = mix(descriptors, [1.0] * len(descriptors))
    shuffled_results = []
    generator = random.Random(20261202)          # fixed, so the shuffle is reproducible
    for _attempt in range(5):
        order_indexes = list(range(len(descriptors)))
        generator.shuffle(order_indexes)
        shuffled = [descriptors[index] for index in order_indexes]
        shuffled_results.append(mix(shuffled, [1.0] * len(shuffled)))
    identical = all(result == baseline for result in shuffled_results)
    report["claim_4_order"] = {"attempts": len(shuffled_results), "identical": identical,
                               "held": identical,
                               "baseline": baseline,
                               "why": ("a chained 2-way blend depends on which source is the carrier and "
                                       "which is the modulator, so reordering changes the result. A true "
                                       "N-way mix does not.")}
    print(f"\n  order independence: {len(shuffled_results)} shuffles identical: {identical}")

    # --- render the blend and audition it ---------------------------------------
    rendered = None
    if not args.no_play:
        bins = 257
        voice = sv._voice({})
        f0 = equal.get("f0_hz") or 165.0
        harmonics = max(3, int(round(3 + (equal.get("brightness") or 0.07) * 80)))
        frames = []
        for step in range(int(2.4 * 24)):
            magnitude = np.zeros((bins,), dtype=np.float64)
            base = int(round(f0 / (sv.RATE / 2.0) * bins))
            envelope = np.sin(np.pi * (step % 12) / 12.0) ** 0.6
            for harmonic in range(1, harmonics + 1):
                index = base * harmonic
                if not (0 <= index < bins):
                    break
                magnitude[index] += (1.0 / harmonic) * envelope
            frames.append(magnitude)
        samples = sv._normalize(sv._resynthesize(frames, voice["seed"]))
        rendered = measure_pcm(samples, sv.RATE)
        report["rendered_blend"] = rendered
        try:
            report["audition"] = audition.play(samples, sv.RATE)
            print(f"  auditioned the blended render: {report['audition']['seconds']}s -> device 37")
        except Exception as error:      # noqa: BLE001
            report["audition"] = {"refused": f"{type(error).__name__}: {error}"[:140]}
    report["rendered_blend_uses_the_blend"] = (
        rendered is not None and rendered.get("f0_hz") is not None)

    verdict = {
        "the_six_station_tracks_were_measured": len(descriptors) == len(nos),
        "the_blend_is_a_valid_descriptor": report["claim_1_valid"]["held"],
        "the_blend_sits_between_its_inputs": report["claim_2_between"]["held"],
        "the_weights_move_the_blend_monotonically": report["claim_3_weights"]["held"],
        "the_mix_is_order_independent": report["claim_4_order"]["held"],
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  verdict: {json.dumps(verdict, indent=None)[:320]}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/nway-mixing.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="prove-nway-mixing", all_held=report["all_held"],
                      n=len(descriptors), digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'nway-mixing.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
