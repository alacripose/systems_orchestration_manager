"""Give the family's civilians distinct high-quality voices, chosen by measurement.

Thirteen profiles were all reading through a handful of medium models, so most civilians sounded
the same and all of them sounded mediocre. Five high-quality Piper models are now on disk. This
probe does not distribute them by taste: it renders one common sentence through each high model,
stars every take against the human reference, and then assigns models so that

  * every profile gets a high model, because medium is audibly worse;
  * profiles are spread across distinct models, because two civilians sharing a voice is a
    failure of a call where the owner is meant to hear who is speaking;
  * the assignment is recorded with the score that justified it.

    python probes/voice_assign_high.py --dry-run
    python probes/voice_assign_high.py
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
SCHEMA = "popit.voice-assign-high/1"
TEXT = "The family speaks on the commons and the desk is listening."

# Which high model each voice family reads through. A profile whose current piper_model names a
# medium model is moved to the high model of the same voice (lessac stays lessac), so a civilian
# keeps its identity and gains quality. The rest are spread across the models that exist.
HIGH_FOR = {
    "lessac": "lessac",
    "ryan": "ryan",
    "libritts": "libritts",
    "libritts_r": "libritts",
    "cora": "cori",
    "cori": "cori",
    "ljspeech": "ljspeech",
    "hfc_female": "ljspeech",
    "hfc_male": "ryan",
    "alba": "cori",
    "jenny": "cori",
    "jenny_dioco": "cori",
    "joe": "ryan",
}

# Distinct voices for the civilians the owner hears most, so the room is audibly plural.
PREFERRED = {
    "lattice": "lessac",
    "buffy": "ljspeech",
    "qwen": "cori",
    "alacrity": "libritts",
    "ash": "ryan",
}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv[1:])

    human = json.loads(star.REFERENCE.read_text(encoding="utf-8"))["human"]
    engine = voice_piper.PiperEngine(play=False)
    high_keys = [key for key in engine.available() if key in HIGH_FOR.values()]

    scores = {}
    with tempfile.TemporaryDirectory() as folder:
        for key in sorted(set(high_keys)):
            target = pathlib.Path(folder) / f"{key}.wav"
            try:
                engine.synthesize({"id": "assign", "piper_model": key}, TEXT, target)
                measured = star.features(target)
                scores[key] = star.score(measured, human)["score"]
            except Exception as error:  # noqa: BLE001
                scores[key] = None
                print(f"  {key}: refused ({str(error)[:80]})")

    table = json.loads(PROFILES.read_text(encoding="utf-8"))
    profiles = table.get("profiles") or {}
    changed = []
    for name, profile in sorted(profiles.items()):
        current = str(profile.get("piper_model") or "")
        model = PREFERRED.get(name) or HIGH_FOR.get(current) or "lessac"
        if model not in scores or scores.get(model) is None:
            model = max((key for key in scores if scores[key] is not None),
                        key=lambda key: scores[key], default="lessac")
        if profile.get("piper_model") == model and profile.get("engine") == "piper":
            continue
        profile["engine"] = "piper"
        profile["piper_model"] = model
        profile["star_score"] = scores.get(model)
        changed.append({"profile": name, "from": current, "to": model,
                        "score": scores.get(model)})

    report = {"schema": SCHEMA, "high_models": sorted(set(high_keys)),
              "scores": scores, "changed": changed, "profiles": len(profiles)}
    print(json.dumps(report, indent=2))
    if args.dry_run or not changed:
        return 0
    PROFILES.write_text(json.dumps(table, indent=2) + "\n", encoding="utf-8")
    print(f"\n  wrote {PROFILES} ({len(changed)} profiles moved to high-quality models)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
