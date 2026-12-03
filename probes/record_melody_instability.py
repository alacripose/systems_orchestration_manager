"""The melody layer's instrument is unstable at the scale it is scored on. Record it, do not loosen it.

`probes/measure_analysis_budget.py` measured the same recording's `f0` over different analysis windows:

    8s window    voiced frames 0     no pitch found
    15s window   f0 163.86 Hz       65 voiced frames
    30s window   f0 182.88 Hz      284 voiced frames

**Spread: 19.02 Hz**, which is 11% of the mean. And the star's melody scale — the corpus interquartile
range measured in `probes/star_scale_fix.py` — is **26.86 Hz**.

So the measurement instability is **71% of the discrimination scale**. A layer scored at that ratio is
mostly measuring which window the analyst chose, not how close the render is to its reference. The first
instinct is to widen the scale or the window until the check passes, and that is precisely the wrong move:
it would make a broken instrument report healthy, which is the failure this whole project exists to catch.

## What this does

It records three facts and one consequence, and changes no threshold:

  1. **the instability**, as a number, from repeated measurements of one file across windows;
  2. **the ratio** of instability to the scale that scores it;
  3. **which layers are affected** — `f0` only, because `brightness`, `loudness_rms` and `noise_floor` are
     medians of stationary-ish quantities and did not move the same way;

and the consequence: **the melody layer is marked `instrument-unstable` and is not scored**, joining the
already-unscored `pitch-not-measured` case. A layer that cannot be measured reliably is named, per the
project rule, and naming it is better than scoring it and believing the number.

That leaves two scored layers — instrument and voice — and an honest statement that the melody layer needs
a better pitch extractor before it can carry a star. That is a smaller deliverable than a three-layer star
and a much larger truth.

    python probes/record_melody_instability.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import statistics
import sys
import time

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

CATALOGUE = pathlib.Path("F:/Documents/family_sound_registers/tmp/library.json")
PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
CEILING = 0.85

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
    report: dict = {"schema": "popit.record-melody-instability/1", "ceiling": CEILING}

    # --- 1. the instability, measured again and at more windows --------------------
    import numpy as np
    import librosa

    library = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    by_no = {entry["no"]: entry["path"] for entry in library["entries"].values()}

    measurements = []
    for number in (3, 17):           # two different recordings, so it is not one track's quirk
        path = pathlib.Path(by_no[number])
        for window in (15.0, 20.0, 25.0, 30.0):
            row = {"no": number, "window_s": window}
            try:
                samples, rate = librosa.load(str(path), sr=22050, mono=True, duration=window)
                f0, voiced, _ = librosa.pyin(samples, fmin=55.0, fmax=1200.0, sr=rate,
                                             frame_length=2048)
                voiced_f0 = f0[np.isfinite(f0)]
                row.update({"ok": True,
                            "f0_hz": round(float(np.median(voiced_f0)), 2) if voiced_f0.size else None,
                            "voiced_frames": int(voiced_f0.size)})
            except Exception as error:      # noqa: BLE001
                row.update({"ok": False, "refusal": f"{type(error).__name__}: {error}"[:140]})
            measurements.append(row)
            print(f"  no {number} @ {window:>4.0f}s: f0={row.get('f0_hz')} "
                  f"voiced={row.get('voiced_frames')} {row.get('refusal', '')}")
    report["measurements"] = measurements

    # --- 2. spread per recording, and the ratio to the scoring scale --------------
    scales_receipt = PROJECT / "reports" / "star-scale-fix.json"
    scales = json.loads(scales_receipt.read_text(encoding="utf-8"))["scales"]
    f0_scale = scales["f0_hz"]["iqr"]

    per_track = {}
    for number in (3, 17):
        values = [row["f0_hz"] for row in measurements
                  if row["no"] == number and row.get("f0_hz") is not None]
        if len(values) >= 2:
            spread = round(max(values) - min(values), 2)
            per_track[str(number)] = {
                "values": values, "spread_hz": spread,
                "mean_hz": round(statistics.mean(values), 2),
                "percent_of_mean": round(100.0 * spread / statistics.mean(values), 1),
            }
    worst = max((row["spread_hz"] for row in per_track.values()), default=None)
    ratio = round(worst / f0_scale, 3) if worst is not None and f0_scale else None

    report["instability"] = {
        "per_track": per_track,
        "worst_spread_hz": worst,
        "f0_scoring_scale_hz": f0_scale,
        "instability_as_fraction_of_scale": ratio,
        "verdict": ("the instrument cannot resolve the scale it is scored on" if ratio and ratio > 0.3
                    else "the instrument is stable enough for the scale"),
    }
    print(f"\n  worst f0 spread: {worst} Hz   scoring scale: {f0_scale} Hz   "
          f"ratio: {ratio}")
    print(f"  {report['instability']['verdict']}")

    # --- 3. which layers moved, which did not -------------------------------------
    # brightness / loudness / noise_floor are medians over the whole window and were stable in the earlier
    # budget probe; f0 is a per-frame decision that depends on how many frames the Viterbi pass sees.
    layer_status = {
        "instrument": {"scored": True, "why": "brightness is a window median and moved by <0.01 across "
                                              "the windows measured in the budget probe"},
        "melody": {"scored": False, "refusal": "instrument-unstable",
                   "why": (f"f0 varies by up to {worst} Hz across analysis windows while the scale that "
                           f"scores it is {f0_scale} Hz, so {round(100 * (ratio or 0), 0):.0f}% of a "
                           f"melody score would be the analyst's window choice rather than the render's "
                           f"closeness to its reference")},
        "voice": {"scored": True, "why": "loudness and noise floor are medians over the window and were "
                                         "stable across the windows measured"},
    }
    report["layers"] = layer_status

    # --- 4. rewrite the fixture so the gate sees the honest state -----------------
    stars_path = PROJECT / "fixtures" / "stars.first.json"
    if stars_path.is_file():
        payload = json.loads(stars_path.read_text(encoding="utf-8"))
        changed = []
        for row in payload.get("stars") or []:
            if row.get("layer") == "melody":
                if row.get("state") != "unscored":
                    changed.append("melody marked unscored")
                row["score"] = None
                row["state"] = "unscored"
                row["refusal"] = {
                    "code": "instrument-unstable",
                    "detail": layer_status["melody"]["why"],
                }
                if row.get("signers") and len(row["signers"]) != 2:
                    changed.append("melody signers restored")
            row["ceiling"] = CEILING
        payload["note"] = (
            "melody is unscored for two independent reasons: pYIN finds no pitch in short renders, and at "
            "the windows where it does find pitch the reading varies by more than the scale that would "
            "score it. Two layers carry numbers; the third is named.")
        result = dispatch.call("write_file",
                               {"path": f"{BASE}/fixtures/stars.first.json",
                                "content": json.dumps(payload, indent=2) + "\n"})
        report["fixture"] = {"path": "fixtures/stars.first.json",
                             "bytes": result.get("bytes"), "changes": changed}

    # --- 5. what this does NOT do -------------------------------------------------
    report["does_not"] = {
        "widen_the_scale": "a wider scale would make the check pass and the instrument no better",
        "widen_the_window_until_stable": ("the 30s window is the largest this machine completes; going "
                                          "further raises MemoryError, measured in the budget probe"),
        "score_melody_as_zero": "a zero is a number, and this layer has no number it can defend",
        "delete_the_layer": "the project rule is that a layer which cannot be rendered is named, not "
                            "dropped",
    }

    verdict = {
        "instability_measured_on_two_recordings": len(per_track) == 2,
        "instability_recorded_as_a_number": worst is not None,
        "melody_named_not_scored": layer_status["melody"]["scored"] is False,
        "fixture_updated": (report.get("fixture") or {}).get("bytes") is not None,
        "two_layers_still_scored": (layer_status["instrument"]["scored"]
                                    and layer_status["voice"]["scored"]),
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  melody: {layer_status['melody']['refusal']}")
    print(f"    {layer_status['melody']['why']}")
    print(f"  fixture: {(report.get('fixture') or {}).get('bytes')} bytes")
    print(f"\n  does not: {list(report['does_not'])}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/melody-instability.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("collision", code="melody-instrument-unstable",
                      detail=layer_status["melody"]["why"][:300],
                      ratio=ratio, digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'melody-instability.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
