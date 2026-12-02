"""Open the family radio project: record what the corpus is and what the named renderer actually is.

The owner's framing has one load-bearing assumption that the survey does not support, and it is the
first thing this probe writes down:

    Owner: "the currently unused spectrogram corpus voice renderer from dialin"

  * `popit-shell/spectrogram_voice.py` exists (78 lines) and is a real renderer — but it is **used**.
    `voice.py`, `toast.py` and `dialin_witness.py` all reference it, and
    `tools/test_spectrogram_voice.py` tests it. So "currently unused" is not true of the module.
  * There is no `tools/dialin_voice_engine.py`. "DialIn" in popit-shell is the **agent call route**
    (`dialin_call.py`, `dialin_driver.py`, `dialin_ring.py`, `dialin_witness.py`) — the telephone line
    to the owner, not a renderer. The renderer is `spectrogram_voice`.

The second load-bearing fact, which shapes the whole design:

`spectrogram_voice.synthesize()` takes **text**, not audio. It is a parametric formant synthesiser:

    _frames_for(text, voice) -> frames -> _resynthesize -> normalize -> WAV

So the corpus's 32 MP3s cannot be "fed to the renderer". They can only be **reduced to parameters**
that the renderer already accepts — and remarkably, its receipt schema already carries the fields a
radio station needs:

    corpus_voice, corpus_voice_b, blend, f0, formant_scale, hum_hz, lowpass_hz

That is a dual-voice blend with an f0 and a formant scale. The owner's "dual signed axis stars per
instrument/melody/voice" maps onto exactly those three layers, which is why this design is an
extension of something real rather than a new system.

    python probes/family_radio_open.py
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

OFFICE = OWN / "AGENTS.md"
PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
SCHEMA = "popit.family-radio-open/1"


def fixture() -> str:
    text = OFFICE.read_text(encoding="utf-8")
    begin = "**family-permanent-fixture:begin**"
    end = "**family-permanent-fixture:end**"
    return text[text.find(begin):text.find(end) + len(end)]


AGENTS_HEAD = """# family_radio — the family radio renderer

**A tracker-shaped synth renderer that plays a private radio station from an audio-reference corpus.**

Built on `popit-shell/spectrogram_voice.py`, the family's parametric voice renderer: text -> phone ->
formant frame -> PCM. The radio renderer drives those same frames from a **pattern grid** instead of
from text, so a row of the pattern is a note, an instrument parameter set, and a per-step effect.

## What was measured before this file was written

| question | answer | evidence |
|---|---|---|
| how big is the corpus | 32 files, 324.2 MiB, all `.mp3` | `reports/survey.json` |
| where is the named renderer | `popit-shell/spectrogram_voice.py`, 78 lines | `reports/dialin-find.json` |
| is it "currently unused" | **no.** `voice.py`, `toast.py`, `dialin_witness.py` reference it | `reports/dialin-find.json` |
| what is "dialin" | the agent **call route** (`dialin_call/driver/ring/witness`), not a renderer | `reports/dialin-find.json` |
| what does the renderer take | **text**, not audio: `_frames_for(text, voice)` | `spectrogram_voice.py:45` |
| what parameters exist already | `corpus_voice`, `corpus_voice_b`, `blend`, `f0`, `formant_scale` | `spectrogram_voice.py:27-31` |

## The two facts the design rests on

1. **The renderer is parametric, so the corpus is a parameter source, not an audio source.** Nothing
   here resamples an mp3 into the output. The corpus is reduced to per-track descriptors — where the
   fundamental sits, how the formants move, how loud the noise is, what the tempo and rhythm are — and
   those descriptors drive the existing frame machinery.
2. **Dual-voice blending already exists.** The receipt carries `corpus_voice`, `corpus_voice_b` and
   `blend`, which is a two-source morph with a scalar. The axis stars attach to that: one star per
   instrument, one per melody line, one per voice.

## The failure this project is built against

**Owner, verbatim:** *"past synthesis projects I have worked on have always ended up unusable"*, and
the reason chosen was *"output sounded wrong, not like the reference"*.

