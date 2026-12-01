"""Compare a file the desk produced with a direct Piper render of the same text.

The desk's live output measured `hf_ratio` 0.1203 where a direct Piper render of similar text
measured 0.2509, and 0.2838 is the human reference. High-frequency energy is breath and
frication; losing it is exactly what makes a voice sound muffled and synthetic. So either the
desk is post-processing the audio, or it is rendering on a different path.

This probe renders the same string both ways, then reports for each: sample rate, channels,
sample width, duration, peak, and the star's own features. The difference is the finding.

    python probes/voice_desk_vs_direct.py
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

import voice  # noqa: E402
import voice_piper  # noqa: E402
import axis_civilian_star as star  # noqa: E402

SCHEMA = "popit.voice-desk-vs-direct/1"
TEXT = "The worker speaks through the neural model now."


def head(path: pathlib.Path) -> dict:
    with wave.open(str(path), "rb") as handle:
        return {"rate": handle.getframerate(), "channels": handle.getnchannels(),
                "width": handle.getsampwidth(), "frames": handle.getnframes(),
                "seconds": round(handle.getnframes() / handle.getframerate(), 3)}


def main() -> int:
    human = json.loads(star.REFERENCE.read_text(encoding="utf-8"))["human"]
    rows = []

    # 1. direct: the engine on its own, no desk
    engine = voice_piper.PiperEngine(play=False)
    with tempfile.TemporaryDirectory() as folder:
        target = pathlib.Path(folder) / "direct.wav"
        made = engine.synthesize({"id": "lattice", "piper_model": "lessac"}, TEXT, target)
        rows.append({"route": "direct-piper", "model": made["voice"],
                     "header": head(target), "features": star.features(target),
                     "score": star.score(star.features(target), human)["score"]})

    # 2. the desk service, same text, same profile
    service = voice.VoiceService(play=False)
    rendered = service.render("lattice", TEXT)
    desk_path = pathlib.Path(str(rendered.get("audio_path") or ""))
    if desk_path.is_file():
        measured = star.features(desk_path)
        rows.append({"route": "desk-service", "engine": rendered.get("engine"),
                     "model": rendered.get("voice") or rendered.get("corpus_voice"),
                     "header": head(desk_path), "features": measured,
                     "score": star.score(measured, human)["score"]})

    report = {"schema": SCHEMA, "text": TEXT, "human": human,
              "default_engine": service.default_engine,
              "piper_model": (service.table.get("profiles", {}).get("lattice") or {})
              .get("piper_model"),
              "rows": rows}
    out = OWN / "voice-desk-vs-direct.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for row in rows:
        hdr, feats = row["header"], row["features"]
        print(f"\n  {row['route']}  model={row.get('model')}")
        print(f"    rate {hdr['rate']} Hz  ch {hdr['channels']}  width {hdr['width']} "
              f" {hdr['seconds']}s")
        print(f"    score {row['score']}")
        for key in human:
            print(f"      {key:18s} {feats.get(key):>10}   human {human[key]}")
    print(f"\n  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
