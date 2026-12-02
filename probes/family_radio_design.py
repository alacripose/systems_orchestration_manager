"""Write the family audio register design docs and schemas for Buffy.

Everything here is constrained by what was measured this session, and the schemas are the deliverable
the owner asked for first ("Design docs and schemas first"). Four measurements shape them:

  1. **The renderer is parametric and takes text.** `popit-shell/spectrogram_voice.synthesize()` runs
     `_frames_for(text, voice) -> _resynthesize(frames, seed) -> _normalize` and writes a WAV plus a
     receipt. It cannot consume an mp3. So the corpus is a **descriptor source**, never an audio
     source, and a station is a pattern grid that produces *frames*, not samples.
  2. **The receipt already carries the morph parameters.** `corpus_voice`, `corpus_voice_b`, `blend`,
     `f0`, `formant_scale`, `hum_hz`, `lowpass_hz`. The axis stars hang off those, so the design
     extends something real instead of inventing a parallel system.
  3. **The corpus is 32 mp3s, 324.2 MiB, all readable** (`reports/survey.json`).
  4. **The failure to design against is "output sounded wrong, not like the reference"**, and the owner
     says it is **not** a 1:1 imitation — it is a procedural CUA-driven synth. So "closer is better"
     is the wrong objective, and a star that maximised similarity would produce copies.

The owner's answers also fix the shape: imitative *versions* of the songs, a **fixed BPM per station**
(the grid leads, the corpus is fitted to it), **deep note transcription** ingestion, and docs/schemas
first. Every station is audited against **post-launch GTA 6 radio behaviour** and against **how
civilians behave on a radio channel** — so the acceptance criteria are behavioural, not just acoustic.

    python probes/family_radio_design.py
    python probes/family_radio_design.py --check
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

DESIGN = r"""# family_radio — design

**A tracker-shaped procedural synth that plays family radio stations, built on `popit-shell`'s
spectrogram voice renderer, from a private audio-reference corpus.**

## 1. What was measured, and why it constrains the design

| measurement | evidence | consequence |
|---|---|---|
| the renderer is `_frames_for(text, voice) -> _resynthesize(frames, seed) -> WAV` | `popit-shell/voice_frames.py` | a station must emit **frames**, not samples; no mp3 is ever resampled into output |
| its receipt carries `corpus_voice`, `corpus_voice_b`, `blend`, `f0`, `formant_scale` | `spectrogram_voice.py:27-31` | dual-voice morph already exists; stars attach to it |
| the corpus is 32 mp3s, 324.2 MiB, readable (ID3) | `reports/survey.json` | ingestion is bounded and real |
| "dialin" is the agent **call route**, not a renderer; the renderer is `spectrogram_voice.py` and it **is** used | `reports/dialin-find.json` | the brief's "currently unused" is corrected, not adopted |
| GTA 6 radio is station-identity driven, with DJs and talking hosts | `reports/gta6-radio-facts.json` | a station is a *persona*, not a playlist |
| the family's devkit `_write_file` carries no signature check | `reports/debian-dispatch-diff.json` | a dual-signature gate is a thing to **build**, not to assume |

## 2. The failure this design exists to prevent

**Owner, verbatim:** *"past synthesis projects I have worked on have always ended up unusable"*, and
the reason chosen: *"output sounded wrong, not like the reference"*.

A second owner correction narrows it: *"its a procedural cua driven syth so its not supposed to be
jus 1 to 1 imitations."*

So the objective is **not** maximum similarity. A star that rewarded similarity alone would produce a
copy, which is both wrong for the medium and the fastest route to copyright trouble. The objective is a
**legible distance**: the station must be recognisably *about* the reference while remaining its own
performance, and the star records where it sits on that line.

## 3. Three layers, three stars

The owner asked for axis stars "per instrument/melody/voice". Those are the three layers a tracker
already separates, so they are the three scoring units.

| layer | what it is | what its star measures |
|---|---|---|
| **instrument** | the timbre parameters driving `_frames_for` — formant shape, noise gain, `f0` region | does this instrument read as the reference's instrument |
| **melody** | the pattern grid's pitch rows — the transcription of the source's line | does the line carry the source's contour and phrasing |
| **voice** | the DJ/host persona speaking between tracks | does the persona behave like a civilian on a channel |

A star is a **signed** record: it carries a value in `[-1, 1]` where `0` is "neither imitative nor
foreign", positive leans toward the reference, negative leans away, and it carries **two distinct
Ed25519 signatures** per the family dual-signature convention. One signature is `signature-absent`;
one key used twice is `signature-not-dual`.

