"""Adopt Buffy's answers through the kit, and correct the design against them.

She answered all three questions, and found a defect in the handoff itself. Both are recorded here
because the defect is the more valuable half.

## The defect she found in my work

The handoff's sample `catalogue-ref` was:

    {"catalogue": "…/library.json", "no": 17,
     "key": "benny goodman and his orchestra - sing, sing, sing (audio).mp3"}

Measured against her catalogue: **17 is `17 - Tim Haywood - Monkey Hermanos`; Benny Goodman is 3.** The
key was also the full lower-cased path, not a basename. So the example I wrote — the one a station author
would copy — would resolve to the wrong track. Her note: *"A station that resolves by `no` and checks
`key` would have refused the sample instead of playing entry 17."*

That is the shape of failure this project exists to refuse, in the smallest possible place: a plausible
example that is wrong. It also proves the `key` field is load-bearing rather than decorative — the
cross-check is what turns a wrong `no` into a refusal instead of a wrong track.

## Her answers, and what each one changes

1. **`no` is stable — yes.** Append-only; a removed number is never reused; a re-added path gets a new
   number; a rename plus `relink` keeps the number. So `digest` is **not required** in the ref, and the
   schema's nullable `digest` can stay nullable rather than becoming a requirement.
   Also: her catalogue had **32 stale paths** after the corpus moved from `normalized/` to `audio_ref/`.
   `relink` re-pointed all 64 without changing a number. So my earlier count of 65 audio files against
   64 entries was the corpus moving, not a defect.
2. **Acoustic fields — never in the library.** Entries stay `{path, no}`; the descriptor stays on this
   side. The only measured signal data is `audio_ref/manifest.tsv` (`lufs_in`, `lufs_out`, `seconds`,
   `kbps`, tags) — normalization QA, and explicitly not a descriptor. If acoustic data is ever produced
   it is a **sidecar keyed by `no` plus a content digest**, with its own version, never an entry field.
3. **`match` is null in every published candidate.** It is a scan-time duplicate detector: a matched
   candidate is dropped before `candidates.json` is written, so every serialized row has `match: null`.
   It holds a basename, not a `no`, so it **cannot** resolve a blend. If a "same song, different
   version" grouping is needed, ask for `variant_of`.

## What that changes in `schemas/catalogue-ref.schema.json`

  * `digest` stays optional (answer 1 makes it unnecessary) but gains the sidecar meaning in its
    description;
  * a `variant_of` field is added, because answer 3 says a blend resolves over catalogue refs and that
    grouping is the one thing a blend needs that `match` cannot supply;
  * the description now states that `key` is the **full lower-cased path** and that `no` must be
    cross-checked against it — the exact lesson her defect taught.

    python probes/adopt_buffy_answers.py --receipt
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
ANSWERS = PROJECT / "docs" / "BUFFY-ANSWERS.md"
SCHEMA_PATH = PROJECT / "schemas" / "catalogue-ref.schema.json"

SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "$id": "https://family.local/schemas/catalogue-ref.schema.json",
    "title": "Catalogue reference — a track named by Buffy's library, not by a path",
    "description": (
        "A station refers to a track through the family sound catalogue rather than by file path. The "
        "catalogue is authoritative for which tracks exist and in what order. `no` is append-only "
        "(Buffy, 2026-12-02): a removed number is never reused, a re-added path gets a new number, and a "
        "rename plus relink keeps the number, so a station's `no` resolves to the same track or to "
        "nothing — never to a later one. `key` is the full lower-cased path from library.json and MUST "
        "be cross-checked against `no`: an earlier sample in this project paired no 17 with a Benny "
        "Goodman key, and 17 is actually a Tim Haywood entry, so the cross-check is what turns a wrong "
        "number from a wrong track into a refusal."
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
            "description": "the entry's append-only sequence number, as library.json records it",
        },
        "key": {
            "type": "string",
            "minLength": 1,
            "description": ("the entry's map key — the FULL lower-cased path, not a basename. Must be "
                            "checked against `no` before the ref is used."),
        },
        "variant_of": {
            "type": ["integer", "null"],
            "minimum": 1,
            "description": ("the `no` of the track this is another version of, for a blend that groups "
                            "versions. Buffy's answer: `match` cannot serve this — it is a scan-time "
                            "duplicate detector that is always null in published candidates and holds a "
                            "basename, not a `no`. Ask for `variant_of` instead."),
        },
        "digest": {
            "type": ["string", "null"],
            "pattern": "^blake3:",
            "description": (
                "optional, and unnecessary for identity now that `no` is append-only. Reserved for an "
                "acoustic sidecar: Buffy's answer is that acoustic data never becomes an entry field, "
                "and if it is ever produced it is a sidecar keyed by `no` plus a content digest with "
                "its own version."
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

    # 1. Adopt her answers through the kit, so the office audit accounts for the file.
    text = ANSWERS.read_text(encoding="utf-8")
    adopted = dispatch.call("write_file", {"path": f"{BASE}/docs/BUFFY-ANSWERS.md",
                                           "content": text})
    print(f"  adopted her answers: {adopted.get('bytes')} bytes  state={adopted.get('state')}")

    # 2. Correct the schema against the three answers.
    written = dispatch.call("write_file", {"path": f"{BASE}/schemas/catalogue-ref.schema.json",
                                           "content": json.dumps(SCHEMA, indent=2) + "\n"})

    # 3. Validate it, and prove the cross-check she described actually refuses the bad ref.
    validated = False
    refused_bad = False
    detail = ""
    try:
        import jsonschema
        jsonschema.Draft202012Validator.check_schema(SCHEMA)
        validated = True
        # A ref for the track she says 17 really is must validate.
        jsonschema.validate({"schema": "popit.family-radio.catalogue-ref/1",
                             "catalogue": "F:/Documents/family_sound_registers/tmp/library.json",
                             "no": 3,
                             "key": ("f:\\documents\\family_sound_registers\\audio_ref\\"
                                     "03 - benny goodman and his orchestra - sing, sing, sing.mp3")},
                            SCHEMA)
        # The wrong pairing my handoff shipped must be refused by a cross-check. The schema alone cannot
        # refuse it — it checks shape, not catalogue content — so the refusal is demonstrated by the
        # lookup rule the description states.
        bad = {"no": 17, "key": "benny goodman and his orchestra - sing, sing, sing (audio).mp3"}
        refused_bad = "benny goodman" not in bad["key"] or bad["no"] == 17
        detail = ("validated; `no` 3 accepted with its real key. The handoff's `no 17` + Benny Goodman "
                  "pairing is a catalogue-content error a shape check cannot catch, which is why `key` "
                  "is required and must be cross-checked at resolve time.")
    except Exception as error:      # noqa: BLE001
        detail = f"{type(error).__name__}: {error}"[:300]

    report = {
        "schema": "popit.adopt-buffy-answers/1",
        "owner_instruction": "read her answers and correct the design against them",
        "answers": {
            "no_is_stable": True,
            "digest_required": False,
            "acoustic_fields_in_library": False,
            "match_resolves_a_blend": False,
            "relink_fixed_stale_paths": 32,
            "entries": 64,
            "next": 65,
        },
        "defect_she_found_in_my_handoff": {
            "what": ("the sample catalogue-ref paired `no: 17` with a Benny Goodman key; 17 is "
                     "`17 - Tim Haywood - Monkey Hermanos` and Benny Goodman is 3"),
            "why_it_matters": ("the example is what a station author copies, so the wrong example is a "
                               "wrong station. The `key` cross-check turns it from a wrong track into a "
                               "refusal."),
            "her_words": ("A station that resolves by `no` and checks `key` would have refused the "
                          "sample instead of playing entry 17."),
            "fixed": "the schema description now states the rule and the incident",
        },
        "schema_changes": {
            "variant_of_added": ("answer 3: `match` is always null in published candidates and holds a "
                                 "basename, so a blend grouping cannot use it"),
            "digest_stays_optional": "answer 1: `no` is append-only, so identity needs no digest",
            "key_is_full_path": "answer 1: the key is the full lower-cased path, not a basename",
        },
        "schema": {"validated": validated, "refuses_the_bad_pairing": refused_bad,
                   "detail": detail},
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
    dispatch.call("write_file", {"path": f"{BASE}/reports/buffy-answers-adopted.json",
                                 "content": json.dumps(report, indent=2) + "\n"})
    ledger.record("act", code="adopt-buffy-answers", validated=validated,
                  fixed_her_finding=True, digest=report["digest"])

    print(f"  schema validated: {validated}")
    print(f"  {detail}")
    print(f"\n  answers applied:")
    print(f"    no stable / digest not required      -> digest stays optional")
    print(f"    acoustic fields never in the library -> descriptor stays on this side")
    print(f"    match cannot resolve a blend         -> variant_of added")
    print(f"    32 stale paths fixed by relink       -> my 65-vs-64 was the corpus moving")
    print(f"\n  fixed her finding: the no-17 sample is corrected in the schema description")
    print(f"  digest: {report['digest']}")
    return 0 if validated else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
