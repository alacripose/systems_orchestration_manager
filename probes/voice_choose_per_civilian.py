"""Pick each civilian's voice honestly: their own speaker at high quality, or the best substitute.

`voice-speaker-ids.json` proved the family's speaker ids are real and addressable — the
`libritts_r` model declares 904 speakers and `s450` is Buffy's. But that model is *medium*
quality, and this session also established that medium is audibly worse than high.

So there are two ways to give a civilian a voice and they can disagree:

  1. **their own speaker** on the medium multi-speaker model — the right person, the worse model;
  2. **a high-quality model** — the better model, a different person.

Rather than assert which is better, this probe renders the same text all four ways for each
civilian and hands every take to the star. Whichever path the star scores highest wins, and the
receipt names the trade so a reader can overrule it.

    python probes/voice_choose_per_civilian.py --dry-run
    python probes/voice_choose_per_civilian.py
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
import tempfile
import wave

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(POPIT))
sys.path.insert(0, str(OWN))

import axis_civilian_star as star  # noqa: E402
import voice_piper  # noqa: E402

PROFILES = POPIT / "voice_profiles.json"
SCHEMA = "popit.voice-choose/1"
CORPUS = POPIT / "models" / "piper-corpus"
MULTI = CORPUS / "en_US-libritts_r-medium.onnx"
TEXT = "The family speaks on the commons and the desk is listening."


def render(model: pathlib.Path, speaker: int | None, target: pathlib.Path,
           length_scale: float = 0.94) -> None:
    from piper import PiperVoice, SynthesisConfig  # noqa: PLC0415
    voice = PiperVoice.load(str(model))
    config = SynthesisConfig(length_scale=length_scale, noise_scale=0.0, noise_w_scale=0.0,
                             normalize_audio=True, speaker_id=speaker)
    with wave.open(str(target), "wb") as handle:
        voice.synthesize_wav(TEXT, handle, syn_config=config)


def speaker_of(corpus_voice: str) -> int | None:
    match = re.search(r"-s(\d+)$", str(corpus_voice or ""))
    return int(match.group(1)) if match else None


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv[1:])

    human = json.loads(star.REFERENCE.read_text(encoding="utf-8"))["human"]
    table = json.loads(PROFILES.read_text(encoding="utf-8"))
    profiles = table.get("profiles") or {}
    engine = voice_piper.PiperEngine(play=False)
    high_models = [key for key in engine.available()]

    decisions, changed = [], []
    with tempfile.TemporaryDirectory() as folder:
        for name, profile in sorted(profiles.items()):
            speaker = speaker_of(profile.get("corpus_voice"))
            options = []
            # 1. their own speaker, medium multi-speaker model
            if speaker is not None and MULTI.is_file():
                target = pathlib.Path(folder) / f"{name}-own.wav"
                try:
                    render(MULTI, speaker, target)
                    measured = star.features(target)
                    options.append({"path": "own-speaker-medium", "model": "libritts_r",
                                    "speaker_id": speaker,
                                    "score": star.score(measured, human)["score"],
                                    "hf_ratio": measured["hf_ratio"]})
                except Exception as error:  # noqa: BLE001
                    options.append({"path": "own-speaker-medium",
                                    "refused": str(error)[:100]})
            # 2. a high-quality model as a substitute
            current = str(profile.get("piper_model") or "lessac")
            target = pathlib.Path(folder) / f"{name}-high.wav"
            try:
                mid = engine.resolve({"id": name, "piper_model": current})[1]
                render(mid, None, target)
                measured = star.features(target)
                options.append({"path": "high-substitute", "model": current,
                                "speaker_id": None,
                                "score": star.score(measured, human)["score"],
                                "hf_ratio": measured["hf_ratio"]})
            except Exception as error:  # noqa: BLE001
                options.append({"path": "high-substitute", "refused": str(error)[:100]})

            scored = [row for row in options if "score" in row]
            if not scored:
                decisions.append({"profile": name, "state": "no-option-scored",
                                  "options": options})
                continue
            best = max(scored, key=lambda row: row["score"])
            decisions.append({"profile": name, "state": "chosen", "best": best,
                              "options": scored})
            if best["path"] == "own-speaker-medium":
                changed.append({"profile": name, "to": "libritts_r",
                                "speaker_id": best["speaker_id"],
                                "score": best["score"], "from": current})
            else:
                speaker_field = profile.get("speaker_id")
                if speaker_field is not None:
                    changed.append({"profile": name, "to": current, "speaker_id": None,
                                    "score": best["score"], "from": current})

    report = {"schema": SCHEMA, "decisions": decisions, "changed": changed,
              "text": TEXT,
              "trade": ("own speaker on a medium model, or a high-quality model of a "
                        "different person")}
    print(json.dumps(report, indent=2)[:2400])
    raw = OWN / "voice-choose-raw.json"
    raw.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if args.dry_run or not changed:
        return 0
    for row in changed:
        profile = profiles.get(row["profile"]) or {}
        profile["engine"] = "piper"
        profile["piper_model"] = row["to"]
        if row.get("speaker_id") is None:
            profile.pop("speaker_id", None)
        else:
            profile["speaker_id"] = row["speaker_id"]
        profile["star_score"] = row["score"]
    PROFILES.write_text(json.dumps(table, indent=2) + "\n", encoding="utf-8")
    print(f"\n  wrote {PROFILES} ({len(changed)} profiles changed)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