**The star refuses a perfect score.** Similarity above a declared ceiling is `copy-not-version` and
returns a refusal, not a 1.0. That is the single most important rule in this document: without it the
project optimises straight into the failure it was built to avoid.

## 4. The station is a persona, and it is audited behaviourally

Per the owner: *"each radio station would be audited against post launch examples of how the gta 6
radio works, and how civilians on the radio channels would work"*.

Measured from the game's coverage (`reports/gta6-radio-facts.json`):

- station identity is carried by **named stations** with a genre and an era (V-Rock, Flash FM,
  Emotion 98.3, Vice City FM, Dirty South Classics);
- a **real host persona** voices each station (Trina and Trick Daddy; "Weird Al" Yankovic as Vice
  City FM's DJ);
- **talk stations carry civilians in character** — Nita's call-in show on The Wipe, where she plays a
  doctor taking questions, with a second voiced character in the scene.

That last one is the model for `voice`: a family civilian on a channel is **a persona answering, in
character, inside a running bit** — not a TTS announcement. So a station's voice star is judged on
whether its segments behave that way, and the audit is a checklist, not a mood.

## 5. The grid leads; the corpus is fitted to it

Owner's answer on tempo: **fixed grid, BPM chosen per station**. This is the right way round for a
tracker: the grid is the instrument's clock, and the transcription is quantised onto it. A detected
tempo would make the grid a follower and every station would drift.

Consequence: the transcription records **both** the quantised row and the source's true onset, so the
error introduced by fitting is itself a measurement rather than a silent loss. That error is the
melody star's evidence.

## 6. Ingestion: deep transcription, and what it is allowed to claim

Owner's answer: **deep, full note transcription**. Realistically, monophonic pitch tracking is
reliable and polyphonic transcription is not. So the schema records a **confidence per note** and the
ingestion layer refuses to promote a low-confidence note into a pattern row without it being marked.

A station built from a low-confidence transcription is not "wrong", it is **evidenced**: the pattern
carries the confidence and the star carries it forward. That is what keeps the eventual unusable
outcome diagnosable instead of mysterious.

## 7. What this design refuses

- **No corpus audio in the repository.** Descriptors, patterns, stars and receipts only.
- **No `--only` selection.** A layer that cannot be rendered is named, never skipped.
- **No claiming a gate exists** because a document says so. `reports/debian-dispatch-diff.json`
  measured that the devkit's write path has no signature check; the dual-signature gate is built here.
- **No 1:1 imitation.** `copy-not-version` is a refusal, not a high score.

## 8. First slice

Docs and schemas (this pass), then: **ingest one track → render one pattern → score three stars**,
end to end on a single source, before the corpus is widened. A slice that runs on one track proves the
pipeline; a corpus-wide run proves nothing if the pipeline is wrong.
"""

OPEN_QUESTIONS = r"""# family_radio — open questions for the owner

Answered already (this session): renderer located in `popit-shell`; imitative *versions*; fixed BPM per
station; deep transcription; docs and schemas first. Still open, and each one changes the schema:

1. **The similarity ceiling.** A star refuces a perfect score, but where is the line? A single global
   ceiling (`0.85`?) or per-layer? This is the one number that decides whether the output is a version
   or a copy, and it is a taste judgement, not a measurement.
2. **Which corpus tracks are station candidates.** Not a track list — a *count and a spread*: do you
   want the first station built from one source, or a blend of several for a single station identity?
3. **Language and voice.** `spectrogram_voice` is an English grapheme-to-phoneme front end. Corpora
   with non-English vocals (the corpus includes Japanese-titled material and instrumentals) cannot be
   transcribed to syllables in the same way. Are non-English sources instrument/melody only?
4. **What a civilian voice must never do.** The family has civilians with durable identity; a radio
   persona is a performance. Should a station's host be a *named family civilian* in character, or a
   separate broadcast persona that no civilian is accountable for?
5. **Where the stars live.** In the station file, in an append-only ledger beside it, or in the family
   Axis store? This decides whether a star is auditable by the family's existing tools or only by
   this project.
"""


def schemas() -> dict[str, dict]:
    """The three schemas, as written artifacts rather than prose."""
    descriptor = {
        "$schema": "popit.family-radio.descriptor/1",
        "title": "Source descriptor — one audio reference reduced to parameters",
        "type": "object",
        "required": ["schema", "source", "duration_s", "f0_hz", "formants_hz", "brightness",
                     "loudness_curve", "tempo_bpm", "notes", "confidence", "digest"],
        "properties": {
            "schema": {"const": "popit.family-radio.descriptor/1"},
            "source": {"type": "object", "required": ["path", "digest", "bytes"],
                       "properties": {"path": {"type": "string"},
                                      "digest": {"type": "string", "pattern": "^blake3:"},
                                      "bytes": {"type": "integer"}}},
            "duration_s": {"type": "number", "minimum": 0},
            "f0_hz": {"type": "object", "required": ["median", "low", "high"],
                      "properties": {"median": {"type": "number"},
                                     "low": {"type": "number"}, "high": {"type": "number"}}},
            "formants_hz": {"type": "array", "items": {"type": "number"}, "minItems": 3,
                            "maxItems": 3},
            "brightness": {"type": "number", "minimum": 0, "maximum": 1},
            "loudness_curve": {"type": "array", "items": {"type": "number"}, "minItems": 8},
            "tempo_bpm": {"type": "number", "minimum": 20, "maximum": 300},
            "notes": {"type": "array", "items": {
                "type": "object",
                "required": ["onset_s", "duration_s", "midi", "confidence"],
                "properties": {"onset_s": {"type": "number"},
                               "duration_s": {"type": "number"},
                               "midi": {"type": "integer", "minimum": 0, "maximum": 127},
                               "confidence": {"type": "number", "minimum": 0, "maximum": 1}}}},
            "confidence": {"type": "number", "minimum": 0, "maximum": 1,
                           "description": "aggregate confidence; a low value is recorded, never rounded up"},
            "digest": {"type": "string", "pattern": "^blake3:"},
        },
    }

    pattern = {
        "$schema": "popit.family-radio.pattern/1",
        "title": "Station pattern — the tracker grid a station plays",
        "type": "object",
        "required": ["schema", "station", "bpm", "rows_per_beat", "order", "patterns", "digest"],
        "properties": {
            "schema": {"const": "popit.family-radio.pattern/1"},
            "station": {"type": "string", "pattern": "^[a-z0-9-]+$"},
            "bpm": {"type": "number", "minimum": 20, "maximum": 300,
                    "description": "chosen by the owner per station; the grid leads, the corpus is fitted"},
            "rows_per_beat": {"type": "integer", "enum": [1, 2, 4, 8],
                              "description": "tracker resolution; 4 is the classic 16th-note row"},
            "order": {"type": "array", "items": {"type": "integer"}, "minItems": 1,
                      "description": "the order list: which pattern plays when"},
            "patterns": {"type": "array", "minItems": 1, "items": {
                "type": "object",
                "required": ["id", "rows"],
                "properties": {
                    "id": {"type": "integer"},
                    "rows": {"type": "array", "items": {
                        "type": "object",
                        "required": ["row"],
                        "properties": {
                            "row": {"type": "integer", "minimum": 0},
                            "instrument": {"type": ["integer", "null"]},
                            "voice": {"type": ["integer", "null"]},
                            "note_midi": {"type": ["integer", "null"]},
                            "effect": {"type": ["object", "null"], "properties": {
                                "command": {"type": "string",
                                            "enum": ["volume", "pan", "blend", "formant",
                                                     "lowpass", "hum", "retrig", "cut"]},
                                "value": {"type": "number"}}},
                            "source_onset_s": {"type": ["number", "null"],
                                               "description": "the pre-quantisation onset, kept so "
                                                              "fitting error is measurable"},
                        }}}}},
            },
            "digest": {"type": "string", "pattern": "^blake3:"},
        },
    }

    star = {
        "$schema": "popit.family-radio.star/1",
        "title": "Signed axis star — one per instrument, melody and voice layer",
        "type": "object",
        "required": ["schema", "station", "layer", "value", "evidence", "signers", "state",
                     "digest"],
        "properties": {
            "schema": {"const": "popit.family-radio.star/1"},
            "station": {"type": "string"},
            "layer": {"type": "string", "enum": ["instrument", "melody", "voice"]},
            "value": {"type": "number", "minimum": -1, "maximum": 1,
                      "description": "signed: 0 is neither imitative nor foreign, positive leans to "
                                     "the reference, negative leans away"},
            "ceiling": {"type": "number", "description": "declared similarity ceiling; a value above "
                                                         "it is copy-not-version"},
            "refusal": {"type": ["string", "null"], "enum": [None, "copy-not-version",
                                                             "signature-absent",
                                                             "signature-not-dual",
                                                             "layer-unrendered"]},
            "evidence": {"type": "object", "required": ["reference_digest", "render_digest"],
                         "properties": {"reference_digest": {"type": "string"},
                                        "render_digest": {"type": "string"},
                                        "quantisation_error_s": {"type": "number"},
                                        "transcription_confidence": {"type": "number"}}},
            "signers": {"type": "array", "minItems": 2, "maxItems": 2, "items": {
                "type": "object", "required": ["name", "key", "signature"],
                "properties": {"name": {"type": "string"},
                               "key": {"type": "string", "pattern": "^blake3:"},
                               "signature": {"type": "string", "pattern": "^ed25519:"}}}},
            "state": {"type": "string", "enum": ["held", "refused"]},
            "digest": {"type": "string", "pattern": "^blake3:"},
        },
    }

    audit = {
        "$schema": "popit.family-radio.station-audit/1",
        "title": "Station audit — behavioural, against post-launch GTA 6 radio and civilian channels",
        "type": "object",
        "required": ["schema", "station", "checks", "state", "digest"],
        "properties": {
            "schema": {"const": "popit.family-radio.station-audit/1"},
            "station": {"type": "string"},
            "checks": {"type": "array", "items": {
                "type": "object",
                "required": ["check", "result", "evidence"],
                "properties": {
                    "check": {"type": "string", "enum": [
                        "station_has_named_identity",
                        "station_has_genre_and_era",
                        "host_persona_is_named",
                        "host_persona_stays_in_character",
                        "civilian_answers_inside_a_running_bit",
                        "segments_sit_between_tracks_not_over_them",
                        "station_reacts_to_context",
                        "no_layer_silently_dropped",
                        "stars_are_dual_signed",
                        "no_star_exceeds_its_ceiling"]},
                    "result": {"type": "string", "enum": ["held", "refused", "unknown"]},
                    "evidence": {"type": "string"}}}},
            "state": {"type": "string", "enum": ["held", "refused"]},
            "digest": {"type": "string", "pattern": "^blake3:"},
        },
    }
    return {"descriptor": descriptor, "pattern": pattern, "star": star, "audit": audit}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv[1:])

    if args.check:
        for name in ("docs/DESIGN.md", "docs/OPEN-QUESTIONS.md",
                     "schemas/descriptor.schema.json", "schemas/pattern.schema.json",
                     "schemas/star.schema.json", "schemas/station-audit.schema.json"):
            path = PROJECT / name
            print(f"  {'ok ' if path.is_file() else 'MISSING'} {name}"
                  f" {path.stat().st_size if path.is_file() else 0} bytes")
        return 0

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    written = []

    for name, content in (("docs/DESIGN.md", DESIGN), ("docs/OPEN-QUESTIONS.md", OPEN_QUESTIONS)):
        result = dispatch.call("write_file", {"path": f"{BASE}/{name}", "content": content})
        written.append({"path": name, "bytes": result.get("bytes")})

    for name, schema in schemas().items():
        body = json.dumps(schema, indent=2) + "\n"
        # A schema that does not parse is not a schema.
        json.loads(body)
        result = dispatch.call("write_file", {"path": f"{BASE}/schemas/{name}.schema.json",
                                              "content": body})
        written.append({"path": f"schemas/{name}.schema.json", "bytes": result.get("bytes")})

    record = {"schema": "popit.family-radio.design-pass/1", "written": written,
              "owner_answers_applied": {
                  "renderer": "popit-shell/spectrogram_voice.py (used, corrected from the brief)",
                  "direction": "imitative versions, not 1:1 imitation",
                  "tempo": "fixed grid, BPM per station",
                  "ingestion": "deep note transcription with per-note confidence",
                  "first_slice": "docs and schemas first"},
              "measurements_used": ["reports/survey.json", "reports/dialin-find.json",
                                    "reports/gta6-radio-facts.json",
                                    "reports/debian-dispatch-diff.json"],
              "audited_against": ["post-launch GTA 6 radio behaviour",
                                  "civilians behaving on a radio channel"]}
    record["digest"] = digest({k: v for k, v in record.items() if k != "digest"})
    dispatch.call("write_file", {"path": f"{BASE}/reports/design.json",
                                 "content": json.dumps(record, indent=2) + "\n"})
    ledger.record("act", code="family-radio-design", written=len(written),
                  schemas=len(schemas()), digest=record["digest"])

    for entry in written:
        print(f"  {entry['path']:34s} {entry['bytes']} bytes")
    print(f"\n  digest: {record['digest']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
