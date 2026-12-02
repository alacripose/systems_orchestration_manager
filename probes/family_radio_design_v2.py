"""Apply the owner's four answers to the family_radio design and schemas.

Answers, verbatim from this session:

  * ceiling      -> global ceiling, start at **0.85**
  * station      -> **blend several sources per station**
  * non-English  -> **instrument and melody only**, skip syllable transcription
  * persona      -> **separate broadcast persona**, no family civilian is accountable for it

Three of those land directly in a schema. The fourth — blending — hits a real constraint in the
renderer that has to be designed around rather than assumed away:

**`spectrogram_voice` blends exactly two sources.** Its receipt carries `corpus_voice`,
`corpus_voice_b` and a scalar `blend`; `voice_model._voice(profile)` takes that pair. So "blend
several sources" cannot mean "pass n voices". It means one of:

  * **descriptor-level mixing** — reduce each source to a descriptor, mix the descriptors by weight,
    then derive a *single* voice from the mix. Any number of sources, one renderer call.
  * **iterative pairwise morphs** — fold sources two at a time. Works, but each fold re-normalises
    and the last source dominates.

The design takes descriptor-level mixing, because the descriptor is a numeric vector (f0, formants,
brightness, loudness curve) and weighted mixing of those is well-defined, whereas chained pairwise
morphs are order-dependent and hide that dependency in a receipt. The renderer's own 2-way blend is
then available *inside* a station for a deliberate A/B split, and a station that wants more than two
sources through the renderer's own path is refused by name: `blend-arity-exceeded`.

    python probes/family_radio_design_v2.py
    python probes/family_radio_design_v2.py --check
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

CEILING = 0.85

DESIGN_ADDENDUM = r"""## 9. Owner answers applied (2026-12-02)

Four answers to `docs/OPEN-QUESTIONS.md`, and what each one changed.

### 9.1 Global similarity ceiling — **0.85**

One number for all three layers, declared in the station file and echoed into every star. A layer
scoring above it is `copy-not-version` and the station refuses. The value is a taste judgement recorded
as a default, not a measurement, so it is a field and not a constant.

### 9.2 Stations blend several sources — and the renderer only blends two

`spectrogram_voice` carries `corpus_voice`, `corpus_voice_b` and one scalar `blend`;
`voice_model._voice(profile)` consumes that pair. **It is a 2-way morph.** So "blend several sources
per station" is designed at the **descriptor** level instead:

```
sources[]            each reduced to a descriptor (survey -> descriptor.schema.json)
  -> weighted mix      v = sum(w_i * d_i) / sum(w_i)     over numeric fields only
  -> one voice         the mix becomes the single voice the renderer is called with
  -> one render        _frames_for(text, voice_mix)
```

Why not chained pairwise morphs: each fold re-normalises, the last source dominates, and the order of
folding ends up hidden inside a receipt. Weighted mixing is commutative and its weights are the
evidence. A station may still use the renderer's own 2-way blend for a deliberate A/B inside one
layer; a station asking the **renderer** for more than two voices is refused
`blend-arity-exceeded` rather than silently approximated.

Weights are stored, not inferred, and they must sum to something the star can report.

### 9.3 Non-English sources — instrument and melody only

The front end is English grapheme-to-phoneme (`voice_frames._words` / `_syllables`). A descriptor
therefore carries a `mode`:

| mode | what is taken | what is refused |
|---|---|---|
| `full` | instrument, melody **and** syllable transcription | nothing |
| `instrument-melody` | f0, formants, brightness, loudness, tempo, note contours | syllable/phone transcription — `transcription-not-supported` |

A station cannot put an `instrument-melody` source into the `voice` layer; that is
`layer-needs-full-transcription`. This keeps the corpus usable without pretending the front end can
read it.

### 9.4 The host is a separate broadcast persona

No family civilian is accountable for what a station says. The persona is a broadcast construct
recorded in the station file with its own name and voice parameters. It carries **no civilian id**, and
a station that names one is refused `persona-claims-civilian`.

