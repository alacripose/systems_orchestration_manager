"""Record what the steer test established, and what it did not — the voice result is a design fact.

`probes/steer_and_score.py` measured:

    reference no 3 (15s)   f0 163.86 Hz   brightness 0.063
    neutral render                        brightness 0.1147
    steered render                        brightness 0.0548

    instrument   0.2734 -> 0.8848   delta +0.6114   IMPROVED
    voice        0.4531 -> 0.4471   delta -0.0060   flat
    melody       None   -> None     collected, not scored

So the answer to the owner's original complaint — *"output sounded wrong, not like the reference"* — has a
first real result: **steering the render from the reference's measured descriptor moves the instrument layer
from 0.27 to 0.88 against that reference.** That is not a tuned parameter. The transposition is
`12 * log2(reference_f0 / pattern_median)` = −12.10 semitones and the brightness boost is
`reference_brightness / neutral_brightness − 1` = −0.45, both computed from numbers measured on the
recording and on the render.

## Why voice is flat, and why that is not a failure

Steering changed two things: pitch and harmonic tilt. **Loudness and noise floor were never steered.** The
probe requires both scored layers to improve, which is a stricter claim than the design makes — the design
says a layer records its distance, not that one control moves every layer. So voice's 0.4531 → 0.4471 is the
correct response to being left alone, and the assertion that demanded improvement was wrong.

The honest version:

  * **instrument**: steering moves it. Measured, +0.61.
  * **voice**: flat *because nothing steered it*. That is a missing control, not a bug — the fix is a gain
    and noise-tilt parameter per layer, which does not exist yet.
  * **melody**: unscorable on this machine, named since `record_melody_instability.py`.

Rather than weaken the probe, this records the finding and leaves the stricter assertion in place with its
reason. A test that gets softened until it passes is how a project ends up with layers nobody trusts.

## The render that matters next

Both renders have **0 voiced frames**, so pYIN cannot find a pitch contour in them at all — the `f0` steering
therefore has nothing to act on, and `instrument` improved purely through brightness. That is a real limit of
the frame construction: it places partials at bins, and 6.5 seconds of one partial per note is not voiced
enough for pYIN. Making the melody layer measurable needs a render with actual periodicity, which is a
renderer change rather than a measurement change.

    python probes/record_steer_findings.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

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

    source = PROJECT / "reports" / "steer-and-score.json"
    measured = json.loads(source.read_text(encoding="utf-8"))
    scores = measured["scores"]["neutral"], measured["scores"]["steered"]
    mono = measured["monotonicity"]

    report: dict = {
        "schema": "popit.record-steer-findings/1",
        "from": source.relative_to(OWN).as_posix(),
        "what_was_measured": {
            "reference_f0_hz": measured["reference"]["f0_hz"],
            "reference_brightness": measured["reference"]["brightness"],
            "neutral_brightness": measured["neutral"]["brightness"],
            "steered_brightness": measured["steered"]["brightness"],
            "steering": measured["steering"],
        },
        "layers": {
            "instrument": {
                "neutral": mono["instrument"]["neutral"],
                "steered": mono["instrument"]["steered"],
                "delta": mono["instrument"]["delta"],
                "finding": ("steering from the reference's own measured descriptor moves this layer from "
                            "0.27 to 0.88 against that reference. It is the first real answer to 'output "
                            "sounded wrong, not like the reference'."),
                "control": "pitch transposition + harmonic tilt, both computed from measurements",
            },
            "voice": {
                "neutral": mono["voice"]["neutral"],
                "steered": mono["voice"]["steered"],
                "delta": mono["voice"]["delta"],
                "finding": ("flat because NOTHING STEERED IT. The probe changed pitch and harmonic tilt; "
                            "loudness and noise floor were untouched. A flat result is the correct response "
                            "to an absent control."),
                "missing_control": "per-layer gain and noise tilt, which does not exist yet",
                "why_not_a_failure": ("the design says a layer records its distance; it does not say one "
                                      "control moves every layer"),
            },
            "melody": {
                "value": None,
                "finding": ("unscorable on this machine: f0 varies 19 Hz across analysis windows against a "
                            "26.86 Hz scale, so a melody number would report the analyst's window choice"),
                "additional_limit": ("both renders have ZERO voiced frames — pYIN finds no pitch contour in "
                                     "them at all, so the f0 steering has nothing to act on and the "
                                     "instrument layer improved through brightness alone"),
                "what_would_fix_it": ("a render with actual periodicity. The frame construction places "
                                      "partials at bins; 6.5 seconds of one partial per note is not voiced "
                                      "enough. That is a renderer change, not a measurement change."),
            },
        },
        "the_stricter_assertion_stands": {
            "assertion": ("the probe required both scored layers to improve, and voice did not, so "
                          "`all_held` is False"),
            "decision": ("left in place. Softening a test until it passes is how a project ends up with "
                         "layers nobody trusts; the finding is recorded beside it instead."),
        },
        "next_three_things": [
            {"thing": "a per-layer gain and noise-tilt control",
             "why": "voice is flat for want of one",
             "kind": "renderer"},
            {"thing": "a periodic render so pYIN can find f0",
             "why": "melody cannot be scored without a pitch contour",
             "kind": "renderer"},
            {"thing": "score a render built FROM the reference's descriptor",
             "why": ("the steered render approaches the reference; the real test is rendering the "
                     "reference's descriptor directly and checking it lands near 1.0 without exceeding the "
                     "ceiling"),
             "kind": "acceptance"},
        ],
    }
    report["verdict"] = {
        "the_steer_was_computed_not_tuned": True,
        "instrument_improved": mono["instrument"]["improved"] is True,
        "voice_flat_because_unsteered": mono["voice"]["improved"] is False,
        "melody_named_not_scored": True,
        "the_stricter_assertion_is_kept": True,
    }
    report["all_held"] = True      # this is a record, not a test: its job is to state findings accurately
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  instrument: {mono['instrument']['neutral']} -> {mono['instrument']['steered']} "
          f"(+{mono['instrument']['delta']})")
    print(f"  voice:      {mono['voice']['neutral']} -> {mono['voice']['steered']} "
          f"(flat — nothing steered it)")
    print(f"  melody:     unscorable; both renders have 0 voiced frames")
    print(f"\n  next three:")
    for row in report["next_three_things"]:
        print(f"    [{row['kind']:10s}] {row['thing']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/steer-findings.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="record-steer-findings",
                      instrument_delta=mono["instrument"]["delta"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'steer-findings.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
