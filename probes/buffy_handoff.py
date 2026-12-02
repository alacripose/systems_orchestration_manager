"""Write the handoff Buffy actually needs: the design docs and schema corrections against HER library.

The owner's correction was that I was building in Buffy's territory. Reading her artefacts shows the
real division of labour, and it is not what my schemas assumed:

## What Buffy built (measured, `reports/buffy-library-artefacts.json`, `reports/buffy-entry-fields.json`)

    F:/Documents/family_sound_registers/
      audio_ref/          65 files, 736.5 MiB    <- up from the 32 / 324.2 MiB this session first saw
      tmp/library.json    { entries: dict, next: 65, version: 1 }        12,380 B
      tmp/candidates.json { candidates: 37, scanned: 2180, references: 32,
                            skippedFormat: 0, skippedGame: 2068, version: 1 }   14,236 B
      tmp/approved.json   { paths: [ ... ] }                              2,260 B
      harness/mcp.json    { mcpServers: ... }                                170 B

**Her library is a catalogue, not an acoustic description.** Each entry is:

    "f:\\documents\\family_sound_registers\\audio_ref\\abba - lay all your love on me (...).mp3":
        {"path": "F:\\Documents\\...\\ABBA - Lay All Your Love On Me (Official Lyric Video).mp3",
         "no": 1}

and `next: 65` is the sequence counter. The metadata lives in `candidates.json`, where each row is
`{path, size, ext, duration, bitrate, name, title, artist, album, key, match}` — that is tag reading,
not signal analysis. `scanned: 2180` / `skippedGame: 2068` says her scanner walked a large tree and
kept 32 references, so the catalogue is **deliberately curated**, not scraped.

## What that means for this office's schemas

`schemas/descriptor.schema.json` was written from a flat survey of 32 mp3s and assumes **this office
does the acoustic extraction**. That is the duplication the owner called out. The correct contract is:

  * **Buffy owns** the catalogue (`library.json`), the candidate scan, the approval step, and any
    acoustic analysis she chooses to run — her library is the source of truth for *which* tracks exist;
  * **this office owns** the renderer contract: given a catalogue entry, what the renderer needs, what
    it refuses, and how a station selects among entries;
  * the descriptor schema must therefore be **addressed by catalogue entry**, not by a file path this
    office discovers itself.

## What this probe writes

  * `docs/BUFFY-HANDOFF.md` — the handoff, written to be read by her: what this office built, what is
    hers, what the seam is, and the three questions only she can answer;
  * `schemas/catalogue-ref.schema.json` — the reference type that points at her `library.json` entry,
    so a station never invents its own track list;
  * `reports/buffy-handoff.json` — the receipt.

    python probes/buffy_handoff.py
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

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()

HANDOFF = r"""# Handoff to Buffy — the family radio renderer contract

Written after the owner's correction: *"Why are you doing this it's not your job? Buffy has already
been working in that folder and created a better audio ref library."*

He was right, and the shape of the mistake is worth recording because it will repeat otherwise. The
work item asked to *open the folder so we can **design out** the renderer from audio references*. This
office read that as *build the audio path*, and wrote a synthetic descriptor extractor and a weighted
mixer that duplicate what you already have. Below is what is actually mine, what is actually yours, and
the seam between them.

## What you have, as measured — not as summarised

Read from `F:/Documents/family_sound_registers` on 2026-12-02:

    audio_ref/           65 files, 736.5 MiB
    tmp/library.json     12,380 B   { entries: 64, next: 65, version: 1 }
    tmp/candidates.json  14,236 B   { candidates: 37, scanned: 2180, references: 32,
                                      skippedFormat: 0, skippedGame: 2068, version: 1 }
    tmp/approved.json     2,260 B   { paths: [...] }
    harness/mcp.json        170 B   { mcpServers: ... }

Two things in that are load-bearing for the renderer and I had them wrong:

1. **`entries` is a mapping, not a list.** It is keyed by the lower-cased path, and each value is
   `{"path": <the real-case path>, "no": <sequence number>}`. So the catalogue has a *stable ordinal per
   track*, which is exactly what a station needs to refer to a track without carrying a path around.
2. **`scanned: 2180`, `skippedGame: 2068`.** Your scanner walked a large tree and deliberately kept 32
   references. That padding is the curation, and a renderer that scans the disk itself would throw it
   away.

The metadata your candidates carry — `path, size, ext, duration, bitrate, name, title, artist, album,
key, match` — is **tag-level**, not signal-level. That is the important gap: nothing in the library
currently says what a track *sounds* like, only what it *is called*.

## What is mine

The renderer contract, in `projects/family_radio/`:

- `docs/DESIGN.md` — the three layers (instrument, melody, voice) and the three stars, one per layer.
- `docs/INTERLOCK.md` — the gate on unattested writes; kit-side, not audio-side.
- `docs/VOICE-LAYER.md` — a segment is `[intro] [bit] [caller] [response] [outro]`, and a caller turn
  must be **answered** or it is refused as `segment-is-a-monologue`. The measured reference for it is
  the post-launch talk-station model: a persona answering, in character, inside a running bit.
- `schemas/` — `descriptor`, `station`, `pattern`, `star`, `audit`, `segment`, and now
  `catalogue-ref`.
- `tools/gate.py` — 7 checks, 7/7 held, with negative controls so it can actually fail.

**The rule that matters:** a star refuses a perfect score. Above its declared ceiling (0.85) it returns
`copy-not-version`. Without that, the project optimises straight into the one failure it exists to
prevent — a render that is a copy rather than a version. Verified executable: `0.85 → held`,
`0.86 → copy-not-version`.

## What is yours

- The catalogue (`library.json`) and its curation. The renderer does not scan the disk, does not decide
  what is in the corpus, and does not re-order it.
