"""Measure the pause the desk puts between sentences, against the pause in human speech.

The desk renders one WAV per sentence and plays them with a fixed gap from
`voice_profiles.json` (`min_gap_ms`, 900 by default). So the silence between two sentences of one
utterance is a constant the desk chose, not the pause the speaker made — and a constant silence at
the end of every clipped sentence is exactly the rhythm of a machine reading a list.

This is independent of model quality: a perfect model still sounds wrong if every sentence is
followed by the same long silence. So it is worth measuring on its own.

It compares four numbers:

  * the gap the desk inserts, from the profile gate;
  * the pause inside a single-sentence render (the trailing silence the model leaves);
  * the pause between sentences in the reference human recordings;
  * what the two are multiplied into when a five-sentence answer is spoken.

    python probes/voice_pause_gap.py
"""
from __future__ import annotations

import json
import pathlib
import statistics
import sys
import tempfile
import wave

import numpy as np

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(POPIT))
sys.path.insert(0, str(OWN))

import voice_piper  # noqa: E402

SCHEMA = "popit.voice-pause-gap/1"
REFERENCE = POPIT / "runlogs" / "piper-corpus"
TEXT = ("The devkit is up. The desk is listening. Every civilian speaks through a neural voice. "
        "The body can see the desktop. The family works from one call.")


def envelope(path: pathlib.Path, seconds: float = 0.02) -> tuple[np.ndarray, float]:
    with wave.open(str(path), "rb") as handle:
        rate = handle.getframerate()
        raw = handle.readframes(handle.getnframes())
    data = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    size = max(16, int(seconds * rate))
    hop = max(1, size // 2)
    frames = [float(np.sqrt(np.mean(data[start:start + size] ** 2)))
              for start in range(0, max(1, len(data) - size), hop)
              if len(data[start:start + size]) == size]
    return np.asarray(frames or [0.0]), rate / hop


def pauses(path: pathlib.Path, floor_share: float = 0.02) -> list[float]:
    """Lengths of the silent runs inside a file, in milliseconds."""
    frames, frame_rate = envelope(path)
    if len(frames) < 4:
        return []
    floor = max(1e-6, float(np.percentile(frames, 95)) * floor_share)
    quiet = frames < floor
    runs, start = [], None
    for index, value in enumerate(quiet):
        if value and start is None:
            start = index
        elif not value and start is not None:
            runs.append((index - start) / frame_rate * 1000.0)
            start = None
    return runs


def main() -> int:
    table = json.loads((POPIT / "voice_profiles.json").read_text(encoding="utf-8"))
    gate = table.get("profiles", {}).get("lattice", {}).get("min_gap_ms")
    gate = int(gate if gate is not None else table.get("limits", {}).get("min_gap_ms", 900))

    engine = voice_piper.PiperEngine(play=False)
    with tempfile.TemporaryDirectory() as folder:
        # one whole utterance as a single render, to see the model's own internal pauses
        whole = pathlib.Path(folder) / "whole.wav"
        engine.synthesize({"id": "pause", "piper_model": "lessac"}, TEXT, whole)
        whole_runs = pauses(whole)
        with wave.open(str(whole), "rb") as handle:
            whole_seconds = handle.getnframes() / handle.getframerate()

    # what the desk *actually does now*: ask its own queue how it would split this utterance,
    # rather than re-deriving the old one-sentence-per-line rule here. Measuring the hypothetical
    # split after it was fixed reported 8.5 s for an utterance the desk now renders in 7.8 s.
    import voice  # noqa: PLC0415
    service = voice.VoiceService(play=False)
    lines = service.lines_for(service.profile("lattice"), TEXT)
    per_sentence = []
    with tempfile.TemporaryDirectory() as folder:
        for index, line in enumerate(lines):
            target = pathlib.Path(folder) / f"line-{index}.wav"
            engine.synthesize({"id": "pause", "piper_model": "lessac"}, line, target)
            with wave.open(str(target), "rb") as handle:
                per_sentence.append(handle.getnframes() / handle.getframerate())

    # the pause between sentences in real human speech
    human = []
    for path in sorted(REFERENCE.glob("*.wav"))[:8]:
        human.extend(run for run in pauses(path) if 40 <= run <= 2000)

    human_median = statistics.median(human) if human else 0.0
    split_total = sum(per_sentence) + gate / 1000.0 * max(0, len(per_sentence) - 1)
    whole_internal = [run for run in whole_runs if 40 <= run <= 2000]
    whole_median = statistics.median(whole_internal) if whole_internal else 0.0

    report = {
        "schema": SCHEMA,
        "sentences": len(per_sentence),
        "gate_ms": gate,
        "human_pause_ms_median": round(human_median, 1),
        "single_render_pause_ms_median": round(whole_median, 1),
        "single_render_seconds": round(whole_seconds, 3),
        "per_sentence_seconds": [round(value, 3) for value in per_sentence],
        "desk_total_seconds": round(split_total, 3),
        "ratio_gate_to_human": round(gate / human_median, 2) if human_median else None,
        # The gate only ever applies *between* lines. With one line there is no joint, so the
        # question "is the gate too long" stops mattering for this utterance.
        "gate_applied": max(0, len(per_sentence) - 1),
        "verdict": ("no gate is applied, the utterance is one continuous render"
                    if len(per_sentence) <= 1
                    else "the gate is much longer than a human pause"
                    if human_median and gate > human_median * 2
                    else "gate is plausible"),
    }
    out = OWN / "voice-pause-gap.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
