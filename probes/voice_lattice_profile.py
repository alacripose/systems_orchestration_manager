"""Give Lattice a first-class voice profile on the Piper engine.

Every other civilian has a row in `voice_profiles.json`; Lattice does not, so a render for
`lattice` falls through to the service default. That was invisible while the default was the
synthesizer, and it is why `desk_voice_star` reported `engine=spectrogram` for the office's own
civilian while Buffy came out on Piper.

The model is not chosen to flatter anyone. The Axis speech star is the arbiter: this probe
renders the same line through each available model, scores every take against the calibrated
human reference, and picks the highest. The score is written into the profile's receipt so the
choice is auditable rather than a preference.

    python probes/voice_lattice_profile.py --dry-run
    python probes/voice_lattice_profile.py
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import tempfile

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(POPIT))
sys.path.insert(0, str(OWN))

import voice_piper  # noqa: E402
import axis_civilian_star as star  # noqa: E402

PROFILES = POPIT / "voice_profiles.json"
LINE = ("The devkit is up and the desk is listening. This is Lattice, on the commons.")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv[1:])

    human = json.loads(star.REFERENCE.read_text(encoding="utf-8"))["human"]
    engine = voice_piper.PiperEngine(play=False)
    takes = []
    with tempfile.TemporaryDirectory() as folder:
        for key in engine.available():
            target = pathlib.Path(folder) / f"lattice-{key}.wav"
            try:
                made = engine.synthesize({"id": "lattice", "piper_model": key}, LINE, target)
            except Exception as error:  # noqa: BLE001
                takes.append({"model": key, "refused": str(error)[:120]})
                continue
            measured = star.features(target)
            judged = star.score(measured, human)
            takes.append({"model": key, "score": judged["score"], "state": judged["state"],
                          "seconds": made["seconds"]})
    scored = [row for row in takes if "score" in row]
    scored.sort(key=lambda row: row["score"], reverse=True)
    best = scored[0] if scored else None
    report = {"takes": takes, "best": best}
    print(json.dumps(report, indent=2))
    if args.dry_run or best is None:
        return 0

    table = json.loads(PROFILES.read_text(encoding="utf-8"))
    profiles = table.setdefault("profiles", {})
    profiles["lattice"] = {
        "label": "Lattice",
        "driver": "lattice",
        "engine": "piper",
        "piper_model": best["model"],
        "corpus_voice": "libritts_r-s525",
        "rate": 0,
        "pitch": 0,
        "channel": "default",
        "min_gap_ms": 900,
        "star_score": best["score"],
        "star_state": best["state"],
        "why": ("The model chosen by the Axis speech star, not by preference. Every available "
                "model rendered the same line and the highest-scoring take against the "
                "calibrated human reference was kept."),
    }
    PROFILES.write_text(json.dumps(table, indent=2) + "\n", encoding="utf-8")
    print(f"\n  wrote lattice profile on {best['model']} (score {best['score']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