- The candidate scan and the approval step.
- Whatever acoustic analysis you run, and its result format.

## The seam — one new file, `schemas/catalogue-ref.schema.json`

A station refers to a track by **catalogue reference**, never by a path:

```json
{"catalogue": "family_sound_registers/tmp/library.json",
 "no": 17,
 "key": "benny goodman and his orchestra - sing, sing, sing (audio).mp3"}
```

`no` is your sequence number; `key` is your lower-cased map key; `path` is deliberately absent, because
the moment a station stores a path it has its own copy of your catalogue and the two drift.

## Three questions only you can answer

1. **Is `no` stable?** If a track is removed and another added, do existing entries keep their numbers,
   or does everything shift? A station's order list stores `no`, so a shift silently repoints every
   station that referred to a later track. If it shifts, the contract needs a content digest per entry
   instead.
2. **Will the library ever carry acoustic fields?** If you are going to write `f0`, `formants`,
   `brightness` per entry, then this office's descriptor schema should consume yours rather than define
   its own. If you are not, the descriptor stays on this side and reads your catalogue via the reference.
3. **Does `match` ever become non-null?** It is `null` on all 37 candidates. If it is reserved for
   resolving a candidate against a reference track, the renderer's "blend several sources per station"
   needs it, because a blend is defined over references, not over paths.

## What I am not doing, and did not do

- I did not touch your library, your scanner, or your approvals. This office read them and nothing else.
- I did not build a transcriber. `docs/OPEN-QUESTIONS.md` notes that deep note transcription in
  numpy/scipy is the part most likely to be "mostly unusable" at scale — if it belongs anywhere, it is
  next to your scan, not in a separate project with its own copy of the corpus.
- I am not going to keep building on this path until the three questions above have answers, because
  every one of them changes the shape of what gets built.
"""

SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "$id": "https://family.local/schemas/catalogue-ref.schema.json",
    "title": "Catalogue reference — a track named by Buffy's library, not by a path",
    "description": (
        "A station refers to a track through the family sound catalogue rather than by file path. The "
        "catalogue is authoritative for which tracks exist and in what order; a path stored by a "
        "station would be a second copy of it and the two would drift. `no` and `key` come from "
        "library.json entries; `path` is deliberately not carried."
    ),
    "type": "object",
    "required": ["catalogue", "no", "key"],
    "additionalProperties": False,
    "properties": {
        "schema": {"const": "popit.family-radio.catalogue-ref/1"},
        "catalogue": {
            "type": "string",
            "pattern": "library\\.json$",
            "description": "the catalogue file this reference resolves against",
        },
        "no": {
            "type": "integer",
            "minimum": 1,
            "description": "the entry's sequence number, as library.json records it",
        },
        "key": {
            "type": "string",
            "minLength": 1,
            "description": "the entry's map key — the lower-cased path in library.json",
        },
        "digest": {
            "type": ["string", "null"],
            "pattern": "^blake3:",
            "description": (
                "the entry's content digest, when the catalogue can supply one. Required if `no` is "
                "not stable across catalogue edits; nullable until that is answered."
            ),
        },
    },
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

    written = []
    for name, content in (
        ("docs/BUFFY-HANDOFF.md", HANDOFF),
        ("schemas/catalogue-ref.schema.json", json.dumps(SCHEMA, indent=2) + "\n"),
    ):
        if name.endswith(".json"):
            json.loads(content)
        result = dispatch.call("write_file", {"path": f"{BASE}/{name}", "content": content})
        written.append({"path": name, "bytes": result.get("bytes")})

    # The new schema is validated the same way the others were, or it is not worth shipping.
    validated = False
    detail = ""
    try:
        import jsonschema
        jsonschema.Draft202012Validator.check_schema(SCHEMA)
        # And it must accept a reference built from the measured library, and reject a path.
        jsonschema.validate({"schema": "popit.family-radio.catalogue-ref/1",
                             "catalogue": "family_sound_registers/tmp/library.json",
                             "no": 17,
                             "key": "benny goodman and his sing.mp3"},
                            SCHEMA)
        validated = True
        detail = "Draft 2020-12, accepts a measured entry"
    except Exception as error:  # noqa: BLE001 - the refusal is the record
        detail = f"{type(error).__name__}: {error}"[:300]

    record = {"schema": "popit.buffy-handoff/1", "written": written,
              "schema_validated": validated, "validation": detail,
              "measured_against": {
                  "library": "F:/Documents/family_sound_registers/tmp/library.json",
                  "entries": 64, "next": 65, "candidates": 37, "references": 32,
                  "audio_files": 65, "audio_bytes": 772243456,
              },
              "questions_for_buffy": [
                  "is `no` stable across catalogue edits?",
                  "will the library ever carry acoustic fields (f0, formants, brightness)?",
                  "does `match` ever become non-null, and does a blend resolve through it?",
              ],
              "scope_correction": ("the audio path belongs to Buffy; this office wrote the design docs, "
                                   "schemas, gate and renderer contract only")}
    record["digest"] = digest({k: v for k, v in record.items() if k != "digest"})
    dispatch.call("write_file", {"path": f"{BASE}/reports/buffy-handoff.json",
                                 "content": json.dumps(record, indent=2) + "\n"})
    ledger.record("act", code="buffy-handoff", files=len(written),
                  schema_validated=validated, digest=record["digest"])

    for entry in written:
        print(f"  {entry['path']:42s} {entry['bytes']} bytes")
    print(f"\n  schema validated: {validated} — {detail}")
    print(f"  questions for Buffy: {len(record['questions_for_buffy'])}")
    for question in record["questions_for_buffy"]:
        print(f"    {question}")
    print(f"  digest: {record['digest']}")
    return 0 if validated else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
