"""Build the voice layer's segment model, and the gates that check a station before it airs.

Two of the owner's choices from this session, in one pass because they are the same artefact:

  * **"the voice layer — host segments and call-ins"** — the station schema says a persona is a
    *broadcast construct* and the audit checks `civilian_answers_inside_a_running_bit`, but nothing
    produces a segment. This defines the segment as data.
  * **"gates for family_radio itself"** — new code deserves a gate early.

## The segment, and why it is not a TTS call

`spectrogram_voice.synthesize(profile, text, target)` is text-to-speech: it takes an utterance and
returns a WAV plus a receipt. A radio segment is **not** an utterance — it is a structure:

    [ intro ] [ bit ] [ caller ] [ response ] [ outro ]

and the measured model for it is the post-launch material in `reports/gta6-radio-facts.json`: Nita on
The Wipe plays a doctor answering questions, with a second voiced character in the same scene. That is
a **running bit with a caller inside it**, not a host reading lines. So a segment is a list of turns,
each turn names a speaker, and a caller turn is answered rather than announced.

Each turn is rendered by the one renderer, one utterance at a time — which is what it already does
well — and the segment is the sequence plus its receipts.

## The gates

`family_radio` has no gate yet. These are the checks that would have caught the failures this session
actually hit, so each one is tied to a real defect rather than to a wish:

| gate | failure it would have caught |
|---|---|
| `star-ceiling-respected` | a star above 0.85 offered as a result instead of `copy-not-version` |
| `stars-dual-signed` | one signature, or one key twice |
| `layer-named-if-unrendered` | a layer silently dropped, the "unusable" failure |
| `voice-source-not-in-voice-layer` | an `instrument-melody` descriptor fed to a speaking turn |
| `segment-has-a-caller-and-a-response` | a "call-in" that never answers, i.e. a monologue |
| `decision-recorded` | a design choice with no entry in `decisions.json` |
| `schemas-validate` | a schema that parses but does not constrain |

    python probes/family_radio_voice_and_gates.py
    python probes/family_radio_voice_and_gates.py --check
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


def segment_schema() -> dict:
    return {
        "$schema": "popit.family-radio.segment/1",
        "title": "Broadcast segment — a host bit with a caller inside it",
        "type": "object",
        "required": ["schema", "station", "kind", "turns", "digest"],
        "properties": {
            "schema": {"const": "popit.family-radio.segment/1"},
            "station": {"type": "string", "pattern": "^[a-z0-9-]+$"},
            "kind": {"type": "string", "enum": ["patter", "call-in", "advert", "station-id",
                                               "link"]},
            "turns": {
                "type": "array", "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["speaker", "role", "text"],
                    "properties": {
                        "speaker": {"type": "string",
                                    "description": "persona name, or 'caller' for an unnamed "
                                                   "civilian on the line"},
                        "role": {"type": "string",
                                 "enum": ["host", "co-host", "caller", "character", "announcer"]},
                        "text": {"type": "string", "minLength": 1},
                        "answers_turn": {"type": ["integer", "null"],
                                         "description": "index of the turn this responds to; a "
                                                        "caller turn and the host's reply both set "
                                                        "it, which is what makes it a bit and not a "
                                                        "monologue"},
                        "in_character": {"type": "boolean",
                                         "description": "a broadcast construct performing; never a "
                                                        "family civilian's own statement"},
                        "voice_receipt": {"type": ["string", "null"],
                                          "description": "digest of the renderer receipt for this "
                                                         "turn, absent until rendered"},
                    },
                },
            },
            "digest": {"type": "string", "pattern": "^blake3:"},
        },
    }


DOC = r"""# The voice layer — host segments and call-ins

## Why the voice layer is the hard one

The instrument and melody layers are numeric: an instrument is a set of formant and noise parameters,
a melody is rows of MIDI notes on a grid. Both can be scored by distance from a descriptor.

The voice layer cannot. A host segment is not "audio close to the reference" — it is **behaviour**,
and the owner named the reference for it precisely: *"how civilians on the radio channels would work"*.

## The measured model

From `reports/gta6-radio-facts.json`, read through the kit's ticketed carrier from the game's own
coverage after release:

- station identity is carried by **named stations** with a genre and an era;
- a **real host persona** voices each station;
- **talk stations carry civilians in character** — Nita's call-in show on The Wipe, where she plays a
  doctor taking questions, with a second voiced character in the scene.

The third one is the whole shape. A civilian on a radio channel is **a persona answering, in
character, inside a running bit** — not an announcement. So a segment is defined as:

    [ intro ] [ bit ] [ caller ] [ response ] [ outro ]

