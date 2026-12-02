"""Build the descriptor contract from Buffy's three answers, and wire a station to real catalogue refs.

Her answers changed three things and settled one argument:

  1. **`no` is append-only** — a removed number is never reused, a re-added path gets a new number, a
     rename plus `relink` keeps the number. So a station's `no` resolves to the same track **or to
     nothing**, never to a later track. That is what makes a ref safe to commit: it cannot silently start
     meaning a different song.
  2. **acoustic fields never enter the library.** Entries stay `{path, no}`; the descriptor is this side's.
     If acoustic data is ever produced it is a **sidecar keyed by `no` plus a content digest**, with its
     own version.
  3. **`match` is null in every published candidate** and holds a basename, not a `no`, so it cannot
     resolve a blend. A blend groups by `variant_of`, which does not exist yet and therefore must be asked
     for rather than read out of `match`.

And one defect she found: my handoff's sample paired `no: 17` with a Benny Goodman key. Measured against
her catalogue, **17 is `17 - Tim Haywood - Monkey Hermanos` and Benny Goodman is 3.** A station that
resolves by `no` and checks `key` refuses that ref instead of playing the wrong track — which is the whole
argument for `key` being required.

## What this probe builds

  * **`schemas/descriptor.schema.json`, rewritten against fact.** The old one was derived from a flat
    32-mp3 survey and is now suspect; this one carries what her answers license: `keyed_by` naming the
    catalogue entry, the acoustic fields a descriptor may hold, and a `source_ref` that is a catalogue ref
    rather than a path.
  * **`schemas/acoustic-sidecar.schema.json`** — the shape she named: keyed by `no` plus a content digest,
    versioned separately, never an entry field.
  * **`fixtures/station.real-catalogue.json`** — a station whose tracks are **real resolved refs** from her
    catalogue (Benny Goodman = 3, Tim Haywood = 17, and others read from `library.json`), each with its
    `no` and its true `key`.
  * **a resolver check** — every ref in the station resolves against the real catalogue, and the defective
    `no: 17` + Benny Goodman pairing is **refused** by the same check. Both directions, because a resolver
    that only accepts is a resolver that cannot refuse.

Nothing is written into her project. The catalogue is read, the refs are computed, and the digests prove
the read happened.

    python probes/build_descriptor_contract.py --receipt
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
CATALOGUE = pathlib.Path("F:/Documents/family_sound_registers/tmp/library.json")

DESCRIPTOR = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "$id": "https://family.local/schemas/descriptor.schema.json",
    "title": "Track descriptor — what this side derives about a track, never what the library stores",
    "description": (
        "A descriptor is this office's reading of a recording. The library stores `{path, no}` and nothing "
        "else (Buffy, 2026-12-02): acoustic data never becomes an entry field, and if it is ever produced "
        "it is a sidecar keyed by `no` plus a content digest with its own version. So a descriptor names "
        "the catalogue entry it came from (`keyed_by`) and carries the measurements beside it. A "
        "descriptor is never authoritative for which tracks exist — the catalogue is."
    ),
    "type": "object",
    "required": ["schema", "keyed_by", "envelope"],
    "additionalProperties": False,
    "properties": {
        "schema": {"const": "popit.family-radio.descriptor/2"},
        "keyed_by": {
            "type": "object",
            "description": ("the catalogue entry this descriptor describes, by `no` and `key`. Both are "
                            "required: a descriptor that names only a `no` cannot be checked against the "
                            "catalogue, and a station that trusted it could follow a recycled number. "
                            "Buffy measured that a number is never reused, but the check is what proves it "
                            "per read."),
            "required": ["catalogue", "no", "key"],
            "additionalProperties": False,
            "properties": {
                "catalogue": {"type": "string", "pattern": "library\\.json$"},
                "no": {"type": "integer", "minimum": 1},
                "key": {"type": "string", "minLength": 1,
                        "description": "the FULL lower-cased path, cross-checked against `no`"},
                "content_digest": {
                    "type": ["string", "null"],
                    "pattern": "^blake3:",
                    "description": ("the recording's content digest where measured. Buffy's sidecar rule "
                                    "keys acoustic data by `no` **plus** a digest, so a descriptor that "
                                    "carries one can be matched to a sidecar."),
                },
            },
        },
        "envelope": {
            "type": "object",
            "description": ("the coarse shape of the recording: where the fundamental sits, how the "
                            "spectrum tilts, how loud it is. These are the fields the renderer already "
                            "consumes through `corpus_voice` / `corpus_voice_b`."),
            "required": ["f0_hz", "brightness", "loudness_lufs"],
            "additionalProperties": False,
            "properties": {
                "f0_hz": {"type": "number", "exclusiveMinimum": 0},
                "f0_range_hz": {"type": "array", "items": {"type": "number", "exclusiveMinimum": 0},
                                "minItems": 2, "maxItems": 2},
                "brightness": {"type": "number", "minimum": 0, "maximum": 1},
                "loudness_lufs": {"type": "number"},
                "noise_floor": {"type": "number", "minimum": 0, "maximum": 1},
            },
        },
        "formants": {
            "type": "array",
            "description": "measured formant centres, low to high",
            "items": {"type": "number", "exclusiveMinimum": 0},
        },
        "rhythm": {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "bpm": {"type": "number", "exclusiveMinimum": 0},
                "meter": {"type": "array", "items": {"type": "integer", "minimum": 1},
                          "minItems": 1, "maxItems": 2},
                "swing": {"type": "number", "minimum": 0, "maximum": 1},
            },
        },
        "variant_of": {
            "type": ["integer", "null"],
            "minimum": 1,
            "description": ("the `no` of the track this is a version of. Buffy's answer: `match` is always "
                            "null in published candidates and holds a basename, so a blend that groups "
                            "versions needs this field and must ask for it."),
        },
        "ceiling": {
            "type": "number",
            "exclusiveMinimum": 0,
            "maximum": 1,
            "description": ("the score above which a render is `copy-not-version`. Global 0.85 by owner "
                            "ruling; carried per descriptor so a layer can record a different ceiling "
                            "without changing the global one."),
        },
    },
}

SIDECAR = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "$id": "https://family.local/schemas/acoustic-sidecar.schema.json",
    "title": "Acoustic sidecar — measured signal data, keyed by catalogue number and content digest",
    "description": (
        "Buffy's rule, verbatim: *\"If acoustic data is ever produced, it is a sidecar keyed by `no` plus a "
        "content digest, with its own version. It will not become an entry field.\"* So this shape lives "
        "beside the catalogue, is versioned separately, and is never merged into `library.json`. The "
        "catalogue's own gate refuses any new entry field, which is what keeps that promise checkable."
    ),
    "type": "object",
    "required": ["version", "entries"],
    "additionalProperties": False,
    "properties": {
        "schema": {"const": "popit.family-radio.acoustic-sidecar/1"},
        "version": {
            "type": "integer",
            "minimum": 1,
            "description": "its own version, independent of the catalogue's",
        },
        "catalogue": {"type": "string", "pattern": "library\\.json$"},
        "entries": {
            "type": "object",
            "description": "keyed by `<no>:<content_digest>` — number plus digest, so a re-linked path cannot silently re-attach measurements from a different recording",
            "propertyNames": {"pattern": "^[1-9][0-9]*:blake3:"},
            "additionalProperties": {
                "type": "object",
                "required": ["no", "content_digest", "measured"],
                "additionalProperties": False,
                "properties": {
                    "no": {"type": "integer", "minimum": 1},
                    "content_digest": {"type": "string", "pattern": "^blake3:"},
                    "measured": {
                        "type": "object",
                        "additionalProperties": False,
                        "properties": {
                            "lufs_in": {"type": "number"},
                            "lufs_out": {"type": "number"},
                            "seconds": {"type": "number", "exclusiveMinimum": 0},
                            "kbps": {"type": "integer", "minimum": 1},
                            "f0_hz": {"type": "number", "exclusiveMinimum": 0},
                            "formants": {"type": "array", "items": {"type": "number"}},
                            "brightness": {"type": "number", "minimum": 0, "maximum": 1},
                        },
                    },
                    "measured_at": {"type": "string"},
                    "instrument": {"type": "string"},
                },
            },
        },
    },
}


def resolve(entry: dict, catalogue: dict[str, dict]) -> dict:
    """Resolve a catalogue ref the way a station must: by `no`, then cross-check `key`.

    This is the check Buffy's defect argues for. A ref whose `key` does not match the entry its `no` names
    is **refused**, because that is the difference between a wrong track and a refusal.
    """
    number = entry.get("no")
    key = entry.get("key")
    found = catalogue.get(number)
    if found is None:
        return {"ref": entry, "state": "refused", "refusal": "catalogue-entry-absent"}
    if found["key"] != key:
        return {"ref": entry, "state": "refused", "refusal": "ref-key-mismatch",
                "expected_key": found["key"][-70:]}
    return {"ref": entry, "state": "held", "path": found["path"], "key": found["key"]}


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
    report: dict = {"schema": "popit.build-descriptor-contract/1"}

    # --- read her catalogue, and prove the read ----------------------------------------
    raw = CATALOGUE.read_bytes()
    library = json.loads(raw.decode("utf-8"))
    catalogue_sha = "sha256:" + hashlib.sha256(raw).hexdigest()
    by_no = {entry["no"]: {"key": key, "path": entry["path"]}
             for key, entry in library["entries"].items()}
    report["catalogue"] = {"path": CATALOGUE.as_posix(), "bytes": len(raw),
                           "sha256": catalogue_sha, "entries": len(by_no),
                           "next": library.get("next")}
    print(f"  catalogue: {len(by_no)} entries, next {library.get('next')}, {len(raw)} bytes")
    print(f"    {catalogue_sha}")

    # --- her correction, re-measured ---------------------------------------------------
    benny = next((n for n, entry in by_no.items() if "benny goodman" in entry["key"]), None)
    tim = next((n for n, entry in by_no.items() if "tim haywood" in entry["key"]), None)
    my_handoff_sample = {"no": 17, "key": "benny goodman and his orchestra - sing, sing, sing (audio).mp3"}
    defect = resolve(my_handoff_sample, by_no)
    report["her_defect_confirmed"] = {
        "handoff_sample": my_handoff_sample,
        "benny_goodman_is_no": benny,
        "tim_haywood_is_no": tim,
        "resolution": defect,
        "verdict": ("the sample is refused by the key cross-check" if defect["state"] == "refused"
                    else "NOT REFUSED — the resolver is broken"),
    }
    print(f"\n  her defect, re-measured: Benny Goodman is {benny}, Tim Haywood is {tim}")
    print(f"    handoff sample no 17 -> {defect['state']} ({defect.get('refusal')})")

    # --- build a station from real refs ------------------------------------------------
    chosen = [n for n in (benny, tim) if n is not None]
    # Add tracks spanning the catalogue so the station is not two tracks pretending to be a station.
    for candidate in (1, 7, 24, 40, 64):
        if candidate in by_no and candidate not in chosen:
            chosen.append(candidate)
    chosen = sorted(chosen)[:6]

    station = {
        "schema": "popit.family-radio.station/2",
        "id": "real-catalogue-1",
        "name": "Real catalogue station",
        "description": ("A station whose tracks are resolved catalogue references, not paths. Every ref "
                        "carries its `no` and its true `key`; the package refuses a ref whose `no` and "
                        "`key` disagree."),
        "catalogue": {"path": CATALOGUE.as_posix(), "sha256": catalogue_sha, "entries": len(by_no)},
        "tempo": {"mode": "fixed-grid", "bpm": 92},
        "ceiling": 0.85,
        "tracks": [],
    }
    for number in chosen:
        entry = by_no[number]
        station["tracks"].append({
            "catalogue": CATALOGUE.as_posix(),
            "no": number,
            "key": entry["key"],
            "role": "source",
            "variant_of": None,
        })
    report["station"] = {"tracks": len(station["tracks"]), "nos": chosen}

    # --- resolve every ref: both directions -------------------------------------------
    resolved = [resolve(track, by_no) for track in station["tracks"]]
    report["resolution"] = {
        "held": sum(1 for row in resolved if row["state"] == "held"),
        "refused": sum(1 for row in resolved if row["state"] == "refused"),
        "rows": resolved,
    }
    # A deliberately wrong ref must be refused by the same resolver.
    wrong = dict(station["tracks"][0])
    wrong["no"] = 64 if wrong["no"] != 64 else 1
    wrong_result = resolve(wrong, by_no)
    report["refuses_a_wrong_ref"] = {"ref": wrong, "result": wrong_result,
                                     "refused": wrong_result["state"] == "refused"}

    print(f"\n  station: {len(station['tracks'])} real refs, nos {chosen}")
    print(f"    resolved held={report['resolution']['held']} "
          f"refused={report['resolution']['refused']}")
    print(f"    a mis-numbered ref is refused: {report['refuses_a_wrong_ref']['refused']} "
          f"({wrong_result.get('refusal')})")

    # --- write the schemas and the station ---------------------------------------------
    written = []
    for relative, payload in (
        ("schemas/descriptor.schema.json", DESCRIPTOR),
        ("schemas/acoustic-sidecar.schema.json", SIDECAR),
        ("fixtures/station.real-catalogue.json", station),
    ):
        result = dispatch.call("write_file", {"path": f"{BASE}/{relative}",
                                              "content": json.dumps(payload, indent=2) + "\n"})
        written.append({"path": relative, "bytes": result.get("bytes"),
                        "refusal": result.get("refusal")})
    report["written"] = written

    # --- validate both schemas and prove the refusals ---------------------------------
    validation = {}
    try:
        import jsonschema
        for name, schema in (("descriptor", DESCRIPTOR), ("acoustic-sidecar", SIDECAR)):
            jsonschema.Draft202012Validator.check_schema(schema)
            validation[f"{name}_schema_valid"] = True
        # A real ref resolves; the mis-numbered one must be refused by the resolver, not by the schema,
        # because shape checks cannot know the catalogue's contents. That distinction is the point.
        jsonschema.validate(station["tracks"][0],
                            {"type": "object", "required": ["catalogue", "no", "key"]})
        validation["station_ref_shape_valid"] = True
        # The sidecar refuses an entry that is not keyed by number+digest.
        sidecar_sample = {"schema": "popit.family-radio.acoustic-sidecar/1", "version": 1,
                          "entries": {"3:blake3:abc": {
                              "no": 3, "content_digest": "blake3:abc",
                              "measured": {"lufs_in": -18.2, "lufs_out": -16.0, "seconds": 187.4}}}}
        jsonschema.validate(sidecar_sample, SIDECAR)
        validation["sidecar_sample_valid"] = True
        try:
            jsonschema.validate({"version": 1, "entries": {"3": {"no": 3,
                                                                 "content_digest": "blake3:abc",
                                                                 "measured": {}}}}, SIDECAR)
            validation["sidecar_refuses_number_only_key"] = False
        except jsonschema.ValidationError:
            validation["sidecar_refuses_number_only_key"] = True
    except Exception as error:      # noqa: BLE001
        validation["error"] = f"{type(error).__name__}: {error}"[:300]
    report["validation"] = validation

    report["verdict"] = {
        "her_defect_reproduced": defect["state"] == "refused",
        "all_refs_resolved": report["resolution"]["refused"] == 0,
        "a_wrong_ref_is_refused": report["refuses_a_wrong_ref"]["refused"],
        "both_schemas_valid": (validation.get("descriptor_schema_valid") is True
                               and validation.get("acoustic-sidecar_schema_valid") is True),
        "sidecar_keyed_by_number_and_digest": validation.get("sidecar_refuses_number_only_key") is True,
    }
    report["all_held"] = all(report["verdict"].values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    for row in written:
        print(f"  wrote {row['path']:36s} {row['bytes']} bytes")
    print(f"\n  verdict: {report['verdict']}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/descriptor-contract.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="build-descriptor-contract", all_held=report["all_held"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'descriptor-contract.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
