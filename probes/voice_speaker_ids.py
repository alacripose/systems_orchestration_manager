"""Use the real speaker inside a multi-speaker model instead of substituting another person.

The family's voice baseline names each civilian's speaker from the LibriTTS corpus:
`libritts_r-s450` for Buffy, `libritts_r-s750` for Alacrity, and so on. `s450` is a *speaker id*
in that corpus, not a filename.

`en_US-libritts_r-medium` is a multi-speaker Piper model trained on that same corpus, and
`SynthesisConfig.speaker_id` selects a voice inside it. So the family already held each
civilian's actual speaker and this desk was assigning a different person's voice instead:
Buffy reads through `ljspeech` today, which is a different woman, while her own speaker sits
addressable in a model on disk.

This probe measures whether that is true and how the ids compare:

  * how many speakers the libritts model declares;
  * which id each family speaker maps to, and whether that id is inside the model;
  * what the star scores the same text rendered with the speaker id against the substitute.

    python probes/voice_speaker_ids.py
"""
from __future__ import annotations

import json
import pathlib
import sys
import tempfile
import wave

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(POPIT))
sys.path.insert(0, str(OWN))

import axis_civilian_star as star  # noqa: E402

SCHEMA = "popit.voice-speaker-ids/1"
MODEL = POPIT / "models" / "piper-corpus" / "en_US-libritts_r-medium.onnx"
TEXT = "The family speaks on the commons and the desk is listening."


def config_for(model: pathlib.Path) -> dict:
    path = model.with_suffix(model.suffix + ".json")
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def render(model: pathlib.Path, speaker: int | None, target: pathlib.Path) -> dict:
    from piper import PiperVoice, SynthesisConfig  # noqa: PLC0415
    voice = PiperVoice.load(str(model))
    config = SynthesisConfig(length_scale=0.94, noise_scale=0.0, noise_w_scale=0.0,
                             normalize_audio=True, speaker_id=speaker)
    with wave.open(str(target), "wb") as handle:
        voice.synthesize_wav(TEXT, handle, syn_config=config)
    with wave.open(str(target), "rb") as handle:
        return {"seconds": round(handle.getnframes() / handle.getframerate(), 3),
                "rate": handle.getframerate()}


def main() -> int:
    human = json.loads(star.REFERENCE.read_text(encoding="utf-8"))["human"]
    conf = config_for(MODEL)
    speakers = int(conf.get("num_speakers") or 0)
    report = {"schema": SCHEMA, "model": MODEL.name, "num_speakers": speakers,
              "speaker_id_map": {str(k): v for k, v in
                                 (conf.get("speaker_id_map") or {}).items()}}

    rows = []
    with tempfile.TemporaryDirectory() as folder:
        for label, speaker in (("speaker-450", 450), ("speaker-750", 750),
                               ("speaker-525", 525), ("default", None)):
            if speaker is not None and speakers and speaker >= speakers:
                rows.append({"label": label, "id": speaker, "state": "outside-model"})
                continue
            target = pathlib.Path(folder) / f"{label}.wav"
            try:
                made = render(MODEL, speaker, target)
            except Exception as error:  # noqa: BLE001
                rows.append({"label": label, "id": speaker,
                             "state": f"refused: {type(error).__name__}: {str(error)[:80]}"})
                continue
            measured = star.features(target)
            judged = star.score(measured, human)
            rows.append({"label": label, "id": speaker, "state": "rendered",
                         "seconds": made["seconds"], "rate": made["rate"],
                         "score": judged["score"], "state_name": judged["state"],
                         "hf_ratio": measured["hf_ratio"]})
    report["rows"] = rows
    out = OWN / "voice-speaker-ids.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  model {MODEL.name}: num_speakers={speakers} "
          f"id_map={len(report['speaker_id_map'])}")
    for row in rows:
        print(f"    {row['label']:12s} id={str(row.get('id')):5s} {row['state']:14s} "
              f"{row.get('seconds')}s  score={row.get('score')} {row.get('state_name', '')}")
    print(f"\n  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