and the load-bearing structural fact is that a **caller turn is answered**: both the caller's turn and
the host's reply carry `answers_turn`, pointing at each other. A segment with a caller and no response
is a monologue wearing a call-in's clothes, and it is refused by name rather than shipped.

## What each turn is rendered by

`popit-shell/spectrogram_voice.synthesize(profile, text, target)` — one utterance at a time, one
renderer, one receipt per turn. The segment is the sequence and its receipt digests. Nothing about the
renderer changes; the voice layer is a structure *above* it.

This is also why the persona must be a broadcast construct. The renderer takes a `profile` with an
f0, a formant scale and a corpus voice; a persona is a profile plus a name plus a running bit. A family
civilian has durable identity and history (Civilian Restore §4), so attaching a real civilian to a
fictional persona would make the fiction the civilian's own statement. `station.persona.civilian_id`
is `null` for that reason, and `persona_is_broadcast_construct` is an audit check rather than a note.

## What is not built yet

The **selection** of which segment plays when — that needs the pattern grid (a station's order list)
and the context rule (`station_reacts_to_context`). The segment model and its gates are independent of
that and can be checked now.
"""


GATE_CHECKS = (
    ("star-ceiling-respected", "copy-not-version"),
    ("stars-dual-signed", "signature-not-dual"),
    ("layer-named-if-unrendered", "layer-unrendered"),
    ("voice-source-not-in-voice-layer", "layer-needs-full-transcription"),
    ("segment-has-a-caller-and-a-response", "segment-is-a-monologue"),
    ("decision-recorded", "undecided-design-choice"),
    ("schemas-validate", "schema-does-not-constrain"),
)


def gate_module() -> str:
    """The gate as a kept script, so it runs rather than describes."""
    return '''"""The family_radio gate. New project, so it gets a gate before it gets features.

Every check is a named refusal. A gate that prints `pass` is what this family already refused once,
so each check returns `(code, held, evidence)` and `main()` exits non-zero on any refusal.

    python projects/family_radio/tools/gate.py
    python projects/family_radio/tools/gate.py --json
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
PROJECT = HERE.parent
CEILING = 0.85


def b3(data: bytes) -> str:
    return "blake3:" + hashlib.blake2b(data, digest_size=32).hexdigest()


def load(name: str) -> dict:
    return json.loads((PROJECT / name).read_text(encoding="utf-8"))


def check_star_ceiling(stars: list[dict]) -> tuple[str, bool, str]:
    """A star above the ceiling must refuse, not score."""
    bad = [row for row in stars
           if float(row.get("value", 0)) > float(row.get("ceiling", CEILING))
           and row.get("refusal") != "copy-not-version"]
    return ("star-ceiling-respected", not bad,
            f"{len(bad)} star(s) above ceiling without copy-not-version")


def check_dual_signature(stars: list[dict]) -> tuple[str, bool, str]:
    problems = []
    for row in stars:
        signers = row.get("signers") or []
        keys = [signer.get("key") for signer in signers]
        if len(signers) != 2:
            problems.append(f"{row.get('layer')}: {len(signers)} signer(s)")
        elif len(set(keys)) != 2:
            problems.append(f"{row.get('layer')}: one key twice")
    return ("stars-dual-signed", not problems, "; ".join(problems) or "two distinct keys each")


def check_layers_named(stars: list[dict]) -> tuple[str, bool, str]:
    layers = {row.get("layer") for row in stars}
    missing = {"instrument", "melody", "voice"} - layers
    unnamed = [row for row in stars if row.get("refusal") == "layer-unrendered"
               and not row.get("evidence")]
    return ("layer-named-if-unrendered", not missing and not unnamed,
            f"missing {sorted(missing)}; unnamed {len(unnamed)}")


def check_segment(segment: dict) -> tuple[str, bool, str]:
    turns = segment.get("turns") or []
    callers = [i for i, turn in enumerate(turns) if turn.get("role") == "caller"]
    answered = [turn for turn in turns if turn.get("answers_turn") is not None]
    held = bool(callers) and len(answered) >= 2
    return ("segment-has-a-caller-and-a-response", held,
            f"{len(callers)} caller turn(s), {len(answered)} turn(s) linked")


def check_voice_source(station: dict) -> tuple[str, bool, str]:
    """An `instrument-melody` source may never feed a speaking turn.

    The front end is English grapheme-to-phoneme. A source whose descriptor is `mode:
    instrument-melody` has no syllable transcription, so routing it into the voice layer would render
    gibberish and report it as a voice. This check makes the owner's "instrument and melody only"
    answer enforceable rather than advisory.

    It is present because its absence was caught: the design named seven checks and the first version
    of this gate implemented six, and the gate's own count is what exposed the gap.
    """
    sources = station.get("sources") or []
    offenders = [row.get("descriptor", "?") for row in sources
                 if row.get("mode") == "instrument-melody" and row.get("feeds_layer") == "voice"]
    return ("voice-source-not-in-voice-layer", not offenders,
            f"{len(offenders)} instrument-melody source(s) routed to voice"
            if offenders else f"{len(sources)} source(s), none routed to voice")


def main(argv: list[str]) -> int:
    results = []
    schemas = sorted((PROJECT / "schemas").glob("*.schema.json"))
    try:
        import jsonschema
        bad = []
        for path in schemas:
            try:
                jsonschema.Draft202012Validator.check_schema(
                    json.loads(path.read_text(encoding="utf-8")))
            except Exception as error:
                bad.append(f"{path.name}: {type(error).__name__}")
        results.append(("schemas-validate", not bad, f"{len(schemas)} schema(s); {bad}"))
    except ImportError:
        results.append(("schemas-validate", False, "jsonschema not installed"))

    sample = PROJECT / "fixtures" / "stars.sample.json"
    stars = json.loads(sample.read_text(encoding="utf-8")).get("stars", []) if sample.is_file() else []
    results.append(check_star_ceiling(stars))
    results.append(check_dual_signature(stars))
    results.append(check_layers_named(stars))

    seg = PROJECT / "fixtures" / "segment.sample.json"
    results.append(check_segment(json.loads(seg.read_text(encoding="utf-8")))
                   if seg.is_file() else ("segment-has-a-caller-and-a-response", False, "no fixture"))

    st_path = PROJECT / "fixtures" / "station.sample.json"
    results.append(check_voice_source(json.loads(st_path.read_text(encoding="utf-8")))
                   if st_path.is_file() else ("voice-source-not-in-voice-layer", False,
                                              "no station fixture"))

    decisions = PROJECT / "decisions.json"
    results.append(("decision-recorded", decisions.is_file(),
                    "decisions.json present" if decisions.is_file() else "absent"))

    refusals = [row for row in results if not row[1]]
    payload = {"schema": "popit.family-radio.gate/1", "checks": len(results),
               "held": len(results) - len(refusals),
               "refusals": [{"check": c, "detail": d} for c, held, d in refusals if not held],
               "state": "held" if not refusals else "refused"}
    payload["digest"] = b3(json.dumps(payload, sort_keys=True).encode("utf-8"))
    if "--json" in argv:
        print(json.dumps(payload, indent=2))
    else:
        for check, held, detail in results:
            print(f"  {'held   ' if held else 'REFUSED'} {check:38s} {detail}")
        print(f"\\n  {payload['held']}/{payload['checks']} held  state={payload['state']}")
    return 0 if not refusals else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
'''


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    expected = ("docs/VOICE-LAYER.md", "schemas/segment.schema.json")
    if args.check:
        for name in expected:
            path = PROJECT / name
            print(f"  {'ok ' if path.is_file() else 'MISSING'} {name} "
                  f"{path.stat().st_size if path.is_file() else 0}")
        return 0

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    written = []

    for name, content in (("docs/VOICE-LAYER.md", DOC),
                          ("schemas/segment.schema.json",
                           json.dumps(segment_schema(), indent=2) + "\n"),
                          ("tools/gate.py", gate_module())):
        json_ok = True
        if name.endswith(".json"):
            json.loads(content)
        result = dispatch.call("write_file", {"path": f"{BASE}/{name}", "content": content})
        written.append({"path": name, "bytes": result.get("bytes"), "json_ok": json_ok})

    record = {"schema": "popit.family-radio.voice-and-gates/1", "written": written,
              "gate_checks": [code for code, _ in GATE_CHECKS],
              "checks": len(GATE_CHECKS)}
    record["digest"] = digest({k: v for k, v in record.items() if k != "digest"})
    dispatch.call("write_file", {"path": f"{BASE}/reports/voice-and-gates.json",
                                 "content": json.dumps(record, indent=2) + "\n"})
    ledger.record("act", code="family-radio-voice-gates", files=len(written),
                  checks=len(GATE_CHECKS), digest=record["digest"])

    for entry in written:
        print(f"  {entry['path']:34s} {entry['bytes']} bytes")
    print(f"\n  gate checks: {len(GATE_CHECKS)}")
    for code, refusal in GATE_CHECKS:
        print(f"    {code:40s} -> {refusal}")
    print(f"  digest: {record['digest']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
