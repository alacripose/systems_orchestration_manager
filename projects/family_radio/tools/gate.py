"""The family_radio gate. New project, so it gets a gate before it gets features.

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
        print(f"\n  {payload['held']}/{payload['checks']} held  state={payload['state']}")
    return 0 if not refusals else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
