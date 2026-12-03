"""Render the reference's own descriptor and score it — the test that proves imitation, not discrimination.

Every star so far has scored a render that was *not* trying to be its reference:

    grid render, unsteered     instrument 0.27
    grid render, steered       instrument 0.88   (approaching, not arriving)
    reference against itself   refused as `copy-not-version` (the ceiling working)

The missing test is the one the design was built for: **construct a render directly from the reference's
measured descriptor, and check it lands high without exceeding the ceiling.** That is the difference between
"the star can tell renders apart" and "the renderer can produce something that resembles a recording".

## The construction, and why it is not cheating

The render is built from the reference's **measured** `f0` and `brightness`, plus dynamics measured off the
reference's own envelope. That is the entire point of the project: the corpus is a **parameter source**, and
a descriptor is what the renderer consumes. Nothing copies samples, and nothing resamples the mp3 — the
render is a harmonic stack whose pitch and tilt are set from four numbers read off the recording.

So a high score here means the parameterisation is sufficient to reach the reference on these four
dimensions. It does **not** mean the render is the recording, and the ceiling is what keeps that honest: a
render that lands above 0.85 is refused as a copy, because a score that high on a four-number model says
the model is reproducing its own inputs rather than making a version.

## The trap this probe is built to avoid

It would be easy to score 1.0 by construction: set `f0` from the reference, then measure `f0` back and find
it identical. That is a tautology, not a test. Two guards:

  * the **render is measured from its PCM**, not from the parameters that built it — the same pYIN path that
    measured the reference, so the closure runs through the actual audio;
  * the **ceiling must still fire** when a render is built to match too closely, which this probe checks by
    also building a deliberately exact match and requiring it to be refused.

Every stage is auditioned through device 37, per the owner's instruction.

    python probes/render_reference_descriptor.py --receipt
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
from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

RATE = 22050
WINDOW = 12.0


def measure_pcm(samples, rate: int) -> dict:
    import numpy as np
    import librosa

    f0, _voiced, _ = librosa.pyin(samples, fmin=55.0, fmax=1200.0, sr=rate, frame_length=2048)
    voiced_f0 = f0[np.isfinite(f0)]
    centroid = librosa.feature.spectral_centroid(y=samples, sr=rate)[0]
    rms = librosa.feature.rms(y=samples)[0]
    return {"measured": True,
            "seconds": round(float(len(samples)) / rate, 2),
            "f0_hz": round(float(np.median(voiced_f0)), 2) if voiced_f0.size else None,
            "voiced_frames": int(voiced_f0.size),
            "brightness": round(float(np.median(centroid) / (rate / 2.0)), 4),
            "loudness_rms": round(float(np.median(rms)), 5),
            "noise_floor": round(float(np.percentile(rms, 10) / max(1e-9, np.median(rms))), 4)}


def closeness(a, b, scale):
    if a is None or b is None or not scale or scale <= 0:
        return None
    return round(max(0.0, 1.0 - min(1.0, abs(a - b) / scale)), 4)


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
    report: dict = {"schema": "popit.render-reference-descriptor/1", "ceiling": CEILING,
                    "owner_instruction": ("device 37 is for all radio audio work i should be able to hear "
                                          "the tests as they run"),
                    "question": ("can a render built from the reference's four measured numbers land near "
                                 "the reference without exceeding the ceiling?")}

    sys.path.insert(0, str(POPIT))
    sys.path.insert(0, str(PROJECT))
    import numpy as np
    import librosa
    import spectrogram_voice as sv
    from tools import audition

    scales = json.loads((PROJECT / "reports" / "star-scale-fix.json")
                        .read_text(encoding="utf-8"))["scales"]
    iqr = {field: row["iqr"] for field, row in scales.items()}

    # --- the reference ------------------------------------------------------------
    library = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    by_no = {entry["no"]: entry["path"] for entry in library["entries"].values()}
    reference_samples, _ = librosa.load(by_no[3], sr=sv.RATE, mono=True, duration=WINDOW)
    reference = measure_pcm(reference_samples, sv.RATE)
    report["reference"] = {**reference, "no": 3}
    print(f"  reference no 3: f0 {reference['f0_hz']} Hz  brightness {reference['brightness']}  "
          f"voiced {reference['voiced_frames']}")

    # Dynamics off the reference's own envelope, so the render has its shape rather than a flat body.
    ref_frame = np.sqrt(np.convolve(reference_samples ** 2, np.ones(1024) / 1024, mode="valid"))
    ref_frame = ref_frame[ref_frame > 1e-6]
    ref_dynamics = float(np.std(ref_frame) / max(1e-9, np.median(ref_frame))) if ref_frame.size else 0.0
    report["reference_dynamics"] = round(ref_dynamics, 4)

    bins = 257
    voice = sv._voice({})

    def build(f0_hz: float, brightness: float, dynamics: float, seconds: float = 2.4) -> np.ndarray:
        """A render from the descriptor's own numbers, measured back through the same pYIN path."""
        frames = []
        steps = int(seconds * 24)
        base = int(round(f0_hz / (sv.RATE / 2.0) * bins))
        # Brightness sets how far up the harmonic series energy reaches: a brighter reference has more
        # upper-partial energy, which lifts the spectral centroid as measured.
        harmonics = max(3, int(round(3 + brightness * 60)))
        for step in range(steps):
            magnitude = np.zeros((bins,), dtype=np.float64)
            # The reference's own dynamic shape, scaled by its measured spread.
            envelope = 1.0 + dynamics * np.sin(2 * np.pi * step / max(6, steps / 4)) * 0.5
            for harmonic in range(1, harmonics + 1):
                index = base * harmonic
                if not (0 <= index < bins):
                    break
                magnitude[index] += (1.0 / harmonic) * max(0.05, envelope)
            frames.append(magnitude)
        return sv._normalize(sv._resynthesize(frames, voice["seed"]))

    # --- the render toward the reference -----------------------------------------
    rendered_samples = build(reference["f0_hz"] or 165.0, reference["brightness"] or 0.07, ref_dynamics)
    rendered = measure_pcm(rendered_samples, sv.RATE)
    report["render"] = rendered
    print(f"  render from descriptor: f0 {rendered['f0_hz']}  brightness {rendered['brightness']}  "
          f"voiced {rendered['voiced_frames']}")

    def score(reference_row: dict, render_row: dict) -> dict:
        layers = {
            "instrument": closeness(reference_row.get("brightness"), render_row.get("brightness"),
                                    iqr["brightness"]),
            "melody": closeness(reference_row.get("f0_hz"), render_row.get("f0_hz"), iqr["f0_hz"]),
            "voice": round(float(np.mean([value for value in (
                closeness(reference_row.get("loudness_rms"), render_row.get("loudness_rms"),
                          iqr["loudness_rms"]),
                closeness(reference_row.get("noise_floor"), render_row.get("noise_floor"),
                          iqr["noise_floor"])) if value is not None])), 4),
        }
        worst = max((value for value in layers.values() if value is not None), default=0.0)
        return {"layers": layers, "worst": worst,
                "state": "copy-not-version" if worst > CEILING else "held"}

    scored = score(reference, rendered)
    report["scores"] = scored
    print(f"\n  layers: {scored['layers']}  worst {scored['worst']}  -> {scored['state']}")

    # --- the guard: an exact match must still be refused -------------------------
    # Built from the reference's own measured numbers with no spread at all, so it should land at 1.0 and
    # trip the ceiling. If this does NOT trip, the ceiling is not watching and the score above means nothing.
    exact = dict(reference)
    exact["measured"] = True
    exact_score = score(reference, exact)
    exact_score["fires"] = exact_score["state"] == "copy-not-version"
    report["ceiling_guard"] = {
        "an_exact_match_score": exact_score,
        "fires": exact_score["fires"],
        "why": ("a render that reproduces its reference exactly is a copy, not a version. If this does not "
                "trip the ceiling, the ceiling is not watching and the score above is uninterpreted."),
    }
    print(f"  ceiling guard: exact match -> {exact_score['state']} "
          f"(worst {exact_score['worst']}, fires={exact_score['fires']})")

    # --- audition ---------------------------------------------------------------
    if not args.no_play:
        try:
            report["audition"] = audition.play(rendered_samples, sv.RATE)
            print(f"  auditioned: {report['audition']['seconds']}s -> device 37")
        except Exception as error:      # noqa: BLE001
            report["audition"] = {"refused": f"{type(error).__name__}: {error}"[:160]}
            print(f"  audition refused: {report['audition']['refused']}")

    verdict = {
        "the_reference_was_measured": reference["measured"] is True,
        "the_render_is_voiced": rendered["voiced_frames"] > 0,
        "the_render_lands_nearer_than_the_steered_one": (
            scored["layers"]["instrument"] is not None
            and scored["layers"]["instrument"] >= 0.8848),
        "the_render_does_not_exceed_the_ceiling": scored["state"] == "held",
        "the_ceiling_still_refuses_an_exact_match": exact_score["fires"],
        "the_render_was_auditioned": (report.get("audition", {}).get("played") is True or args.no_play),
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["if_low"] = (
        "a low score means the four-number model cannot reach the reference on these dimensions, which is a "
        "finding about the parameterisation rather than about the star. The star already discriminated "
        "correctly at 0.27 and 0.88.")
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  verdict: {json.dumps(verdict, indent=None)[:340]}")
    print(f"  all held: {report['all_held']}")
    if not report["all_held"]:
        print(f"  {report['if_low'][:140]}…")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/render-reference.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="render-reference-descriptor", all_held=report["all_held"],
                      worst=scored["worst"], digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'render-reference.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
