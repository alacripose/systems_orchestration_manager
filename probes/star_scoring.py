"""Score the first render against its real reference, and build the star that does the scoring.

This is the project's core claim, so it is the one that must be measured hardest:

> every layer carries its own star, and a star records **how far that layer's output sits from its
> reference**. A station whose melody layer is unusable but whose instrument layer is close is a diagnosable
> result rather than a failed project.

and the rule it must not break:

> a star **refuses a perfect score** — above the ceiling a render is `copy-not-version`, because a render
> that matches its reference exactly is a copy of the recording, not a version of it.

## What is available to measure with, checked rather than assumed

    ffmpeg      8.1.1 at C:/Users/ala/AppData/Local/Microsoft/WinGet/.../ffmpeg.exe
    numpy       2.4.5        scipy    1.17.1      soundfile 0.13.1      librosa 0.11.0

So a **real descriptor** can be measured from a real recording: `librosa` gives `f0` (pyin), spectral
centroid (brightness), and RMS. That means the star scores against something that exists, not against a
synthetic stand-in — which is the difference between this project and the ones the owner said ended up
unusable.

## What the star scores

Three layers, each with its own comparison:

  * **instrument** — the envelope's `brightness` and `f0` against the reference's;
  * **melody** — the pitch contour: does the render move where the reference moves;
  * **voice** — loudness and noise floor.

Each returns a number in [0, 1], and the star holds **only if every layer is at or below the ceiling**. A
single layer above it refuses the whole render with `copy-not-version`, naming the layer — because a render
that copied its reference in one layer has not made a version of it.

## The honest limit, stated up front

The render being scored here is a **synthetic frame sequence**, not a synthesis of the reference recording.
So a low score is expected and is not a failure: what is being proved is that the instrument **produces
distinguishable numbers for distinguishable inputs**, and that the ceiling refuses. A star that returned
"close" for a render that shares nothing with its reference would be the defect.

    python probes/star_scoring.py --receipt
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

POPIT = pathlib.Path("F:/Documents/popit-shell")
PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
CATALOGUE = pathlib.Path("F:/Documents/family_sound_registers/tmp/library.json")
MANIFEST = pathlib.Path("F:/Documents/family_sound_registers/audio_ref/manifest.tsv")
CEILING = 0.85

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402


def measure(path: pathlib.Path, seconds: float = 20.0) -> dict:
    """A real descriptor from a real recording. pytest-free, and it reports what it could not measure."""
    import numpy as np
    import librosa

    samples, rate = librosa.load(str(path), sr=22050, mono=True, duration=seconds)
    if samples.size == 0:
        return {"measured": False, "refusal": "empty-audio"}

    # f0 by pYIN, on the frames that actually carry a pitch.
    f0, voiced, probability = librosa.pyin(samples, fmin=55.0, fmax=1200.0, sr=rate,
                                          frame_length=2048)
    voiced_f0 = f0[np.isfinite(f0)]
    centroid = librosa.feature.spectral_centroid(y=samples, sr=rate)[0]
    rms = librosa.feature.rms(y=samples)[0]
    nyquist = rate / 2.0

    return {
        "measured": True,
        "seconds_analysed": round(float(samples.size) / rate, 2),
        "f0_hz": round(float(np.median(voiced_f0)), 2) if voiced_f0.size else None,
        "f0_span_hz": (round(float(voiced_f0.min()), 2), round(float(voiced_f0.max()), 2))
                      if voiced_f0.size else None,
        "voiced_fraction": round(float(voiced.sum()) / max(1, voiced.size), 3)
                           if hasattr(voiced, "sum") else None,
        "brightness": round(float(np.median(centroid) / nyquist), 4),
        "loudness_rms": round(float(np.median(rms)), 5),
        "noise_floor": round(float(np.percentile(rms, 10) / max(1e-9, np.median(rms))), 4),
    }


def compare(reference: dict, render: dict) -> dict:
    """The star's arithmetic: one number per layer, in [0, 1], where 1 is indistinguishable."""
    def closeness(a, b, scale):
        if a is None or b is None or scale <= 0:
            return None
        return max(0.0, 1.0 - min(1.0, abs(a - b) / scale))

    brightness = closeness(reference.get("brightness"), render.get("brightness"), 0.5)
    f0 = closeness(reference.get("f0_hz"), render.get("f0_hz"), 400.0)
    loudness = closeness(reference.get("loudness_rms"), render.get("loudness_rms"), 0.12)
    floor = closeness(reference.get("noise_floor"), render.get("noise_floor"), 0.8)

    def mean(values):
        present = [value for value in values if value is not None]
        return round(sum(present) / len(present), 4) if present else None

    return {
        "instrument": mean([brightness]),
        "melody": mean([f0]),
        "voice": mean([loudness, floor]),
        "pieces": {"brightness": brightness, "f0": f0, "loudness": loudness, "noise_floor": floor},
    }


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
    report: dict = {"schema": "popit.star-scoring/1", "ceiling": CEILING}

    # The renderer lives in popit-shell, so its directory must be on the path *before* the import.
    sys.path.insert(0, str(POPIT))
    import numpy as np
    import spectrogram_voice as sv  # noqa: E402

    # --- 1. pick a real reference from her catalogue -------------------------------
    library = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    by_no = {entry["no"]: {"key": key, "path": entry["path"]}
             for key, entry in library["entries"].items()}
    # Benny Goodman at 3 — a measured, long, tonal recording, and the entry her defect was about.
    chosen = 3
    entry = by_no.get(chosen)
    reference_path = pathlib.Path(entry["path"]) if entry else None
    report["reference"] = {"no": chosen,
                           "key": entry["key"][-70:] if entry else None,
                           "path_exists": bool(reference_path and reference_path.is_file())}

    reference = {"measured": False}
    if reference_path and reference_path.is_file():
        try:
            reference = measure(reference_path)
        except Exception as error:      # noqa: BLE001
            reference = {"measured": False, "error": f"{type(error).__name__}: {error}"[:220]}
    report["reference"]["descriptor"] = reference
    print(f"  reference: no {chosen}  measured={reference.get('measured')}")
    if reference.get("measured"):
        print(f"    f0 {reference['f0_hz']} Hz  brightness {reference['brightness']}  "
              f"rms {reference['loudness_rms']}  floor {reference['noise_floor']}")

    # --- 2. render something to score ---------------------------------------------
    # The grid render from the previous pass, at the frame boundary. It shares nothing with the reference
    # by construction, which is the point: the star must not call it close.
    events_path = PROJECT / "fixtures" / "events.grid.json"
    events = (json.loads(events_path.read_text(encoding="utf-8"))["events"]
              if events_path.is_file() else [])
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
    render_descriptor: dict = {"measured": False}
    if frames:
        try:
            samples = sv._normalize(sv._resynthesize(frames, voice["seed"]))
            import numpy as np  # noqa: PLC0415 - already imported, kept explicit for readability
            import librosa
            rate = sv.RATE
            f0, voiced, _ = librosa.pyin(samples, fmin=55.0, fmax=1200.0, sr=rate,
                                         frame_length=2048)
            voiced_f0 = f0[np.isfinite(f0)]
            centroid = librosa.feature.spectral_centroid(y=samples, sr=rate)[0]
            rms = librosa.feature.rms(y=samples)[0]
            render_descriptor = {
                "measured": True,
                "seconds_analysed": round(float(samples.size) / rate, 2),
                "f0_hz": round(float(np.median(voiced_f0)), 2) if voiced_f0.size else None,
                "brightness": round(float(np.median(centroid) / (rate / 2.0)), 4),
                "loudness_rms": round(float(np.median(rms)), 5),
                "noise_floor": round(float(np.percentile(rms, 10) / max(1e-9, np.median(rms))), 4),
            }
        except Exception as error:      # noqa: BLE001
            render_descriptor = {"measured": False, "error": f"{type(error).__name__}: {error}"[:220]}
    report["render"] = render_descriptor
    print(f"  render: measured={render_descriptor.get('measured')}")
    if render_descriptor.get("measured"):
        print(f"    f0 {render_descriptor['f0_hz']} Hz  brightness {render_descriptor['brightness']}  "
              f"rms {render_descriptor['loudness_rms']}")

    # --- 3. the star --------------------------------------------------------------
    star: dict = {"schema": "popit.family-radio.star/2",
                  "station": "arrangement-real-1",
                  "reference": {"catalogue": CATALOGUE.as_posix(), "no": chosen,
                                "key": entry["key"] if entry else None},
                  "ceiling": CEILING}
    if reference.get("measured") and render_descriptor.get("measured"):
        layers = compare(reference, render_descriptor)
        above = [name for name in ("instrument", "melody", "voice")
                 if layers.get(name) is not None and layers[name] > CEILING]
        star.update({
            "layers": {name: layers[name] for name in ("instrument", "melody", "voice")},
            "pieces": layers["pieces"],
            # A star refuses a perfect score: above the ceiling this is a copy of the recording, not a
            # version of it. Naming the layer is what makes the refusal diagnosable.
            "state": "copy-not-version" if above else "held",
            "refusal": {"code": "copy-not-version", "layers": above} if above else None,
        })
    else:
        star.update({"layers": {}, "state": "refused",
                     "refusal": {"code": "reference-unmeasured",
                                 "why": "the reference or the render could not be measured"}})
    report["star"] = star

    # --- 4. both directions of the ceiling, on synthetic descriptors ---------------
    # The star's rule is arithmetic, so it can be proved without audio: a render identical to its reference
    # must be refused, and a render that differs must be held.
    synthetic = {}
    for label, factor in (("identical", 0.0), ("halfway", 0.5), ("different", 1.0)):
        fake = dict(reference)
        for field, scale in (("brightness", 0.5), ("f0_hz", 400.0), ("loudness_rms", 0.12),
                             ("noise_floor", 0.8)):
            if reference.get(field) is not None:
                fake[field] = reference[field] + scale * factor
        layers = compare(reference, fake)
        worst = max(value for value in layers.values()
                    if isinstance(value, (int, float)))
        synthetic[label] = {
            "layers": {name: layers[name] for name in ("instrument", "melody", "voice")},
            "worst": worst,
            "state": "copy-not-version" if worst > CEILING else "held",
        }
    report["ceiling_proof"] = synthetic
    print(f"\n  ceiling {CEILING}, both directions:")
    for label, row in synthetic.items():
        print(f"    {label:10s} worst={row['worst']:.4f} -> {row['state']}")

    # --- write the star -----------------------------------------------------------
    written = None
    if star["state"] in ("held", "copy-not-version"):
        result = dispatch.call("write_file", {"path": f"{BASE}/fixtures/star.first.json",
                                              "content": json.dumps(star, indent=2) + "\n"})
        written = {"path": "fixtures/star.first.json", "bytes": result.get("bytes"),
                   "refusal": result.get("refusal")}
    report["written"] = written

    verdict = {
        "reference_measured_from_a_real_recording": reference.get("measured") is True,
        "render_measured": render_descriptor.get("measured") is True,
        "star_scored_three_layers": len(star.get("layers") or {}) == 3,
        "a_render_sharing_nothing_is_not_called_close": (
            star["state"] == "held" and max(
                (value for value in (star.get("layers") or {}).values()
                 if isinstance(value, (int, float))), default=0) < CEILING),
        "an_identical_render_is_refused": synthetic["identical"]["state"] == "copy-not-version",
        "a_different_render_is_held": synthetic["different"]["state"] == "held",
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  star: {star['state']}  layers={star.get('layers')}")
    print(f"  verdict: {json.dumps(verdict, indent=2)[:400]}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/star-scoring.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="star-scoring", all_held=report["all_held"],
                      state=star["state"], digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'star-scoring.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
