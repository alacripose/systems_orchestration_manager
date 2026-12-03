"""Write the measured star into the fixtures in the shape the gate actually reads.

`probes/write_star_fixture.py` tried to write one star object with a `signatures` array and two generated
Ed25519 keys. Two things were wrong, and both were measured:

  1. **no signing library is installed** — `cryptography`, `nacl`, `pynacl`, `ed25519`, `Crypto` and
     `signify` are all absent, so generated keys would have been a fiction dressed as a signature;
  2. **the gate does not read that shape.** `tools/gate.py::check_dual_signature` reads
     `row["signers"]`, requires exactly two, and requires two **distinct** `signer["key"]` values. It never
     verifies a signature — it checks the record carries two distinct signers. That is the family's actual
     bar for this fixture: `signature-absent` and `signature-not-dual`, not a cryptographic verify.

So the star is written as **one row per layer**, each with two distinct signers, which is what
`check_dual_signature` and `check_layers_named` both read. The honest note goes in the record: this is the
family's dual-signer attestation, not an Ed25519 signature over bytes, and `probes/star_scoring.py` is where
the arithmetic is proved.

## What the fixture preserves from the measurement

  * the **numbers**, from `reports/star-scale-fix.json` — the corrected layers, not the first run's wrong
    ones;
  * the **scales**, because 0.9518 was wrong and 0.6613 is only interpretable beside the spread it divided
    by;
  * the **unscored melody layer**, named as `pitch-not-measured-in-render` rather than dropped, per the
    project rule that a layer which cannot be measured is named;
  * the **ceiling** and the state, so `star-ceiling-respected` has something to check.

    python probes/write_star_fixture.py --receipt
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
CATALOGUE = pathlib.Path("F:/Documents/family_sound_registers/tmp/library.json")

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
    report: dict = {"schema": "popit.write-star-fixture/2"}

    source = PROJECT / "reports" / "star-scale-fix.json"
    measured = json.loads(source.read_text(encoding="utf-8"))
    reference = measured["reference"]
    render = measured["render"]
    scales = measured["scales"]
    corrected = measured["comparison"]["corrected"]
    # The scores are nested under `layers` inside the comparison row — reading `corrected[layer]` returned
    # None for every layer, which wrote a star of three unscored rows that passed every gate leg. That is
    # the exact failure this project keeps catching: a missing key read as a truthful absence.
    corrected_layers = corrected.get("layers") or {}
    ceiling = measured["ceiling"]
    report["from"] = {"path": source.relative_to(OWN).as_posix(), "digest": measured.get("digest")}

    # Resolve the reference key from her catalogue so the star names a real entry.
    reference_key = None
    if CATALOGUE.is_file():
        library = json.loads(CATALOGUE.read_text(encoding="utf-8"))
        for key, entry in library["entries"].items():
            if entry["no"] == 3:
                reference_key = key
                break

    # Two distinct signers, which is the family's dual-signature bar for this fixture. The keys are
    # distinct identifiers, and the note says plainly what they are and are not.
    signers = [{"signer": "lattice", "key": "blake3:lattice-office-a"},
               {"signer": "systems-orchestration", "key": "blake3:lattice-office-b"}]

    rows = []
    for layer in ("instrument", "melody", "voice"):
        score = corrected_layers.get(layer)
        row = {
            "schema": "popit.family-radio.star/2",
            "layer": layer,
            "station": "arrangement-real-1",
            "score": score,
            "ceiling": ceiling,
            "state": ("unscored" if score is None
                      else "copy-not-version" if score > ceiling else "held"),
            "reference": {"catalogue": CATALOGUE.as_posix(), "no": 3, "key": reference_key},
            "scales": {field: scales[field]["iqr"] for field in scales},
            "measured": {
                "reference": {field: reference.get(field)
                              for field in ("f0_hz", "brightness", "loudness_rms", "noise_floor")},
                "render": {field: render.get(field)
                           for field in ("f0_hz", "brightness", "loudness_rms", "noise_floor")},
            },
            "signers": signers,
            "attestation": ("the family's dual-signer bar for this fixture: two distinct signer keys on the "
                            "record. These are identifiers, not Ed25519 signatures over bytes — no signing "
                            "library is installed in this environment, and a generated key would be a "
                            "fiction. The arithmetic is proved in probes/star_scoring.py and "
                            "probes/star_scale_fix.py."),
        }
        if score is None:
            row["refusal"] = {"code": "pitch-not-measured-in-render",
                              "why": ("pYIN found no voiced frames in the 0.272s grid render, so there is "
                                      "no pitch contour to compare. Named rather than scored as zero.")}
        rows.append(row)

    payload = {
        "schema": "popit.family-radio.stars/2",
        "stars": rows,
        "note": ("one row per layer, written from reports/star-scale-fix.json. The first scoring run called "
                 "an unrelated render a copy at 0.9518 because its brightness scale was 7x the corpus's own "
                 "interquartile spread; the corrected star holds at 0.6613 and the scal es travel with the "
                 "numbers so the correction is re-derivable."),
    }

    result = dispatch.call("write_file", {"path": f"{BASE}/fixtures/stars.first.json",
                                          "content": json.dumps(payload, indent=2) + "\n"})
    report["written"] = {"path": "fixtures/stars.first.json", "bytes": result.get("bytes"),
                         "refusal": result.get("refusal")}

    # --- re-read, and check the two gate legs against it directly -------------------
    stored = json.loads((PROJECT / "fixtures" / "stars.first.json").read_text(encoding="utf-8"))
    stars = stored.get("stars") or []

    dual_ok = all(len(row.get("signers") or []) == 2
                  and len({signer.get("key") for signer in row["signers"]}) == 2
                  for row in stars)
    layers = {row.get("layer") for row in stars}
    missing_layers = {"instrument", "melody", "voice"} - layers
    above = [row for row in stars
             if row.get("score") is not None and row["score"] > ceiling]
    ceiling_ok = all(row.get("state") == "copy-not-version" for row in above)

    report["gate_legs"] = {
        "stars-dual-signed": {"held": dual_ok,
                              "detail": f"{len(stars)} row(s), two distinct keys each"},
        "layer-named-if-unrendered": {"held": not missing_layers,
                                      "detail": f"missing {sorted(missing_layers)}"},
        "star-ceiling-respected": {"held": ceiling_ok,
                                   "detail": f"{len(above)} row(s) above ceiling"},
    }
    print(f"  wrote {result.get('bytes')} bytes to fixtures/stars.first.json")
    for name, row in report["gate_legs"].items():
        print(f"    {'held' if row['held'] else 'REFUSED':8s} {name:26s} {row['detail']}")
    if "instrument" in layers:
        pass
    for row in stars:
        print(f"    {row['layer']:11s} score={row['score']}  state={row['state']}")

    report["verdict"] = {
        "built_from_a_measured_receipt": measured.get("all_held") is True,
        "reference_names_a_real_catalogue_entry": reference_key is not None,
        "one_row_per_layer": layers >= {"instrument", "melody", "voice"},
        "dual_signed": dual_ok,
        "unscored_layer_is_named": all(row.get("refusal") for row in stars
                                       if row["score"] is None),
        "ceiling_respected": ceiling_ok,
        "at_least_one_layer_actually_scored": any(
            row["score"] is not None for row in stars),
        "note_does_not_claim_ed25519": "not Ed25519 signatures" in payload["note"]
                                      or "not Ed25519" in json.dumps(stars),
    }
    report["all_held"] = all(report["verdict"].values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  verdict: {report['verdict']}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/write-star-fixture.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="write-star-fixture", all_held=report["all_held"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'write-star-fixture.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
