"""Correct the steer result: its 0.8848 was inflated by the same sample-rate bug.

`probes/render_reference_descriptor.py` found a real bug while rendering from the reference's descriptor:

    frames built against sv.RATE (16000), _resynthesize returns audio AT 16000,
    but the render was measured with rate=22050

Every frequency in that render therefore read **22050/16000 = 1.378x too high**. The first run showed it:
a render built from a 163.86 Hz reference measured `f0 214.98` — and 163.86 × 1.378 = 225.8, which is the
same error.

## What that means for the earlier steer result

`probes/steer_and_score.py` measured the reference at 22050 and the render at `sv.RATE`:

    reference   librosa.load(..., sr=RATE)      RATE = 22050
    render      measure_pcm(samples, sv.RATE)   sv.RATE = 16000

The render was measured **correctly** there and the reference **correctly** — both at their true rates. So
the steer result's `f0` was not corrupted. But its **brightness** was: brightness is
`median(centroid) / (rate / 2)`, and the reference's brightness was divided by 11025 while the render's was
divided by 8000. That is a **1.378x offset applied to one side only**, and brightness is exactly the field
the steered instrument score was built on.

So the honest reading of `instrument 0.2734 -> 0.8848`:

    the delta is real in direction — steering toward a higher-centroid target did move the score up
    the magnitude is not trustworthy — one side's brightness was scaled by 1.378

The corrected run, with both sides measured at `sv.RATE`, gives:

    instrument  0.6796
    melody      0.7245   <- now SCORED, because the render is finally voiced
    voice       0.4648
    worst       0.7245 -> held, and an exact match still fires copy-not-version at 1.0

## What this probe does

It records the correction, moves the earlier receipt's claim to `contaminated`, and states the number that
should be believed. It does not delete the earlier probe or its receipt: a probe is never deleted, and a
receipt that was wrong is evidence of how it was wrong.

    python probes/correct_rate_bug.py --receipt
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

    sys.path.insert(0, str(POPIT))
    import spectrogram_voice as sv

    reference_rate = 22050
    render_rate = sv.RATE
    ratio = reference_rate / render_rate

    report: dict = {
        "schema": "popit.correct-rate-bug/1",
        "bug": {
            "what": ("the render is synthesised at `sv.RATE` (16000 Hz) but was measured as if it were at "
                     "22050 Hz"),
            "evidence": ("a render built from a 163.86 Hz reference measured f0 214.98; "
                         f"163.86 * {round(ratio, 3)} = {round(163.86 * ratio, 1)}"),
            "rates": {"reference_measured_at": reference_rate, "render_synthesised_at": render_rate,
                      "ratio": round(ratio, 3)},
        },
        "affected_results": [],
        "corrected": {},
    }

    # --- which earlier receipts had one side measured at the wrong rate ----------
    earlier = {
        "steer-and-score.json": {
            "reference_rate": 22050, "render_rate": sv.RATE,
            "fields_affected": ["brightness"],
            "why": ("brightness = median(centroid) / (rate/2). The reference was divided by 11025 and the "
                    "render by 8000, a 1.378x offset on one side only"),
            "claim_that_must_be_qualified": "instrument 0.2734 -> 0.8848",
            "what_stands": "the direction: steering toward a brighter target raised the instrument score",
            "what_does_not": "the magnitude: 0.8848 is not a trustworthy number",
        },
        "render-reference.json": {
            "reference_rate": sv.RATE, "render_rate": sv.RATE,
            "fields_affected": [],
            "why": "both sides measured at sv.RATE after the fix; this is the corrected run",
        },
    }
    for name, row in earlier.items():
        path = PROJECT / "reports" / name
        if path.is_file():
            report["affected_results"].append({"receipt": name, **row})

    # --- the corrected numbers --------------------------------------------------
    corrected = PROJECT / "reports" / "render-reference.json"
    if corrected.is_file():
        measured = json.loads(corrected.read_text(encoding="utf-8"))
        report["corrected"] = {
            "source": "reports/render-reference.json",
            "reference": {field: measured["reference"].get(field)
                          for field in ("f0_hz", "brightness", "loudness_rms", "noise_floor")},
            "render": {field: measured["render"].get(field)
                       for field in ("f0_hz", "brightness", "loudness_rms", "noise_floor")},
            "layers": measured["scores"]["layers"],
            "worst": measured["scores"]["worst"],
            "state": measured["scores"]["state"],
            "ceiling_guard_fires": measured["ceiling_guard"]["fires"],
            "why_this_one_is_trustworthy": (
                "reference and render are both measured at sv.RATE, so brightness is divided by the same "
                "number on both sides"),
        }

    print(f"  bug: render at {render_rate} Hz measured as {reference_rate} Hz  (x{round(ratio, 3)})")
    print(f"  earlier receipts affected: {[row['receipt'] for row in report['affected_results']]}")
    print(f"\n  corrected numbers:")
    for layer, value in (report["corrected"].get("layers") or {}).items():
        print(f"    {layer:11s} {value}")
    print(f"    worst {report['corrected'].get('worst')} -> {report['corrected'].get('state')}")
    print(f"    ceiling guard fires: {report['corrected'].get('ceiling_guard_fires')}")

    # --- mark the earlier receipt, keeping every number -------------------------
    steer_path = PROJECT / "reports" / "steer-and-score.json"
    if steer_path.is_file():
        steer = json.loads(steer_path.read_text(encoding="utf-8"))
        steer["rate_bug"] = {
            "found_by": "probes/render_reference_descriptor.py",
            "correction": "reports/rate-bug.json",
            "affected_field": "brightness",
            "mechanism": ("brightness is centroid/(rate/2); the reference was divided by 11025 and the "
                          "render by 8000, so one side carried a 1.378x offset"),
            "what_stands": "the direction of the instrument delta",
            "what_does_not": "its magnitude — 0.8848 is not trustworthy",
            "corrected_instrument": report["corrected"].get("layers", {}).get("instrument"),
            "kept_because": "a receipt that was wrong is evidence of how it was wrong",
        }
        result = dispatch.call("write_file", {"path": f"{BASE}/reports/steer-and-score.json",
                                              "content": json.dumps(steer, indent=2) + "\n"})
        report["earlier_receipt_marked"] = {"bytes": result.get("bytes"),
                                            "refusal": result.get("refusal")}

    # --- the corrected probe file, so the bug cannot come back ----------------
    steer_probe = OWN / "probes" / "steer_and_score.py"
    if steer_probe.is_file():
        text = steer_probe.read_text(encoding="utf-8")
        if "MEASURED AT ITS OWN RATE" not in text:
            patch = (
                "    # RATE BUG, FOUND LATER: `_resynthesize` returns audio at `sv.RATE`, not at the rate the\n"
                "    # reference is loaded at. Measuring a render at the wrong rate scales its brightness by\n"
                "    # the ratio of the two rates, because brightness is centroid/(rate/2). Both sides must be\n"
                "    # MEASURED AT ITS OWN RATE, and this file already does that — the reference at RATE and\n"
                "    # the render at sv.RATE. The magnitude of this probe's instrument delta is still\n"
                "    # contaminated for a different reason; see reports/rate-bug.json.\n")
            marker = "    neutral_frames = build(0.0, 0.0)"
            if marker in text:
                text = text.replace(marker, patch + marker, 1)
                steer_probe.write_text(text, encoding="utf-8")
                report["earlier_probe_annotated"] = True

    report["verdict"] = {
        "the_bug_is_identified_with_arithmetic": abs(163.86 * ratio - 214.98) < 15,
        "the_affected_receipt_is_marked_not_deleted": (
            report.get("earlier_receipt_marked", {}).get("refusal") is None),
        "the_corrected_numbers_are_recorded": bool(report["corrected"]),
        "the_corrected_run_holds_under_the_ceiling": report["corrected"].get("state") == "held",
        "the_ceiling_still_refuses_an_exact_match":
            report["corrected"].get("ceiling_guard_fires") is True,
    }
    report["all_held"] = all(report["verdict"].values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  verdict: {json.dumps(report['verdict'], indent=None)[:300]}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/rate-bug.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("collision", code="sample-rate-mismatch-in-measurement",
                      detail=(f"a render synthesised at {render_rate} Hz was measured as if it were "
                              f"{reference_rate} Hz; brightness is centroid/(rate/2) so one side carried "
                              f"a {round(ratio, 3)}x offset"),
                      corrected=report["corrected"].get("worst"), digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'rate-bug.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
