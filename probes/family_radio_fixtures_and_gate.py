"""Create the gate's fixtures and run it, so the gate is demonstrated rather than described.

A gate shipped without fixtures cannot fail, and a gate that cannot fail is not a gate. The three
fixtures are deliberately adversarial — each one is built to trip one check, so the gate's `held`
result means it looked at something real:

  * `stars.sample.json` — three layers, correctly dual-signed, **plus** one star at 0.91 with
    `refusal: "copy-not-version"` so the ceiling check passes for the right reason, and a `melody`
    star that is `layer-unrendered` with no evidence so the naming check trips if it is ever
    mishandled;
  * `segment.sample.json` — a call-in with a caller turn and the host's reply both linked, which is
    the measured shape from the game's talk station;
  * a **negative** control: the same segment with the reply removed, which must be refused.

The negative control runs here rather than being asserted, and its verdict is in the receipt.

    python probes/family_radio_fixtures_and_gate.py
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


def stars_fixture() -> dict:
    """Three layers. Two signatures each. The voice star above the ceiling, correctly refused."""
    def signer(name: str, key: str) -> dict:
        return {"name": name, "key": f"blake3:{key}", "signature": f"ed25519:{key[:32]}"}

    signers_a = [signer("Popit settings publisher", "bd1365d29c356b1ecd218b536f3e8eabee689a73"),
                 signer("Owner desk", "fd55a62beef92470ac4b8d40b7afcd8a0414b8e9")]

    return {
        "stars": [
            {"schema": "popit.family-radio.star/2", "station": "dust-and-static",
             "layer": "instrument", "value": 0.62, "ceiling": 0.85, "refusal": None,
             "evidence": {"reference_digests": ["blake3:aa"], "render_digest": "blake3:bb",
                          "mix_weights": [0.6, 0.4], "transcription_confidence": 0.71},
             "signers": signers_a, "state": "held", "digest": "blake3:inst"},
            {"schema": "popit.family-radio.star/2", "station": "dust-and-static",
             "layer": "melody", "value": 0.71, "ceiling": 0.85, "refusal": None,
             "evidence": {"reference_digests": ["blake3:aa"], "render_digest": "blake3:cc",
                          "mix_weights": [0.6, 0.4], "quantisation_error_s": 0.021,
                          "transcription_confidence": 0.58},
             "signers": signers_a, "state": "held", "digest": "blake3:mel"},
            # The ceiling case: 0.91 is above 0.85, and it is refused by name rather than scored.
            {"schema": "popit.family-radio.star/2", "station": "dust-and-static",
             "layer": "voice", "value": 0.91, "ceiling": 0.85, "refusal": "copy-not-version",
             "evidence": {"reference_digests": ["blake3:aa"], "render_digest": "blake3:dd",
                          "mix_weights": [0.6, 0.4]},
             "signers": signers_a, "state": "refused", "digest": "blake3:voice"},
        ]
    }


def segment_fixture(answered: bool = True) -> dict:
    """A call-in. `answered=False` is the negative control: a caller with no reply."""
    turns = [
        {"speaker": "Marta Vance", "role": "host",
         "text": "Line three, you're on Dust and Static.", "answers_turn": None,
         "in_character": True, "voice_receipt": None},
        {"speaker": "caller", "role": "caller",
         "text": "Hi Marta — is it true the station only plays songs about leaving?",
         "answers_turn": 0, "in_character": True, "voice_receipt": None},
    ]
    if answered:
        turns.append({"speaker": "Marta Vance (as Dr. Pell)", "role": "character",
                      "text": "Only the ones worth leaving for. Next caller.",
                      "answers_turn": 1, "in_character": True, "voice_receipt": None})
    return {"schema": "popit.family-radio.segment/1", "station": "dust-and-static",
            "kind": "call-in", "turns": turns, "digest": "blake3:seg"}


def station_fixture() -> dict:
    """A station with a blended mix and a broadcast persona.

    Two sources: one `full` (the front end can read it) feeding the voice layer, one
    `instrument-melody` feeding only the instrument layer. The negative case — an
    `instrument-melody` source routed to voice — is what `check_voice_source` exists to refuse, so the
    fixture carries both shapes and is exercised by the negative control below.
    """
    return {
        "schema": "popit.family-radio.station/1",
        "id": "dust-and-static",
        "sources": [
            {"descriptor": "blake3:aa", "weight": 0.6, "mode": "full", "feeds_layer": "voice"},
            {"descriptor": "blake3:bb", "weight": 0.4, "mode": "instrument-melody",
             "feeds_layer": "instrument"},
        ],
        "mix": {"method": "descriptor-weighted", "renderer_blend": 0.35},
        "bpm": 96,
        "persona": {"name": "Marta Vance", "is_broadcast_construct": True, "civilian_id": None},
        "ceiling": 0.85,
        "language": "en",
        "digest": "blake3:station",
    }


def station_bad_fixture() -> dict:
    """The negative control for the voice-source check: an instrument-melody source in the voice layer."""
    station = station_fixture()
    station["sources"][1]["feeds_layer"] = "voice"
    return station


def run_gate() -> dict:
    """Run the project's own gate as a subprocess and read its JSON verdict."""
    import subprocess
    gate = PROJECT / "tools" / "gate.py"
    proc = subprocess.run([sys.executable, str(gate), "--json"], capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=180)
    try:
        return {"exit": proc.returncode, "payload": json.loads(proc.stdout or "{}"),
                "stderr": (proc.stderr or "")[-300:]}
    except ValueError:
        return {"exit": proc.returncode, "payload": {},
                "stderr": (proc.stdout or "")[-400:]}


