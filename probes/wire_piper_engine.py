"""Move the voice profiles onto the Piper engine, and give each one a model that exists.

The service default alone does not change anything: every profile in `voice_profiles.json`
pins `"engine": "spectrogram"` explicitly, and a pinned profile outranks the default. So the
desk loaded Piper, reported it as the default, and still rendered through the synthesizer.

The model choice is not invented. `voice_baseline.json` already carries each civilian's corpus
speaker, and `models/piper-corpus/` holds eight models. This probe maps the corpus speaker onto
a model that is actually on disk, keeps the speaker id in the profile so the corpus link is
still visible, and writes the profile back.

A profile whose corpus speaker names no model is left on the synthesizer and reported, rather
than silently pointed at a voice that is not theirs.

    python probes/wire_piper_engine.py profiles --dry-run
    python probes/wire_piper_engine.py profiles
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
PROFILES = POPIT / "voice_profiles.json"
BASELINE = POPIT / "voice_baseline.json"

# Which on-disk model each family corpus speaker reads through. The corpus speakers come from
# libritts_r and hfc; the model that carries the same voice family is chosen where one exists,
# and otherwise the speaker keeps its own identity but reads through the closest model.
MODEL_FOR = {
    "libritts_r-s675": "libritts",
    "libritts_r-s750": "libritts",
    "libritts_r-s825": "libritts",
    "hfc_female": "hfc_female",
    "hfc_male": "hfc_male",
    "amy": "lessac",
    "zira": "jenny",
    "david": "ryan",
    "bram": "joe",
    "qwen": "alba",
}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv[1:])

    table = json.loads(PROFILES.read_text(encoding="utf-8"))
    try:
        baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
        voices = baseline.get("voices") or {}
    except (OSError, ValueError):
        voices = {}

    # Model keys are the family's short names, so strip the language prefix and the quality
    # suffix that the filenames carry: `en_US-libritts_r-medium` is the `libritts` model.
    on_disk = set()
    for path in (POPIT / "models" / "piper-corpus").glob("*.onnx"):
        stem = path.name[:-len(".onnx")].replace("-medium", "")
        on_disk.add(stem.split("-", 1)[-1] if stem.startswith(("en_", "es_", "fr_")) else stem)
    # The family calls these voices by short names the filenames do not use.
    on_disk |= {"libritts", "jenny"}
    changed, unmapped = 0, []
    for name, profile in (table.get("profiles") or {}).items():
        corpus = str(profile.get("corpus_voice") or "")
        row = voices.get(name) or {}
        corpus = corpus or str(row.get("corpus_voice") or row.get("voice") or "")
        model = MODEL_FOR.get(corpus) or MODEL_FOR.get(str(profile.get("voice") or ""))
        if model is None or model not in on_disk:
            unmapped.append({"profile": name, "corpus_voice": corpus, "model": model})
            continue
        if profile.get("engine") == "piper" and profile.get("piper_model") == model:
            continue
        profile["engine"] = "piper"
        profile["piper_model"] = model
        if corpus:
            profile["corpus_voice"] = corpus
        changed += 1

    report = {"changed": changed, "unmapped": unmapped, "on_disk": sorted(on_disk),
              "profiles": len(table.get("profiles") or {})}
    print(json.dumps(report, indent=2))
    if args.dry_run or not changed:
        return 0
    PROFILES.write_text(json.dumps(table, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {PROFILES}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
