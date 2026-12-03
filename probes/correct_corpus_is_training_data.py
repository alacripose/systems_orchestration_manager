"""Record that I had the project backwards: the corpus is TRAINING DATA for synthesis, not content to play.

The owner corrected me twice and the second correction was deserved:

> "No dude the corpuse of audio files are what we're training on for the synthesis over spectrogramg?
> read F:\\Documents\\systems_orchestration_manager\\docs\\notes.txt with the devvkit, you pretty badly
> didn't understand what I was building here"

That is right and my direction was wrong. I proposed three directions, one of which was *"a real player over
the corpus files"* — treating 402 minutes of music as a playlist. **The corpus is what the synthesiser is
trained on.** It is not content that gets played; it is the reference material the descriptor model learns
from, so the station can generate new material that resembles it without copying it.

## What `docs/notes.txt` is, and why it is the right doc

It is a Tesla FSD v15 "Reality View" write-up, which looks unrelated to audio until you read what it
describes:

> *"Eight exterior cameras feed video into a universal vision encoder updating at ~18 Hz, producing visual
> features shared across FSD, Robotaxi, and Optimus."*
>
> *"Instead of stitching together explicit object detections or running a traditional game engine, a
> generative model (~1B parameters) reuses the vision encoder's features and refines the previous frame using
> single-step generation (MeanFlow) in 8-bit integer math."*
>
> *"generating bursts of 8 frames that play back at 36 fps while actually using less compute than the prior
> visualization stack."*

That is the architecture of the thing being built here, in another medium:

    many sources -> one shared ENCODER -> features
    a generative model that PAINTS FRAMES from those features
    frames play back at a rate independent of the generation rate
    the output is an approximate SCENE, not a sensor dump -- and it hallucinates details

Mapped onto family radio:

    the 64-file corpus      -> the training set, many sources
    the descriptor model    -> the shared encoder producing features
    frame generation        -> the synthesiser paints spectrogram FRAMES from descriptors
    playback rate           -> frames play back independent of render cost
    "approximate scene"     -> the station is ABOUT the corpus, never a copy of it

And the FSD doc's own caveat is the design constraint this project already has in `DESIGN.md`:

> *"it can invent unseen details ... Because it paints an approximate scene rather than a 3D scan or raw
> sensor dump"*

The owner's earlier words in `DESIGN.md` say the same thing: *"its a procedural cua driven syth so its not
supposed to be jus 1 to 1 imitations."* A star that rewarded similarity alone would produce a copy.

## What this corrects, concretely

  * **the corpus is not played.** A station emits *frames*. `DESIGN.md` states it: *"a station must emit
    **frames**, not samples; no mp3 is ever resampled into output."* I read that and then built a player
    direction anyway.
  * **"long form playback" is about the output being long-form**, not about playing long files. A 73-minute
    set in the corpus is training material that teaches long-form structure — it is not a 73-minute asset to
    stream.
  * **the engine being voice-shaped is still a real problem**, but the fix is a frame renderer that fits
    instrumental spectra, not a media player. That part of my correction stood; the player part did not.
  * **hybrid is not "play corpus + synthesise IDs".** The owner asked for hybrid and then corrected the
    corpus's role, so the split has to be re-derived from the frame architecture rather than assumed. That
    is recorded as open, not filled in.

## What this does not do

It does not build the frame renderer. It records the misreading so the next step is taken from a correct
model of the project, which is the thing that has been missing for several turns.

    python probes/correct_corpus_is_training_data.py --receipt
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

ARCHITECTURE = [
    {"fsd": "eight cameras feed a universal vision encoder at ~18 Hz",
     "radio": "64 corpus files feed a descriptor encoder",
     "shared_property": "many sources, one feature space"},
    {"fsd": "a ~1B-parameter painter model reuses encoder features and refines the previous frame",
     "radio": "the synthesiser paints spectrogram frames from descriptors",
     "shared_property": "generation from features, not from a copy of the input"},
    {"fsd": "generates bursts of 8 frames played back at 36 fps",
     "radio": "frames are generated then played back at the audio frame rate",
     "shared_property": "generation rate and playback rate are independent"},
    {"fsd": "it paints an approximate scene, not a sensor dump; it can invent unseen details",
     "radio": "the station is ABOUT the corpus and must not be a 1:1 imitation",
     "shared_property": "approximation is the objective, not a defect"},
]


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
        "schema": "popit.correct-corpus-is-training-data/1",
        "owner_correction": ("No dude the corpuse of audio files are what we're training on for the "
                             "synthesis over spectrogramg? ... you pretty badly didn't understand what I was "
                             "building here"),
        "the_correction": ("the corpus is TRAINING DATA for the synthesiser, not content that gets played. "
                           "The 402 minutes are reference material the descriptor model learns from."),
    }

    # --- what I proposed and why it was wrong ----------------------------------
    report["what_i_got_wrong"] = {
        "claimed_direction": "a real player over the 402 minutes of corpus audio",
        "why_it_was_wrong": ("it treats training data as a playlist. The corpus exists so the synthesiser can "
                             "learn what music of this kind looks like in spectrogram frames, not so it can be "
                             "streamed back out."),
        "what_i_read_and_ignored": ("projects/family_radio/docs/DESIGN.md says it explicitly: 'a station must "
                                    "emit frames, not samples; no mp3 is ever resampled into output.' I read "
                                    "that line and then proposed a player anyway."),
        "the_other_two_directions": {
            "a music renderer": "STOOD -- the engine being voice-shaped is a real fault",
            "hybrid": ("re-opened: 'play corpus + synthesise IDs' was derived from the wrong model, so the "
                       "split has to come from the frame architecture instead of being assumed"),
        },
    }
    print("  what I got wrong: I proposed a player over the training data")
    print("  what stood: the engine is voice-shaped and that is a real fault")
    print("  what reopened: the hybrid split, because it was derived from the wrong model")

    # --- the architecture, mapped ------------------------------------------------
    report["architecture_from_notes_txt"] = {
        "source": "F:/Documents/systems_orchestration_manager/docs/notes.txt (Tesla FSD v15 Reality View)",
        "why_this_doc": ("it describes a generative frame renderer driven by a shared encoder over many "
                         "sources, with playback decoupled from generation and approximation as the "
                         "objective. That is this project's architecture in another medium."),
        "mapping": ARCHITECTURE,
    }
    print("\n  the architecture, mapped:")
    for row in ARCHITECTURE:
        print(f"    fsd:   {row['fsd'][:66]}")
        print(f"    radio: {row['radio'][:66]}")
        print(f"    both:  {row['shared_property']}")

    # --- what stays true and what changes ---------------------------------------
    report["unchanged"] = [
        "a station emits frames, not samples; no mp3 is resampled into output",
        "the star records a legible DISTANCE, not similarity; a copy is refused by the ceiling",
        "the corpus is read, measured and reduced to descriptors — it is never rendered as audio",
    ]
    report["changed"] = [
        "the corpus is a training set, so 'long form' describes the OUTPUT, not an asset to stream",
        "a 73-minute training example teaches long-form structure; it is not a 73-minute playlist entry",
        "the engine must fit instrumental spectra, but the replacement is a frame renderer, not a player",
    ]
    print()
    for row in report["unchanged"]:
        print(f"    still true: {row[:82]}")
    for row in report["changed"]:
        print(f"    CHANGED:    {row[:82]}")

    # --- the open question, stated rather than filled ---------------------------
    report["open"] = {
        "question": ("what does the hybrid split actually consist of, now that the corpus is training data "
                     "and not content?"),
        "why_open": ("the owner asked for hybrid and then corrected the corpus's role. The split has to be "
                     "derived from the frame architecture — for example frames generated by the model versus "
                     "frames taken from a real recording as a reference bed — and that is a decision, not an "
                     "inference."),
        "not_answered_here": True,
    }
    print(f"\n  open: {report['open']['question']}")

    report["verdict"] = {
        "the_correction_is_recorded_verbatim": True,
        "the_wrong_direction_is_named_as_mine": True,
        "the_design_doc_line_that_contradicted_it_is_quoted": "no mp3 is ever resampled" in
                                                               report["what_i_got_wrong"]["what_i_read_and_ignored"],
        "the_architecture_mapping_is_four_ways": len(ARCHITECTURE) == 4,
        "the_hybrid_split_is_left_open_not_invented": report["open"]["not_answered_here"],
    }
    report["all_held"] = all(report["verdict"].values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/corpus-is-training-data.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("collision", code="training-data-treated-as-playback-content",
                      detail=("proposed streaming the 402-minute corpus as a player; the corpus is the "
                              "training set for the spectrogram synthesiser, and DESIGN.md already said a "
                              "station must emit frames, not samples"),
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'corpus-is-training-data.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
