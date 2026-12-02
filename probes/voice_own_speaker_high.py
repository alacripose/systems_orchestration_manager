"""Give every civilian their own speaker at high quality, and keep the score that justified it.

`voice-multispeaker.json` settled the question this session had been treating as a trade:
`en_US-libritts-high` declares 904 speakers. The family's speaker ids — Buffy `s450`, Alacrity
`s750` — are in that corpus. So "their own person on a worse model, or a stranger on a better one"
was a false choice, and the only missing piece was passing `speaker_id` through, which
`voice_piper` now does.

This probe renders each civilian through the high multi-speaker model at their own speaker id,
stars every take, and writes the profile only if the take is at least as good as what was there
before. A civilian whose own speaker scores worse keeps the substitute, and the receipt says so
rather than improving one number by damaging another.

    python probes/voice_own_speaker_high.py --dry-run
    python probes/voice_own_speaker_high.py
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

PROFILES = POPIT / "voice_profiles.json"
SCHEMA = "popit.voice-own-speaker-high/1"
MULTI = POPIT / "models" / "piper-corpus" / "en_US-libritts-high.onnx"
TEXT = "The family speaks on the commons and the desk is listening."


def render(speaker: int, target: pathlib.Path) -> None:
    from piper import PiperVoice, SynthesisConfig  # noqa: PLC0415
    voice = PiperVoice.load(str(MULTI))
    config = SynthesisConfig(length_scale=0.94, noise_scale=0.0, noise_w_scale=0.0,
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

    rows, applied = [], []
    with tempfile.TemporaryDirectory() as folder:
        for name, profile in sorted(profiles.items()):
            speaker = speaker_of(profile.get("corpus_voice"))
            row = {"profile": name, "corpus_voice": profile.get("corpus_voice"),
                   "speaker_id": speaker, "previous_model": profile.get("piper_model"),
                   "previous_score": profile.get("star_score")}
            if speaker is None:
                row["state"] = "no-speaker-id"
                rows.append(row)
                continue
            target = pathlib.Path(folder) / f"{name}.wav"
            try:
                render(speaker, target)
            except Exception as error:  # noqa: BLE001
                row["state"] = f"refused: {type(error).__name__}: {str(error)[:90]}"
                rows.append(row)
                continue
            measured = star.features(target)
            judged = star.score(measured, human)
            row.update({"score": judged["score"], "state_name": judged["state"],
                        "hf_ratio": measured["hf_ratio"]})
            previous = float(profile.get("star_score") or 0)
            if judged["score"] >= previous:
                row["state"] = "own-speaker-kept"
                applied.append({"profile": name, "speaker_id": speaker,
                                "score": judged["score"], "was": previous})
            else:
                row["state"] = "substitute-kept"
            rows.append(row)

    report = {"schema": SCHEMA, "model": MULTI.name, "rows": rows, "applied": applied}
    out = OWN / "voice-own-speaker-high.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for row in rows:
        print(f"  {row['profile']:12s} speaker={str(row.get('speaker_id')):5s} "
              f"{row['state']:20s} score={row.get('score')} was={row.get('previous_score')}")
    print(f"\n  applied {len(applied)} of {len(rows)}")
    if args.dry_run or not applied:
        return 0
    for row in applied:
        profile = profiles[row["profile"]]
        profile["engine"] = "piper"
        profile["piper_model"] = "libritts"
        profile["speaker_id"] = row["speaker_id"]
        profile["star_score"] = row["score"]
        profile["why"] = ("Their own LibriTTS speaker on the high-quality multi-speaker model: "
                          "the right person at the better quality, scored by the Axis star.")
    PROFILES.write_text(json.dumps(table, indent=2) + "\n", encoding="utf-8")
    print(f"  wrote {PROFILES}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
