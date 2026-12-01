"""Score every Piper model on the family's voice, and report which ones keep their breath.

The star learned from twelve `libritts_r` recordings. Those are real human speech: LibriTTS is
built from LibriVox audiobook readings, which is why the reference `hf_ratio` of 0.284 is a
human number and not a synthesiser's.

`lessac` renders at `hf_ratio` 0.126, under half the human figure. High-frequency energy is
breath and frication, so a model that loses it sounds muffled and flat no matter how good its
prosody is. That is a concrete, measurable reason a voice sounds bad — and it is a *model*
property, not a fault in the desk, which this session confirmed by rendering the same text
directly and through the service and getting byte-identical audio.

This probe renders every model on disk over the same sentence and ranks them.

    python probes/voice_model_rank.py
"""
from __future__ import annotations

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

SCHEMA = "popit.voice-model-rank/1"
TEXT = ("The family speaks on the commons. The desk is listening and the devkit is holding.")


def main() -> int:
    human = json.loads(star.REFERENCE.read_text(encoding="utf-8"))["human"]
    engine = voice_piper.PiperEngine(play=False)
    rows = []
    with tempfile.TemporaryDirectory() as folder:
        for key in engine.available():
            target = pathlib.Path(folder) / f"{key}.wav"
            try:
                engine.synthesize({"id": "rank", "piper_model": key}, TEXT, target)
            except Exception as error:  # noqa: BLE001
                rows.append({"model": key, "state": "refused", "why": str(error)[:100]})
                continue
            measured = star.features(target)
            judged = star.score(measured, human)
            rows.append({"model": key, "score": judged["score"], "state": judged["state"],
                         "hf_ratio": measured["hf_ratio"],
                         "dyn_range": measured["dyn_range"],
                         "pause_rate": measured["pause_rate"],
                         "segment_entropy": measured["segment_entropy"],
                         "pitch_flatness": measured["pitch_flatness"],
                         "vowel_formants": measured["vowel_formants"],
                         "seconds": measured["seconds"]})
    scored = sorted([row for row in rows if "score" in row],
                    key=lambda row: row["score"], reverse=True)
    report = {"schema": SCHEMA, "human": human, "text": TEXT,
              "ranked": scored, "refused": [r for r in rows if r.get("state") == "refused"]}
    out = OWN / "voice-model-rank.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  human hf_ratio {human['hf_ratio']}   (LibriTTS: real human speech)\n")
    print(f"  {'model':14s} {'score':>6} {'hf':>7} {'dyn':>7} {'pause':>6} {'ent':>6} "
          f"{'flat':>6} {'frm':>5}")
    for row in scored:
        print(f"  {row['model']:14s} {row['score']:>6.3f} {row['hf_ratio']:>7.4f} "
              f"{row['dyn_range']:>7} {row['pause_rate']:>6} {row['segment_entropy']:>6} "
              f"{row['pitch_flatness']:>6} {row['vowel_formants']:>5}  {row['state']}")
    print(f"\n  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