This matters because family civilians have durable identity and history (Civilian Restore §4: one
civilian, many execution contexts). A radio persona is a performance inside a fiction; attaching a real
civilian's identity to it would make the fiction the civilian's own statement. The audit checks this by
name: `persona_is_broadcast_construct`.
"""


def schemas() -> dict[str, dict]:
    descriptor = {
        "$schema": "popit.family-radio.descriptor/2",
        "title": "Source descriptor — one audio reference reduced to parameters",
        "type": "object",
        "required": ["schema", "source", "mode", "duration_s", "f0_hz", "formants_hz", "brightness",
                     "loudness_curve", "tempo_bpm", "notes", "confidence", "digest"],
        "properties": {
            "schema": {"const": "popit.family-radio.descriptor/2"},
            "source": {"type": "object", "required": ["path", "digest", "bytes"],
                       "properties": {"path": {"type": "string"},
                                      "digest": {"type": "string", "pattern": "^blake3:"},
                                      "bytes": {"type": "integer"}}},
            "mode": {"type": "string", "enum": ["full", "instrument-melody"],
                     "description": "instrument-melody is required for any source the English "
                                    "grapheme-to-phoneme front end cannot read; it may not feed the "
                                    "voice layer"},
            "language": {"type": "string",
                         "description": "declared, not detected; drives mode"},
            "duration_s": {"type": "number", "minimum": 0},
            "f0_hz": {"type": "object", "required": ["median", "low", "high"],
                      "properties": {"median": {"type": "number"}, "low": {"type": "number"},
                                     "high": {"type": "number"}}},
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
                           "description": "aggregate; a low value is recorded, never rounded up"},
            "digest": {"type": "string", "pattern": "^blake3:"},
        },
    }

    station = {
        "$schema": "popit.family-radio.station/1",
        "title": "Station — blended sources, a broadcast persona, and the declared ceiling",
        "type": "object",
        "required": ["schema", "id", "sources", "mix", "bpm", "persona", "ceiling", "digest"],
        "properties": {
            "schema": {"const": "popit.family-radio.station/1"},
            "id": {"type": "string", "pattern": "^[a-z0-9-]+$"},
            "sources": {"type": "array", "minItems": 1, "items": {
                "type": "object",
                "required": ["descriptor", "weight"],
                "properties": {"descriptor": {"type": "string", "pattern": "^blake3:"},
                               # Draft-04 wrote `"minimum": 0, "exclusiveMinimum": true`; in 2020-12
                               # `exclusiveMinimum` is itself a number. The validator refused the
                               # boolean with "True is not of type 'number'", which is correct: a
                               # boolean there would silently fail to exclude a zero weight.
                               "weight": {"type": "number", "exclusiveMinimum": 0},
                               "mode": {"type": "string",
                                        "enum": ["full", "instrument-melody"]}}},
                "description": "several sources per station, per the owner's answer"},
            "mix": {"type": "object", "required": ["method"],
                    "properties": {
                        "method": {"type": "string", "enum": ["descriptor-weighted"],
                                   "description": "the renderer blends exactly two voices, so N "
                                                  "sources mix at descriptor level into one voice"},
                        "renderer_blend": {"type": "number", "minimum": 0, "maximum": 1,
                                           "description": "optional deliberate A/B inside a layer, "
                                                          "using the renderer's own 2-way path"}}},
            "bpm": {"type": "number", "minimum": 20, "maximum": 300,
                    "description": "chosen per station; the grid leads and the corpus is fitted"},
            "persona": {"type": "object", "required": ["name", "is_broadcast_construct"],
                        "properties": {
                            "name": {"type": "string"},
                            # `{"const": True}` alone is not a valid schema: jsonschema's metaschema
                            # rejected it with "True is not of type 'number'", because a bare boolean
                            # is read as a schema-valued `type` keyword. `type: boolean` plus `const`
                            # says the same thing and validates.
                            "is_broadcast_construct": {"type": "boolean", "const": True,
                                                       "description": "a performance inside a "
                                                                      "fiction, not a family civilian"},
                            "civilian_id": {"type": "null",
                                            "description": "must be null; a station naming a civilian "
                                                           "is persona-claims-civilian"}}},
            "ceiling": {"type": "number", "default": CEILING, "minimum": 0, "maximum": 1,
                        "description": "global similarity ceiling, 0.85 by owner answer; above this "
                                       "a star refuses copy-not-version"},
            "language": {"type": "string"},
            "digest": {"type": "string", "pattern": "^blake3:"},
        },
    }

    pattern = {
        "$schema": "popit.family-radio.pattern/2",
        "title": "Station pattern — the tracker grid a station plays",
        "type": "object",
        "required": ["schema", "station", "bpm", "rows_per_beat", "order", "patterns", "digest"],
        "properties": {
            "schema": {"const": "popit.family-radio.pattern/2"},
            "station": {"type": "string", "pattern": "^[a-z0-9-]+$"},
            "bpm": {"type": "number", "minimum": 20, "maximum": 300},
            "rows_per_beat": {"type": "integer", "enum": [1, 2, 4, 8]},
            "order": {"type": "array", "items": {"type": "integer"}, "minItems": 1},
            "patterns": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["id", "rows"],
                    "properties": {
                        "id": {"type": "integer"},
                        "rows": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "required": ["row"],
                                "properties": {
                                    "row": {"type": "integer", "minimum": 0},
                                    "instrument": {"type": ["integer", "null"]},
                                    "voice": {"type": ["integer", "null"]},
                                    "note_midi": {"type": ["integer", "null"]},
                                    "effect": {
                                        "type": ["object", "null"],
                                        "properties": {
                                            "command": {
                                                "type": "string",
                                                "enum": ["volume", "pan", "blend", "formant",
                                                         "lowpass", "hum", "retrig", "cut"],
                                            },
                                            "value": {"type": "number"},
                                        },
                                    },
                                    "source_onset_s": {
                                        "type": ["number", "null"],
                                        "description": "pre-quantisation onset, kept so the grid's "
                                                       "fitting error stays measurable",
                                    },
                                },
                            },
                        },
                    },
                },
            },
            "digest": {"type": "string", "pattern": "^blake3:"},
        },
    }

    star = {
        "$schema": "popit.family-radio.star/2",
        "title": "Signed axis star — one per instrument, melody and voice layer",
        "type": "object",
        "required": ["schema", "station", "layer", "value", "ceiling", "evidence", "signers",
                     "state", "digest"],
        "properties": {
            "schema": {"const": "popit.family-radio.star/2"},
            "station": {"type": "string"},
            "layer": {"type": "string", "enum": ["instrument", "melody", "voice"]},
            "value": {"type": "number", "minimum": -1, "maximum": 1,
                      "description": "signed: 0 is neither imitative nor foreign"},
            "ceiling": {"type": "number", "default": CEILING, "minimum": 0, "maximum": 1,
                        "description": "a value above the ceiling is copy-not-version"},
            "refusal": {"type": ["string", "null"],
                        "enum": [None, "copy-not-version", "signature-absent", "signature-not-dual",
                                 "layer-unrendered", "layer-needs-full-transcription",
                                 "blend-arity-exceeded"]},
            "evidence": {"type": "object",
                         "required": ["reference_digests", "render_digest", "mix_weights"],
                         "properties": {"reference_digests": {"type": "array",
                                                              "items": {"type": "string"}},
                                        "render_digest": {"type": "string"},
                                        "mix_weights": {"type": "array",
                                                        "items": {"type": "number"}},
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
        "$schema": "popit.family-radio.station-audit/2",
        "title": "Station audit — behavioural, against post-launch GTA 6 radio and civilian channels",
        "type": "object",
        "required": ["schema", "station", "checks", "state", "digest"],
        "properties": {
            "schema": {"const": "popit.family-radio.station-audit/2"},
            "station": {"type": "string"},
            "checks": {"type": "array", "items": {
                "type": "object", "required": ["check", "result", "evidence"],
                "properties": {
                    "check": {"type": "string", "enum": [
                        "station_has_named_identity",
                        "station_has_genre_and_era",
                        "persona_is_broadcast_construct",
                        "persona_stays_in_character",
                        "civilian_answers_inside_a_running_bit",
                        "segments_sit_between_tracks_not_over_them",
                        "station_reacts_to_context",
                        "mix_weights_sum_and_are_recorded",
                        "no_layer_silently_dropped",
                        "stars_are_dual_signed",
                        "no_star_exceeds_its_ceiling",
                        "instrument_melody_source_not_in_voice_layer"]},
                    "result": {"type": "string", "enum": ["held", "refused", "unknown"]},
                    "evidence": {"type": "string"}}}},
            "state": {"type": "string", "enum": ["held", "refused"]},
            "digest": {"type": "string", "pattern": "^blake3:"},
        },
    }
    return {"descriptor": descriptor, "station": station, "pattern": pattern, "star": star,
            "audit": audit}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv[1:])

    expected = ("docs/DESIGN.md", "docs/OPEN-QUESTIONS.md", "schemas/descriptor.schema.json",
                "schemas/station.schema.json", "schemas/pattern.schema.json",
                "schemas/star.schema.json", "schemas/audit.schema.json")
    if args.check:
        for name in expected:
            path = PROJECT / name
            print(f"  {'ok ' if path.is_file() else 'MISSING'} {name} "
                  f"{path.stat().st_size if path.is_file() else 0}")
        return 0

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    written = []

    # The addendum is appended to the design, not written over it: sections 1-8 are still the
    # measured constraints this rests on, and a rewrite would lose the reason for the answers.
    design_path = PROJECT / "docs" / "DESIGN.md"
    design = design_path.read_text(encoding="utf-8") if design_path.is_file() else ""
    marker = "## 9. Owner answers applied"
    if marker in design:
        design = design[:design.index(marker)].rstrip() + "\n\n" + DESIGN_ADDENDUM
    else:
        design = design.rstrip() + "\n\n" + DESIGN_ADDENDUM
    result = dispatch.call("write_file", {"path": f"{BASE}/docs/DESIGN.md", "content": design})
    written.append({"path": "docs/DESIGN.md", "bytes": result.get("bytes")})

    decisions = {
        "schema": "popit.family-radio.owner-answers/1",
        "answers": {
            "ceiling": {"value": CEILING, "scope": "global", "source": "owner, 2026-12-02"},
            "station_sources": {"value": "blend several per station",
                                "method": "descriptor-weighted mix into one voice",
                                "why": ("the renderer's own blend is a 2-way morph "
                                        "(corpus_voice/corpus_voice_b/blend); N-way mixing therefore "
                                        "happens on descriptors so the weights stay the evidence")},
            "non_english": {"value": "instrument and melody only",
                            "mechanism": "descriptor.mode = instrument-melody",
                            "refusals": ["transcription-not-supported",
                                         "layer-needs-full-transcription"]},
            "persona": {"value": "separate broadcast persona, no civilian accountable",
                        "mechanism": "station.persona.is_broadcast_construct = true, civilian_id null",
                        "refusals": ["persona-claims-civilian"]},
        },
    }
    decisions["digest"] = digest({k: v for k, v in decisions.items() if k != "digest"})
    dispatch.call("write_file", {"path": f"{BASE}/decisions.json",
                                 "content": json.dumps(decisions, indent=2) + "\n"})

    for name, schema in schemas().items():
        body = json.dumps(schema, indent=2) + "\n"
        json.loads(body)   # a schema that does not parse is not a schema
        result = dispatch.call("write_file", {"path": f"{BASE}/schemas/{name}.schema.json",
                                              "content": body})
        written.append({"path": f"schemas/{name}.schema.json", "bytes": result.get("bytes")})

    record = {"schema": "popit.family-radio.design-v2/1", "written": written,
              "ceiling": CEILING, "schemas": len(schemas()),
              "decisions_digest": decisions["digest"]}
    record["digest"] = digest({k: v for k, v in record.items() if k != "digest"})
    dispatch.call("write_file", {"path": f"{BASE}/reports/design-v2.json",
                                 "content": json.dumps(record, indent=2) + "\n"})
    ledger.record("act", code="family-radio-design-v2", written=len(written),
                  ceiling=CEILING, digest=record["digest"])

    for entry in written:
        print(f"  {entry['path']:34s} {entry['bytes']} bytes")
    print(f"\n  ceiling: {CEILING}  schemas: {len(schemas())}")
    print(f"  digest: {record['digest']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
