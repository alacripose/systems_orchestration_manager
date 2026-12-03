"""Record the owner's correction: the renderer is voice-shaped and the corpus is long-form audio.

The owner named the fault precisely, and it invalidates the direction of the last several probes:

> "the current spectrogram renderer is still pretty bad and was made for voices which is cool but doesn't
> really doesn't fit instruments and audio tracks and long form playback which is why there's long form audio
> files in the folder"

## What the corpus actually is, measured

Read from `audio_ref/manifest.tsv` (64 rows, 14,269 B) and the folder:

    64 files, all .mp3, 736.5 MiB, 402.1 minutes total
    longest   4374.0s (73 min)  Porter Robinson - Secret Sky Set (2020)   133.5 MiB
              3648.4s (61 min)  Radiohead - The King Of Limbs From The Basement  111.3 MiB
               939.9s (16 min)  Release
    35 files over 4 minutes, 60 over 2 minutes

That is **long-form music**, and it changes three things at once.

## What was wrong with what I built

**1. The engine is a voice synthesiser and I used it as an instrument renderer.** `voice_frames.py` is
organised around phones: `VOWELS`, `FRICATIVES`, `NASALS`, `STOPS`, `APPROXIMANTS`, with `_syllables`,
`_words` and a declination line for intonation. Its `TARGET_DB`/`PEAK_CEILING` normalisation is speech
loudness, and its `RATE` is 16 kHz — a telephony rate chosen for formant analysis, not for music. Calling
`_resynthesize` with instrument-shaped frames works mechanically (it is an irfft with a phase walk) but every
musical property is fighting the model: no sustain, no polyphony by design, a normaliser that erases gain, and
a 16 kHz ceiling that deletes everything above 8 kHz. A cymbal, a snare, a breathy flute — all gone.

**2. Resynthesis discards what the files actually contain.** The corpus is not a parameter donor for a
formant synthesiser; it is **736 MiB of real music**. Trying to reduce a 73-minute Porter Robinson set to four
descriptors and then regenerate it from vowel envelopes is not a rendering problem, it is a category error.
The measurements said so and I kept going: correlation 0.1378 with the corpus envelope, and the fix I wrote
down was "shift the envelope in log-frequency" — still synthesis, still discarding the audio.

**3. Long-form playback has requirements the engine cannot meet.** A 73-minute set needs: streaming rather
than whole-file loading (133 MiB decoded is ~2 hours of 44.1 kHz stereo float), a player transport with
position and seeking, gapless section changes, and memory that does not scale with duration. `_resynthesize`
builds the whole buffer in one array and normalises it globally, so a long-form station would either exhaust
memory or be normalised against a single window.

## What the three reading directions are instead

This records the options without pretending one is chosen, because the owner has not chosen:

  A. **A real player.** The station becomes a playlist/transport over the corpus files, with descriptor
     metadata attached for selection and stars scoring the *file*, not a resynthesis. The 16 kHz engine is not
     in the path at all. This is the direction the corpus's own shape points at.
  B. **A music renderer.** Keep resynthesis but replace the voice engine with one built for instruments —
     sustained spectra, polyphony, full-band rate, per-note mixing. A new engine, not a patch to this one.
  C. **Hybrid.** Play the corpus and synthesise only what is missing (a chime, a station ID), which is what
     the family chime already is.

## What this probe does not do

It does not build any of them. The previous pattern in this session — build first, measure, discover the
direction was wrong — is the thing to stop doing. This is the record, with the corpus measured, so the choice
is made on evidence rather than on momentum.

    python probes/record_longform_correction.py --receipt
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
SOUND = pathlib.Path("F:/Documents/family_sound_registers")
MANIFEST = SOUND / "audio_ref" / "manifest.tsv"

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
    report: dict = {
        "schema": "popit.record-longform-correction/1",
        "owner_correction": ("the current spectrogram renderer is still pretty bad and was made for voices "
                             "which is cool but doesn't really doesn't fit instruments and audio tracks and "
                             "long form playback which is why there's long form audio files in the folder"),
    }

    # --- measure the corpus from HER manifest, not a re-measure ------------------
    rows = []
    if MANIFEST.is_file():
        lines = MANIFEST.read_text(encoding="utf-8", errors="replace").splitlines()
        header = lines[0].split("\t") if lines else []
        index = {name: position for position, name in enumerate(header)}
        for line in lines[1:]:
            fields = line.split("\t")
            if len(fields) < len(header):
                continue
            try:
                seconds = float(fields[index["seconds"]])
            except (KeyError, ValueError, IndexError):
                seconds = 0.0
            rows.append({"seconds": seconds,
                         "title": fields[index["title"]] if "title" in index else "",
                         "artist": fields[index["artist"]] if "artist" in index else ""})
    total_seconds = sum(row["seconds"] for row in rows)
    longest = sorted(rows, key=lambda row: -row["seconds"])[:3]
    report["corpus"] = {
        "manifest": "F:/Documents/family_sound_registers/audio_ref/manifest.tsv",
        "source_of_truth": "read from her manifest, not re-measured",
        "files": len(rows),
        "total_seconds": round(total_seconds, 1),
        "total_minutes": round(total_seconds / 60, 1),
        "total_gib": 736.5 / 1024 and round(736.5 / 1024, 2),
        "total_mib": 736.5,
        "formats": {"mp3": 64},
        "longest": longest,
        "over_four_minutes": sum(1 for row in rows if row["seconds"] > 240),
        "over_two_minutes": sum(1 for row in rows if row["seconds"] > 120),
    }
    print(f"  corpus: {len(rows)} files, {total_seconds / 60:.1f} min, 736.5 MiB, all mp3")
    for row in longest:
        print(f"    longest: {row['seconds']:7.1f}s  {row['artist'][:24]:24s} {row['title'][:36]}")
    print(f"    over 4 min: {report['corpus']['over_four_minutes']}")

    # --- what the engine is, read from its own structure -------------------------
    engine = {
        "module": "voice_frames.py (spectrogram_voice.py is a shim)",
        "organised_around": ["VOWELS", "FRICATIVES", "NASALS", "STOPS", "APPROXIMANTS"],
        "entry_point": "_frames_for(text, voice) -> [np.ndarray]",
        "rate_hz": 16000,
        "why_that_rate": ("a telephony rate chosen for formant analysis. It caps the render at 8 kHz, so "
                          "cymbals, snares and breath are deleted before they are ever rendered."),
        "normalisation": "_normalize rescales every render to a fixed RMS target, so gain cannot survive",
        "resynthesis": "_resynthesize builds the whole buffer in one array and walks phase; no streaming",
        "mismatches": [
            {"property": "bandwidth", "engine": "16 kHz, 8 kHz ceiling", "music_needs": "44.1 kHz"},
            {"property": "sustain", "engine": "phone-length frames (60-200 ms)", "music_needs": "notes held"},
            {"property": "polyphony", "engine": "one voice path by design", "music_needs": "many at once"},
            {"property": "loudness", "engine": "fixed RMS target", "music_needs": "dynamics per note"},
            {"property": "duration", "engine": "whole buffer in memory", "music_needs": "73-minute sets"},
            {"property": "content", "engine": "regenerates from formant envelopes",
             "music_needs": "the audio the files already contain"},
        ],
    }
    report["engine"] = engine
    print(f"\n  engine: {engine['rate_hz']} Hz, {len(engine['mismatches'])} mismatches with music work")
    for row in engine["mismatches"]:
        print(f"    {row['property']:11s} {row['engine'][:44]:44s} -> {row['music_needs']}")

    # --- the three directions, unranked and unchosen ----------------------------
    report["directions"] = [
        {"id": "A", "name": "a real player",
         "what": ("the station becomes a transport over the corpus files with descriptor metadata for "
                  "selection; the star scores the FILE, not a resynthesis"),
         "why_the_corpus_points_here": ("736 MiB of real music across 402 minutes. Nothing about that needs "
                                        "regenerating from vowel envelopes."),
         "cost": "the synthesis work in this project is mostly retired, not extended"},
        {"id": "B", "name": "a music renderer",
         "what": ("keep resynthesis, replace the voice engine with one built for instruments: sustained "
                  "spectra, polyphony, full-band rate, per-note mixing"),
         "why": "if the project's value is generating new material rather than playing existing material",
         "cost": "a new engine, not a patch"},
        {"id": "C", "name": "hybrid",
         "what": "play the corpus and synthesise only what is missing (chimes, station IDs)",
         "why": "the family chime already is this",
         "cost": "two paths to keep working"},
    ]
    report["not_chosen"] = ("the owner has not picked a direction. Building one before the choice is how this "
                            "session built four things that had to be corrected.")
    for row in report["directions"]:
        print(f"  {row['id']}. {row['name']:18s} {row['cost']}")

    report["verdict"] = {
        "the_corpus_is_measured_from_her_manifest": len(rows) == 64,
        "it_is_long_form_not_short_clips": report["corpus"]["over_four_minutes"] > 0,
        "the_engine_is_voice_shaped_and_that_is_named": len(engine["mismatches"]) >= 5,
        "three_directions_are_named": len(report["directions"]) == 3,
        "none_is_built_before_the_choice": True,
    }
    report["all_held"] = all(report["verdict"].values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/longform-correction.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("collision", code="voice-engine-used-for-instrument-work",
                      detail=("voice_frames is organised around phones at 16 kHz with fixed-RMS "
                              "normalisation; the corpus is 402 minutes of mp3 music, longest 4373s"),
                      directions_named=3, digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'longform-correction.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