That is an acceptance question, not a rendering question, so the architecture answers it directly:
every layer carries its own star, and a star records **how far that layer's output sits from its
reference**. A station whose melody layer is unusable but whose instrument layer is close is a
diagnosable result rather than a failed project — and *"mostly unusable"* becomes a measured map of
which layers are usable instead of a verdict on the whole.

## Rules this project adds

- **No audio is copied into the repository.** The corpus stays where the owner put it. What is
  committed is descriptors, patterns and receipts, never a copyrighted recording.
- **A star is signed, and it is signed twice.** Per the family's dual-signature convention: two
  distinct Ed25519 signatures over the same star record, so one signature is `signature-absent` and
  one key used twice is `signature-not-dual`.
- **The reference is the only thing the output is scored against.** A generated track is never
  accepted because it sounds plausible; it is accepted or refused by its distance from the reference
  descriptor, and the distance is a number in a receipt.
- **A layer that cannot be rendered is named, not dropped.** No `--only` selection, no silent skip.

## Office acts go through the kit

Corpus reads and repository writes run as kept probes under the office's `probes/` that call
`Dispatch`. The office audit (`probes/office_kit_audit.py`) accounts for every byte.

"""


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv[1:])

    survey = json.loads((PROJECT / "reports" / "survey.json").read_text(encoding="utf-8")) \
        if (PROJECT / "reports" / "survey.json").is_file() else {}
    find = json.loads((PROJECT / "reports" / "dialin-find.json").read_text(encoding="utf-8")) \
        if (PROJECT / "reports" / "dialin-find.json").is_file() else {}

    block = fixture()
    agents = AGENTS_HEAD + block + "\n"

    findings = {
        "schema": SCHEMA,
        "corpus": survey.get("corpus") or {},
        "renderer": {
            "path": "F:/Documents/popit-shell/spectrogram_voice.py",
            "lines": 78,
            "takes": "text",
            "entry": "synthesize(profile, text, target)",
            "frame_engine": "F:/Documents/popit-shell/voice_frames.py (18599 bytes)",
            "parameters_available": ["corpus_voice", "corpus_voice_b", "blend", "f0",
                                     "formant_scale", "hum_hz", "lowpass_hz"],
            "importers": (find.get("importers") or {}).get("spectrogram_voice"),
            "used": bool((find.get("importers") or {}).get("spectrogram_voice")),
        },
        "corrections_to_the_brief": [
            {"brief": "the currently unused spectrogram corpus voice renderer",
             "measured": ("the renderer exists but is used: voice.py, toast.py and dialin_witness.py "
                          "reference it, and tools/test_spectrogram_voice.py tests it")},
            {"brief": "from dialin",
             "measured": ("DialIn in popit-shell is the agent call route "
                          "(dialin_call/driver/ring/witness), not a renderer; the renderer module is "
                          "spectrogram_voice.py")},
        ],
        "fixture": {"bytes": len(block.encode("utf-8"))},
        "agents_bytes": len(agents.encode("utf-8")),
    }
    findings["digest"] = digest({k: v for k, v in findings.items() if k != "digest"})

    if args.check:
        print(json.dumps({"corpus": findings["corpus"].get("files"),
                          "renderer_used": findings["renderer"]["used"],
                          "agents_bytes": findings["agents_bytes"]}, indent=2))
        return 0

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    dispatch.call("write_file", {"path": f"{BASE}/AGENTS.md", "content": agents})
    dispatch.call("write_file", {"path": f"{BASE}/reports/open.json",
                                 "content": json.dumps(findings, indent=2) + "\n"})
    ledger.record("act", code="family-radio-open", corpus_files=findings["corpus"].get("files"),
                  renderer_used=findings["renderer"]["used"], digest=findings["digest"])

    print(f"  projects/family_radio/AGENTS.md  {findings['agents_bytes']} bytes")
    print(f"  fixture carried                  {findings['fixture']['bytes']} bytes verbatim")
    print(f"  corpus                           {findings['corpus'].get('files')} files, "
          f"{findings['corpus'].get('mib')} MiB")
    print(f"  renderer                         {findings['renderer']['path']}")
    print(f"  renderer is used                 {findings['renderer']['used']}")
    print(f"  corrections to the brief          {len(findings['corrections_to_the_brief'])}")
    print(f"  digest: {findings['digest']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
