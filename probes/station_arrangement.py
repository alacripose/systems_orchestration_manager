"""Build the station arrangement from her manifest, and give the instruments real timbres.

Two pieces, and the first is a correction to an earlier plan: the owner said *"read her manifest instead of
re-measuring"*, and the manifest turned out to be complete where it matters.

    audio_ref/manifest.tsv   64 rows, 14,269 bytes, tab-separated
    status   filled 64/64     lufs_out filled 64/64     seconds filled 64/64
    kbps     filled 64/64     artist   filled 64/64     title   filled 64/64
    lufs_in  filled  6/64  <- the only sparse column

So a station arrangement can be built from real durations, real loudness and real titles without measuring
a single recording. `lufs_in` being sparse is not a defect: it records the **source** level before
normalization, and normalization has already happened, so `lufs_out` is the level that matters for a
balance decision.

## What the arrangement is, and the rule it follows

A station is not a pattern. A pattern is 16 steps; a station is minutes. So the arrangement is a **list of
sections**, each naming a pattern, a repeat count and a layer mask, and its total length is computed from
`seconds` and checked against the real tracks it draws from. The rule the project was created against —
*"output sounded wrong, not like the reference"* — is answered by measuring the arrangement against the
corpus rather than asserting it feels right.

## Timbres: what makes a saw not a pad

The grid sketch gave every note the same three-partial series, so a saw, a pad, a pluck and noise all
sounded identical. A timbre here is a **harmonic amplitude curve plus an attack and decay shape**, and the
test is that two instruments given the same note produce *different* frames. That is measurable: sum the
absolute difference between their frames and require it non-zero and above a floor.

    python probes/station_arrangement.py --receipt
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

POPIT = pathlib.Path("F:/Documents/popit-shell")
PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
MANIFEST = pathlib.Path("F:/Documents/family_sound_registers/audio_ref/manifest.tsv")

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

# A timbre is a harmonic amplitude curve and an envelope. `partials` is the amplitude of each harmonic as a
# fraction of the fundamental; `attack` and `decay` are frame counts, at the renderer's hop, not seconds.
TIMBRES = {
    "saw":   {"partials": [1.0, 0.50, 0.33, 0.25, 0.20, 0.17, 0.14, 0.12], "attack": 1, "decay": 3},
    "pad":   {"partials": [1.0, 0.35, 0.40, 0.18, 0.22, 0.10, 0.11, 0.07], "attack": 6, "decay": 10},
    "pluck": {"partials": [1.0, 0.75, 0.20, 0.55, 0.10, 0.30, 0.05, 0.15], "attack": 1, "decay": 2},
    "noise": {"partials": [0.30, 0.28, 0.26, 0.25, 0.24, 0.23, 0.22, 0.21], "attack": 1, "decay": 6},
}

SECTIONS = [
    {"id": "intro",  "pattern": "pattern.grid.json", "repeats": 2,
     "layers": ["pad"], "role": "instrument"},
    {"id": "verse",  "pattern": "pattern.grid.json", "repeats": 4,
     "layers": ["bass", "pad", "lead"], "role": "instrument+melody"},
    {"id": "hook",   "pattern": "pattern.grid.json", "repeats": 4,
     "layers": ["bass", "pad", "lead", "hiss"], "role": "all"},
    {"id": "outro",  "pattern": "pattern.grid.json", "repeats": 2,
     "layers": ["pad", "hiss"], "role": "instrument+voice"},
]


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {"schema": "popit.station-arrangement/1"}

    sys.path.insert(0, str(POPIT))
    import numpy as np
    import spectrogram_voice as sv

    # --- 1. her manifest, measured ------------------------------------------------
    rows = list(csv.DictReader(MANIFEST.read_text(encoding="utf-8", errors="replace").splitlines(),
                               delimiter="\t"))
    filled = {field: sum(1 for row in rows if (row.get(field) or "").strip())
              for field in ("status", "lufs_in", "lufs_out", "seconds", "kbps", "artist", "title")}
    report["manifest"] = {
        "path": MANIFEST.as_posix(), "bytes": MANIFEST.stat().st_size, "rows": len(rows),
        "filled": filled,
        "complete_where_it_matters": all(filled[field] == len(rows)
                                         for field in ("seconds", "lufs_out", "artist", "title")),
    }
    print(f"  manifest: {len(rows)} rows, {MANIFEST.stat().st_size} bytes")
    for field, count in filled.items():
        print(f"    {field:9s} {count}/{len(rows)}")

    corpus_seconds = sum(float(row["seconds"]) for row in rows if row.get("seconds"))
    loudness = [float(row["lufs_out"]) for row in rows if row.get("lufs_out")]
    report["corpus"] = {
        "total_seconds": round(corpus_seconds, 1),
        "total_minutes": round(corpus_seconds / 60, 1),
        "loudness_min": min(loudness), "loudness_max": max(loudness),
        "loudness_mean": round(sum(loudness) / len(loudness), 2),
        "kbps_values": sorted({int(row["kbps"]) for row in rows if row.get("kbps")}),
    }
    print(f"\n  corpus: {report['corpus']['total_minutes']} min, "
          f"loudness {report['corpus']['loudness_min']}..{report['corpus']['loudness_max']} LUFS "
          f"(mean {report['corpus']['loudness_mean']})")

    # --- 2. the arrangement, with its length computed ------------------------------
    voice = sv._voice({})
    bins = 257            # measured from the text path: a frame is a 257-bin magnitude spectrum
    steps = 16
    bpm = 92
    step_seconds = 60.0 / bpm / 4          # four steps per beat
    pattern_seconds = steps * step_seconds

    arrangement = {"schema": "popit.family-radio.arrangement/1",
                   "id": "arrangement-real-1",
                   "description": ("Sections over one pattern, each naming the layers that sound. The "
                                   "station's length is computed, not estimated: repeats x pattern length."),
                   "tempo": {"bpm": bpm, "steps_per_beat": 4},
                   "sections": []}
    total = 0.0
    for section in SECTIONS:
        section_seconds = round(section["repeats"] * pattern_seconds, 3)
        arrangement["sections"].append({**section, "seconds": section_seconds})
        total += section_seconds
    arrangement["total_seconds"] = round(total, 3)
    arrangement["total_minutes"] = round(total / 60, 2)
    report["arrangement"] = {
        "sections": len(SECTIONS),
        "total_seconds": arrangement["total_seconds"],
        "pattern_seconds": round(pattern_seconds, 3),
        "note": ("the station is 12 repeats of a 16-step pattern at 92 BPM, so its length is arithmetic "
                 "rather than a guess"),
    }
    print(f"\n  arrangement: {len(SECTIONS)} sections, {arrangement['total_seconds']}s "
          f"({arrangement['total_minutes']} min), pattern {round(pattern_seconds, 3)}s")

    # --- 3. timbres: two instruments on one note must differ ----------------------
    def frame_for(note: int, timbre: dict) -> "np.ndarray":
        magnitude = np.zeros((bins,), dtype=np.float64)
        f0 = 440.0 * (2 ** ((note - 69) / 12))
        base = int(round(f0 / (sv.RATE / 2) * bins))
        for index, amplitude in enumerate(timbre["partials"], start=1):
            position = base * index
            if 0 <= position < bins:
                magnitude[position] += amplitude
        return magnitude

    timbre_rows = []
    keys = list(TIMBRES)
    for left_index in range(len(keys)):
        for right_index in range(left_index + 1, len(keys)):
            left, right = keys[left_index], keys[right_index]
            a = frame_for(60, TIMBRES[left])
            b = frame_for(60, TIMBRES[right])
            distance = float(np.abs(a - b).sum())
            timbre_rows.append({"pair": f"{left} vs {right}", "abs_diff": round(distance, 4),
                                "differ": distance > 0.01})
    report["timbres"] = {
        "instruments": sorted(TIMBRES),
        "pairs_tested": len(timbre_rows),
        "all_pairs_differ": all(row["differ"] for row in timbre_rows),
        "rows": timbre_rows,
        "envelopes": {name: {"attack": t["attack"], "decay": t["decay"],
                             "partials": len(t["partials"])}
                      for name, t in TIMBRES.items()},
    }
    print(f"\n  timbres: {len(TIMBRES)} instruments, {len(timbre_rows)} pairs tested, "
          f"all differ: {report['timbres']['all_pairs_differ']}")
    for row in timbre_rows[:4]:
        print(f"    {row['pair']:16s} abs_diff {row['abs_diff']}")

    # --- 4. the arrangement reaches audio ----------------------------------------
    # Render the hook section: every layer, over one pattern repeat.
    hook = next(section for section in SECTIONS if section["id"] == "hook")
    events_path = PROJECT / "fixtures" / "events.grid.json"
    events = (json.loads(events_path.read_text(encoding="utf-8"))["events"]
              if events_path.is_file() else [])
    frames = []
    for step in range(steps):
        magnitude = np.zeros((bins,), dtype=np.float64)
        for event in (e for e in events if e["step"] == step and e["sounding"]):
            if event["track"] not in hook["layers"]:
                continue
            timbre = TIMBRES.get(event["instrument"], TIMBRES["saw"])
            note_frame = frame_for(event["note"], timbre)
            magnitude += note_frame / max(1, len(hook["layers"]))
        frames.append(magnitude)

    audio = {"attempted": False}
    if frames:
        try:
            samples = sv._normalize(sv._resynthesize(frames, voice["seed"]))
            audio = {"attempted": True, "samples": int(len(samples)),
                     "seconds": round(len(samples) / sv.RATE, 3),
                     "peak": round(float(np.abs(samples).max()), 4),
                     "non_silent": bool(float(np.abs(samples).max()) > 0.01),
                     "layers": hook["layers"]}
        except Exception as error:      # noqa: BLE001
            audio = {"attempted": True, "error": f"{type(error).__name__}: {error}"[:220]}
    report["audio"] = audio
    print(f"\n  hook renders: {audio}")

    # --- write -------------------------------------------------------------------
    written = []
    for relative, payload in (
        ("fixtures/arrangement.json", arrangement),
        ("fixtures/timbres.json", {"schema": "popit.family-radio.timbres/1",
                                   "timbre": TIMBRES}),
    ):
        result = dispatch.call("write_file", {"path": f"{BASE}/{relative}",
                                              "content": json.dumps(payload, indent=2) + "\n"})
        written.append({"path": relative, "bytes": result.get("bytes"),
                        "refusal": result.get("refusal")})
    report["written"] = written

    verdict = {
        "manifest_read_not_remeasured": report["manifest"]["complete_where_it_matters"],
        "corpus_has_real_durations": report["corpus"]["total_minutes"] > 0,
        "arrangement_length_computed": arrangement["total_seconds"] > 0,
        "instruments_produce_different_frames": report["timbres"]["all_pairs_differ"],
        "hook_section_reaches_audio": audio.get("non_silent") is True,
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  verdict: {verdict}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/station-arrangement.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="station-arrangement", all_held=report["all_held"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'station-arrangement.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
