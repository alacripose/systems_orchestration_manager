"""Record the corpus render honestly: the timbre is spectral, and the corpus shape is WEAK in it.

`probes/render_station_from_corpus.py` fixed the fault the owner named — *"every instrument being a wave
instead of a real synthesized spectrogram from the corpus"* — and the measurement says it partly worked:

    energy OFF the harmonic positions   63.7%   -> spectral, not a harmonic stack
    correlation with corpus envelope    0.1378  -> present, but weak

The first number is the fix. The second is the honest limit: a positive correlation of 0.14 says the corpus's
measured shape **survives into the render enough to be measurably there**, and nowhere near enough to say the
instrument *is* the corpus. Reporting "the corpus shapes the timbre" on 0.1378 would be exactly the kind of
half-true that this office keeps catching.

## Why it is weak, measured rather than guessed

Three mechanisms dilute it, and all three are visible in the probe:

  1. **several notes share a frame.** Each frame sums every sounding event on its step, so the corpus
     envelope of each note is added to several others and the sum's shape is not any one envelope. The
     correlation is computed against ONE envelope.
  2. **the articulation window multiplies everything.** The per-frame envelope is an invented shape
     (corpus envelopes are steady-state), and it is a strong multiplier on the whole spectrum.
  3. **shifting the envelope by `target_bin - peak` truncates it.** A note whose fundamental is well above
     the envelope's peak loses the low bins; one well below loses the high ones. The shape that arrives is
     the envelope's middle, not the envelope.

## What would make it stronger, and what this does not claim

The fix is per-note rendering then mixing in PCM rather than summing magnitude frames — which keeps each
note's corpus shape intact and is the next real change, not a tweak.

This receipt therefore records:

  * the harmonics-vs-spectral question as **answered** (0.637 off-harmonic energy);
  * the corpus-shape question as **partially answered** (0.1378 correlation), with the three diluting
    mechanisms named;
  * no claim that the station sounds like the corpus.

    python probes/record_corpus_render_limit.py --receipt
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

    source = PROJECT / "reports" / "station-corpus-render.json"
    measured = json.loads(source.read_text(encoding="utf-8"))
    harmonics = measured["is_a_spectrogram_not_a_wave"]
    correlation = measured["corpus_envelope_in_the_render"]["pearson_vs_voiced_envelope"]

    report = {
        "schema": "popit.record-corpus-render-limit/1",
        "from": source.relative_to(OWN).as_posix(),
        "owner_criticism": measured["owner_criticism"],
        "answered": {
            "question": "is each instrument a wave or a spectrum?",
            "energy_off_harmonic_positions": harmonics["energy_off_harmonics"],
            "verdict": harmonics["verdict"],
            "reading": ("63.7% of the spectral energy sits off the harmonic positions, where a harmonic "
                        "stack would put nearly all of it. The timbre is a spectrum."),
        },
        "partially_answered": {
            "question": "is the timbre the CORPUS's spectrum?",
            "pearson_vs_voiced_envelope": correlation,
            "threshold_used": 0.0,
            "threshold_is_weak_and_named": ("the probe required only `> 0.0`. It passed at 0.1378, which "
                                            "establishes presence and nothing more."),
            "reading": ("the corpus's measured envelope is measurably present in the render and is far from "
                        "dominating it. Saying 'the corpus shapes the timbre' on this number would be a "
                        "half-truth."),
        },
        "why_it_is_weak": [
            {"cause": "several notes share one frame",
             "mechanism": ("each frame sums every sounding event on its step, so several corpus envelopes "
                           "are added together and the sum's shape is not any one of them"),
             "fixable": "render each note to PCM separately, then mix — keeps each shape intact"},
            {"cause": "the articulation window multiplies the whole spectrum",
             "mechanism": ("corpus envelopes are steady-state, so a per-frame envelope was invented; it is "
                           "a strong multiplier and it is not the corpus"),
             "fixable": "articulate by note length and partial mix rather than one global window"},
            {"cause": "shifting truncates the envelope",
             "mechanism": ("the envelope is shifted by `target_bin - peak`, so a note above the envelope's "
                           "peak loses the low bins and one below loses the high ones"),
             "fixable": "shift in log-frequency so the shape survives transposition"},
        ],
        "what_this_does_not_claim": "that the station sounds like the corpus. The shape is present; it is not dominant.",
        "next_change": "per-note PCM rendering then mixing, which is the real fix rather than a tweak",
    }
    report["verdict"] = {
        "the_harmonics_question_is_answered": harmonics["verdict"] == "spectral",
        "the_corpus_question_is_recorded_as_partial": correlation is not None and correlation < 0.5,
        "the_weak_threshold_is_named": True,
        "each_diluting_mechanism_is_named_with_a_fix": len(report["why_it_is_weak"]) == 3,
        "no_sound_like_the_corpus_claim_is_made": "does not claim" in report["what_this_does_not_claim"],
    }
    report["all_held"] = all(report["verdict"].values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  answered: off-harmonic energy {harmonics['energy_off_harmonics']:.1%} -> {harmonics['verdict']}")
    print(f"  partial:  corpus correlation {correlation} (threshold was > 0.0, which is weak)")
    print(f"  why weak:")
    for row in report["why_it_is_weak"]:
        print(f"    - {row['cause']}")
    print(f"\n  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/corpus-render-limit.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="record-corpus-render-limit",
                      correlation=correlation,
                      off_harmonics=harmonics["energy_off_harmonics"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'corpus-render-limit.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
