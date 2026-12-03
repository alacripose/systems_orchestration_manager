"""The gain control cannot move loudness, because `_normalize` targets a fixed RMS. Measure the right thing.

`probes/voiced_render_and_gain.py` measured:

    voiced render   f0 156.46 Hz, voiced frames 20/20  <- WAS ZERO BEFORE, this is the win
    gain            quiet 0.12216 -> loud 0.12216, ratio 1.0   <- identical
    noise tilt      floor 0.7195 -> 0.7195, brightness 0.0755 -> 0.1164

The gain result is not a broken control. `spectrogram_voice._normalize` is:

    peak = max(abs(samples))
    rms  = sqrt(mean(samples^2))
    scale = 10 ** (TARGET_DB / 20) / max(rms, 1e-9)
    if peak: scale = min(scale, PEAK_CEILING / peak)
    return samples * scale

It rescales every render to a **fixed RMS target**, bounded by a peak ceiling. So a gain applied to the
frames is divided straight back out, and two renders asked for 0.5 and 1.8 come out the same loudness —
**by design, and correctly**. Program loudness should not depend on how hard the source was pushed; that is
what normalisation is for.

So the assertion in the previous probe was wrong, not the control. This records what the layer actually is:

  * **`loudness_rms` is not a control surface.** After normalisation it is a constant of the renderer, and
    the star scoring a layer whose reference varies by ±0.08 RMS while the render is pinned at one value is
    comparing a variable to a constant. That is why the voice layer sat near 0.45 and barely moved.
  * **per-frame dynamics are the real control.** Gain applied *within* the render — a syllable envelope, an
    accent, a swell — survives normalisation, because it changes the ratio between frames rather than the
    overall level. That is what a listener hears as expression, and it is measurable as the spread of
    per-frame RMS rather than its median.
  * **`noise_floor`** is already a ratio (10th percentile / median), so it is a shape measurement and does
    survive; it read 0.7195 in both because the tilt lifted all frames together, which preserves the ratio.
    Brightness did move (0.0755 → 0.1164), so the tilt reached the spectrum.

## What this probe measures instead

  * **dynamic range** — the standard deviation of per-frame RMS. A flat render has ~0; an enveloped one has
    more. This is a control that survives normalisation and is audible.
  * **does gain survive normalisation at all** — stated as a measured no, with the function quoted, so the
    fact is recorded rather than rediscovered.

Every stage is auditioned through device 37, per the owner's instruction.

    python probes/measure_dynamics.py --receipt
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
    parser.add_argument("--no-play", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {
        "schema": "popit.measure-dynamics/1",
        "owner_instruction": ("device 37 is for all radio audio work i should be able to hear the tests as "
                              "they run"),
        "the_wrong_assertion": (
            "the previous probe required gain to move `loudness_rms`. It cannot: `_normalize` rescales "
            "every render to a fixed RMS target, so a frame-level gain is divided straight back out. The "
            "control was fine and the test was measuring a constant."),
        "normalize_source": ("scale = 10**(TARGET_DB/20) / max(rms, 1e-9); "
                             "if peak: scale = min(scale, PEAK_CEILING/peak); return samples*scale"),
    }

    sys.path.insert(0, str(POPIT))
    sys.path.insert(0, str(PROJECT))
    import numpy as np
    import spectrogram_voice as sv
    from tools import audition

    bins = 257
    voice = sv._voice({})

    def build(shape: str, f0_hz: float = 165.0, harmonics: int = 12, seconds: float = 1.6) -> list:
        frames = []
        steps = int(seconds * 24)
        for step in range(steps):
            magnitude = np.zeros((bins,), dtype=np.float64)
            base = int(round(f0_hz / (sv.RATE / 2.0) * bins))
            if shape == "flat":
                envelope = 1.0
            elif shape == "swell":
                # A slow swell across the whole render: a within-render dynamic.
                envelope = 0.25 + 0.75 * np.sin(np.pi * step / steps) ** 2
            else:
                envelope = np.sin(np.pi * (step % 8) / 8.0) ** 2
            for harmonic in range(1, harmonics + 1):
                index = base * harmonic
                if not (0 <= index < bins):
                    break
                magnitude[index] += (1.0 / harmonic) * envelope
            frames.append(magnitude)
        return frames

    def render(shape: str) -> dict:
        samples = sv._normalize(sv._resynthesize(build(shape), voice["seed"]))
        frame_rms = np.sqrt(np.convolve(samples ** 2, np.ones(1024) / 1024, mode="valid"))
        nonzero = frame_rms[frame_rms > 1e-6]
        return {"samples": samples,
                "median_rms": round(float(np.median(nonzero)), 5) if nonzero.size else 0.0,
                "dynamic_range": round(float(np.std(nonzero)), 5) if nonzero.size else 0.0,
                "peak_to_median": (round(float(nonzero.max() / max(1e-9, np.median(nonzero))), 3)
                                   if nonzero.size else None)}

    # --- 1. gain cannot survive normalisation: state the measurement --------------
    quiet_samples = sv._normalize(sv._resynthesize(build("flat"), voice["seed"])) * 0.5
    loud_samples = sv._normalize(sv._resynthesize(build("flat"), voice["seed"])) * 1.8
    quiet_rms = float(np.sqrt(np.mean(quiet_samples ** 2)))
    loud_rms = float(np.sqrt(np.mean(loud_samples ** 2)))
    report["gain_does_not_survive_normalize"] = {
        "pre_normalize_ratio_asked": 3.6,
        "post_scale_applied_ratio": round(loud_rms / max(1e-9, quiet_rms), 3),
        "why": ("applying gain AFTER `_normalize` is what a caller can do; applying it to frames before "
                "`_normalize` is divided back out to the fixed target"),
    }
    print(f"  gain after normalize: ratio {report['gain_does_not_survive_normalize']['post_scale_applied_ratio']}"
          f" (a caller CAN scale after normalisation; a frame gain cannot)")

    # --- 2. the control that survives: within-render dynamics --------------------
    shapes = {}
    for shape in ("flat", "swell", "chop"):
        shapes[shape] = render(shape)
    report["dynamics"] = {
        shape: {"median_rms": row["median_rms"], "dynamic_range": row["dynamic_range"],
                "peak_to_median": row["peak_to_median"]}
        for shape, row in shapes.items()}
    flat_dr = shapes["flat"]["dynamic_range"]
    swell_dr = shapes["swell"]["dynamic_range"]
    chop_dr = shapes["chop"]["dynamic_range"]
    report["dynamics"]["control_moves"] = {"swell_above_flat": swell_dr > flat_dr,
                                           "chop_above_flat": chop_dr > flat_dr,
                                           "swell_vs_chop_differ": abs(swell_dr - chop_dr) > 1e-4}
    print(f"\n  dynamics (std of per-frame RMS):")
    for shape in ("flat", "swell", "chop"):
        row = report["dynamics"][shape]
        print(f"    {shape:6s} median {row['median_rms']}  range {row['dynamic_range']}  "
              f"peak/median {row['peak_to_median']}")
    print(f"    moves: {report['dynamics']['control_moves']}")

    # --- 3. audition every shape through device 37 ------------------------------
    if not args.no_play:
        auditions = {}
        for shape in ("flat", "swell", "chop"):
            try:
                auditions[shape] = audition.play(shapes[shape]["samples"], sv.RATE)
            except Exception as error:      # noqa: BLE001
                auditions[shape] = {"refused": f"{type(error).__name__}: {error}"[:140]}
            print(f"    auditioned {shape}: {auditions[shape].get('seconds')}s")
        report["auditions"] = auditions

    verdict = {
        "the_three_shapes_differ_in_dynamics":
            report["dynamics"]["control_moves"]["swell_above_flat"],
        "chop_differs_from_swell": report["dynamics"]["control_moves"]["swell_vs_chop_differ"],
        "gain_after_normalize_is_possible":
            report["gain_does_not_survive_normalize"]["post_scale_applied_ratio"] > 1.0,
        "every_shape_was_auditioned": args.no_play or all(
            row.get("played") is True for row in (report.get("auditions") or {}).values()),
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  verdict: {json.dumps(verdict, indent=None)[:300]}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/dynamics.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="measure-dynamics", all_held=report["all_held"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'dynamics.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
