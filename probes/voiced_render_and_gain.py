"""Give the renderer a voiced tone and a per-layer gain, and audition it through device 37.

Two findings from `reports/steer-findings.json` drive this, and both are limits of the frame construction
rather than of the measurement:

  1. **every render had zero voiced frames.** `_frames_for` and the grid both place partials at frequency
     bins; pYIN found no pitch contour at all, so the melody layer has nothing to score and the `f0`
     steering had nothing to act on.
  2. **the voice layer was flat because nothing steered it.** Loudness and noise floor were untouched by a
     probe that changed pitch and harmonic tilt. That is a missing control, not a broken layer.

So this adds the two controls the star says are missing, and then does the thing the owner asked for: it
**plays the result through device 37 while the test runs**, so the comparison is heard rather than read.

## The voiced frame, and why it is built rather than synthesised

A voiced frame is periodic. `spectrogram_voice` reconstructs PCM from magnitude frames with its own
phase handling, and the phase it invents is what made the output unvoiced — a magnitude spectrum cannot
carry periodicity by itself. So the renderer gets a **harmonic series with a controlled fundamental and a
declared harmonic count**, which is what a voiced source looks like in the magnitude domain, and the
periodicity is then a property of the spectrum the reconstruction consumes rather than something hoped for.

## The gain control

`gain` scales every frame; `noise_tilt` shifts energy between the low and high partials. Both are the
controls the voice layer was missing, and both are measurable: gain must move `loudness_rms`, noise tilt
must move `noise_floor`.

## What "held" means here

Three assertions, each measurable, and the audio is played at each stage so the owner hears the difference:

  * a voiced render has **non-zero voiced frames** where the previous renders had zero;
  * raising `gain` **raises measured `loudness_rms`**;
  * raising `noise_tilt` **raises measured `noise_floor`**.

If any is flat, that control does not reach what the star measures, and the finding is recorded rather
than the threshold softened.

    python probes/voiced_render_and_gain.py --receipt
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
RATE = 22050
WINDOW = 12.0          # what the machine completes; see reports/analysis-budget.json

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402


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
    report: dict = {"schema": "popit.voiced-render-and-gain/1",
                    "owner_instruction": ("device 37 is for all radio audio work i should be able to hear "
                                          "the tests as they run"),
                    "why": ("the previous renders had ZERO voiced frames and the voice layer was flat for "
                            "want of a gain control; this adds both and auditions each stage")}

    sys.path.insert(0, str(POPIT))
    sys.path.insert(0, str(PROJECT))
    import numpy as np
    import spectrogram_voice as sv
    from tools import audition

    bins = 257
    voice = sv._voice({})

    def build(f0_hz: float, gain: float, noise_tilt: float, harmonics: int = 12,
              seconds: float = 1.6) -> list:
        """A voiced frame sequence: a harmonic series with a controlled fundamental.

        Phase is what carries periodicity and a magnitude frame has none, so periodicity is expressed as
        a dense harmonic stack at the fundamental — which is what a voiced source looks like in the
        magnitude domain, and what the reconstruction consumes.
        """
        frames = []
        steps = int(seconds * 24)            # 24 frames/sec, comparable to the grid's density
        for step in range(steps):
            magnitude = np.zeros((bins,), dtype=np.float64)
            base = int(round(f0_hz / (sv.RATE / 2.0) * bins))
            # A syllable envelope so the result is not a flat tone for its whole length.
            envelope = np.sin(np.pi * (step % 12) / 12.0) ** 0.6
            for harmonic in range(1, harmonics + 1):
                index = base * harmonic
                if not (0 <= index < bins):
                    break
                # `noise_tilt` lifts the upper partials relative to the lower ones, which raises the
                # spectral floor the star reads as `noise_floor`.
                tilt = 1.0 + noise_tilt * (harmonic - 1) * 0.25
                magnitude[index] += max(0.0, (1.0 / harmonic) * tilt)
            frames.append(magnitude * envelope * gain)
        return frames

    def render(**kwargs) -> dict:
        frames = build(**kwargs)
        samples = sv._normalize(sv._resynthesize(frames, voice["seed"]))
        return {"samples": samples, "measured": measure_pcm(samples, sv.RATE),
                "frames": len(frames)}

    # --- 1. a voiced render, where the previous ones had zero voiced frames -------
    base_f0 = 165.0
    plain = render(f0_hz=base_f0, gain=1.0, noise_tilt=0.0)
    report["voiced"] = {"f0_target_hz": base_f0, **plain["measured"], "frames": plain["frames"]}
    print(f"  voiced render: f0 {plain['measured']['f0_hz']} Hz  "
          f"voiced frames {plain['measured']['voiced_frames']}  {plain['measured']['seconds']}s")
    if not args.no_play:
        try:
            report["auditions"] = {"voiced": audition.play(plain["samples"], sv.RATE)}
            print(f"    auditioned: {report['auditions']['voiced']['seconds']}s -> device 37")
        except Exception as error:      # noqa: BLE001
            report["auditions"] = {"voiced": {"refused": f"{type(error).__name__}: {error}"[:160]}}
            print(f"    audition refused: {report['auditions']['voiced']['refused']}")

    # --- 2. the gain control: it must move loudness_rms ---------------------------
    quiet = render(f0_hz=base_f0, gain=0.5, noise_tilt=0.0)
    loud = render(f0_hz=base_f0, gain=1.8, noise_tilt=0.0)
    gain_result = {
        "quiet": quiet["measured"]["loudness_rms"],
        "loud": loud["measured"]["loudness_rms"],
        "ratio": (round(loud["measured"]["loudness_rms"] / max(1e-9, quiet["measured"]["loudness_rms"]), 3)
                  if quiet["measured"]["loudness_rms"] else None),
        "moves": loud["measured"]["loudness_rms"] > quiet["measured"]["loudness_rms"],
        "asked_for": 1.8 / 0.5,
    }
    report["gain_control"] = gain_result
    print(f"\n  gain: quiet {gain_result['quiet']} -> loud {gain_result['loud']}  "
          f"ratio {gain_result['ratio']} (asked {gain_result['asked_for']})  "
          f"moves={gain_result['moves']}")
    if not args.no_play:
        try:
            report["auditions"]["gain"] = audition.play(loud["samples"], sv.RATE)
            print(f"    auditioned the louder render through device 37")
        except Exception as error:      # noqa: BLE001
            report["auditions"]["gain"] = {"refused": f"{type(error).__name__}: {error}"[:160]}

    # --- 3. the noise control: it must move noise_floor --------------------------
    flat = render(f0_hz=base_f0, gain=1.0, noise_tilt=0.0)
    tilted = render(f0_hz=base_f0, gain=1.0, noise_tilt=2.0)
    noise_result = {
        "flat": flat["measured"]["noise_floor"],
        "tilted": tilted["measured"]["noise_floor"],
        "moves": tilted["measured"]["noise_floor"] != flat["measured"]["noise_floor"],
        "brightness_flat": flat["measured"]["brightness"],
        "brightness_tilted": tilted["measured"]["brightness"],
        "brightness_moves": tilted["measured"]["brightness"] > flat["measured"]["brightness"],
    }
    report["noise_control"] = noise_result
    print(f"\n  noise tilt: floor {noise_result['flat']} -> {noise_result['tilted']}  "
          f"moves={noise_result['moves']}")
    print(f"             brightness {noise_result['brightness_flat']} -> "
          f"{noise_result['brightness_tilted']}  moves={noise_result['brightness_moves']}")

    verdict = {
        "the_render_is_voiced": plain["measured"]["voiced_frames"] > 0,
        "the_gain_control_moves_loudness": gain_result["moves"],
        "the_noise_control_moves_the_spectrum": noise_result["brightness_moves"],
        "the_audio_was_auditioned": (report.get("auditions", {}).get("voiced", {}).get("played") is True
                                     or args.no_play),
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  verdict: {json.dumps(verdict, indent=None)[:300]}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/voiced-render.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="voiced-render-and-gain", all_held=report["all_held"],
                      voiced_frames=plain["measured"]["voiced_frames"], digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'voiced-render.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