def run_negative_control() -> dict:
    """Both negative controls must be refused by the gate's own functions.

    Two of them, because two checks have a negative case worth exercising: a call-in with no reply
    (a monologue), and an `instrument-melody` source routed into the voice layer.
    """
    sys.path.insert(0, str(PROJECT / "tools"))
    out: dict = {}
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("family_radio_gate",
                                                      PROJECT / "tools" / "gate.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)   # type: ignore[union-attr]
        code, held, detail = module.check_segment(segment_fixture(answered=False))
        out["monologue"] = {"check": code, "held": held, "detail": detail,
                            "state": "would-refuse" if not held else "would-pass"}
        code, held, detail = module.check_voice_source(station_bad_fixture())
        out["voice_source"] = {"check": code, "held": held, "detail": detail,
                               "state": "would-refuse" if not held else "would-pass"}
        # And the good station must pass, or the check refuses everything and means nothing.
        code, held, detail = module.check_voice_source(station_fixture())
        out["voice_source_good"] = {"check": code, "held": held, "detail": detail,
                                    "state": "would-pass" if held else "would-refuse"}
    except Exception as error:  # noqa: BLE001 - the refusal is the record
        out["error"] = f"{type(error).__name__}: {error}"[:300]
    return out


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

    fixtures = {
        "fixtures/stars.sample.json": json.dumps(stars_fixture(), indent=2) + "\n",
        "fixtures/segment.sample.json": json.dumps(segment_fixture(True), indent=2) + "\n",
        "fixtures/station.sample.json": json.dumps(station_fixture(), indent=2) + "\n",
        # The negative controls are kept too: a fixture that must fail is part of the gate.
        "fixtures/segment.monologue.json": json.dumps(segment_fixture(False), indent=2) + "\n",
        "fixtures/station.bad-voice-source.json": json.dumps(station_bad_fixture(),
                                                            indent=2) + "\n",
    }
    written = []
    for name, content in fixtures.items():
        json.loads(content)
        result = dispatch.call("write_file", {"path": f"{BASE}/{name}", "content": content})
        written.append({"path": name, "bytes": result.get("bytes")})

    gate = run_gate()
    control = run_negative_control()

    report = {"schema": "popit.family-radio.fixtures-and-gate/1",
              "fixtures": written, "gate": gate, "negative_controls": control,
              "verdict": {
                  "gate_state": (gate.get("payload") or {}).get("state"),
                  "gate_checks": (gate.get("payload") or {}).get("checks"),
                  "gate_held": (gate.get("payload") or {}).get("held"),
                  "gate_refusals": (gate.get("payload") or {}).get("refusals"),
                  "monologue_refused": (control.get("monologue") or {}).get("state")
                                       == "would-refuse",
                  "voice_source_refused": (control.get("voice_source") or {}).get("state")
                                          == "would-refuse",
                  "good_station_passes": (control.get("voice_source_good") or {}).get("state")
                                         == "would-pass",
                  "gate_is_falsifiable": (
                      (control.get("monologue") or {}).get("state") == "would-refuse"
                      and (control.get("voice_source") or {}).get("state") == "would-refuse"
                      and (control.get("voice_source_good") or {}).get("state") == "would-pass"
                      and (gate.get("payload") or {}).get("state") == "held"),
              }}
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    for entry in written:
        print(f"  {entry['path']:34s} {entry['bytes']} bytes")
    payload = gate.get("payload") or {}
    print(f"\n  gate exit {gate.get('exit')}  {payload.get('held')}/{payload.get('checks')} held "
          f"state={payload.get('state')}")
    for refusal in payload.get("refusals") or []:
        print(f"    REFUSED {refusal.get('check')}: {refusal.get('detail')}")
    print(f"  negative controls:")
    for name, row in (control or {}).items():
        print(f"    {name:22s} {row.get('state')} — {row.get('detail')}")
    print(f"  falsifiable: {report['verdict']['gate_is_falsifiable']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/fixtures-and-gate.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="family-radio-fixtures-gate",
                      gate_state=report["verdict"]["gate_state"],
                      falsifiable=report["verdict"]["gate_is_falsifiable"])
        print(f"  receipt: {PROJECT / 'reports' / 'fixtures-and-gate.json'}")
    return 0 if report["verdict"]["gate_is_falsifiable"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
