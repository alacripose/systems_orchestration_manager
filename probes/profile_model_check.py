"""Check that every family voice profile resolves to a Piper model that is on disk.

`voice_piper.PiperEngine.resolve` takes a profile and answers which model reads it. Every
profile in `voice_profiles.json` must resolve, because a profile that cannot resolve is a
civilian who cannot speak: `piper-voice-unnamed` or `piper-voice-unknown` at render time.

The probe runs the resolver over the real profile table rather than over synthetic dicts, so a
profile that names only a speaker id (`libritts_r-s450`) is exercised as the desk will see it.

    python probes/profile_model_check.py
"""
from __future__ import annotations

import json
import pathlib
import sys

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
sys.path.insert(0, str(POPIT))

import voice_piper  # noqa: E402

SCHEMA = "popit.profile-model-check/1"
PROFILES = POPIT / "voice_profiles.json"


def main() -> int:
    table = json.loads(PROFILES.read_text(encoding="utf-8"))
    profiles = table.get("profiles") or {}
    engine = voice_piper.PiperEngine(play=False)
    rows, resolved, failed = [], 0, 0
    for name, profile in sorted(profiles.items()):
        row = {"profile": name, "engine": profile.get("engine"),
               "corpus_voice": profile.get("corpus_voice"),
               "piper_model": profile.get("piper_model")}
        try:
            key, model = engine.resolve({"id": name, **profile})
            row["model"] = model.name
            row["key"] = key
            row["state"] = "resolved"
            resolved += 1
        except Exception as error:  # noqa: BLE001 - the refusal is the finding
            row["refused"] = f"{getattr(error, 'code', type(error).__name__)}: " \
                             f"{getattr(error, 'detail', str(error))}"[:160]
            row["state"] = "refused"
            failed += 1
        rows.append(row)

    report = {"schema": SCHEMA, "profiles": len(profiles), "resolved": resolved,
              "failed": failed, "models_on_disk": engine.available(), "rows": rows}
    out = pathlib.Path(__file__).resolve().parent / "profile-model-check.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for row in rows:
        mark = "ok  " if row["state"] == "resolved" else "FAIL"
        detail = row.get("model") or row.get("refused", "")
        print(f"  {mark} {row['profile']:12s} {str(row.get('corpus_voice'))[:18]:20s} "
              f"{str(row.get('piper_model'))[:10]:12s} {detail}")
    print(f"\n  resolved {resolved}/{len(profiles)}  receipt: {out}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
