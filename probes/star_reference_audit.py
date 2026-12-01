"""Audit the reference set the Axis star calibrates against.

A star is only as good as its reference. The star learned `hf_ratio` 0.284 from twelve corpus
recordings, and the neural render it judged scored 0.126 — but a Piper render of the *same
model* the reference was learned from also scores 0.126. That means the reference and the
candidates are not the same kind of audio, and any verdict resting on that feature is suspect.

Candidates for the difference: sample rate, a different synthesiser, added noise, or the
reference being a different cut of speech entirely. This probe measures each reference file's
format and its own features, so the mismatch is visible instead of assumed.

    python probes/star_reference_audit.py
"""
from __future__ import annotations

import json
import pathlib
import sys
import wave

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(POPIT))
sys.path.insert(0, str(OWN))

import axis_civilian_star as star  # noqa: E402

SCHEMA = "popit.star-reference-audit/1"
CORPUS = POPIT / "runlogs" / "piper-corpus"


def main() -> int:
    reference = json.loads(star.REFERENCE.read_text(encoding="utf-8"))
    human = reference["human"]
    rows = []
    for name in reference.get("sources", []):
        path = CORPUS / name
        if not path.is_file():
            rows.append({"source": name, "state": "absent"})
            continue
        with wave.open(str(path), "rb") as handle:
            header = {"rate": handle.getframerate(), "channels": handle.getnchannels(),
                      "width": handle.getsampwidth(),
                      "seconds": round(handle.getnframes() / handle.getframerate(), 3)}
        measured = star.features(path)
        rows.append({"source": name, "header": header,
                     "features": {key: measured.get(key) for key in human},
                     "own_score": star.score(measured, human)["score"]})
    formats = {(row["header"]["rate"], row["header"]["channels"], row["header"]["width"])
               for row in rows if "header" in row}
    rates = {row["header"]["rate"] for row in rows if "header" in row}
    report = {"schema": SCHEMA, "human": human, "count": len(rows),
              "formats": sorted(formats), "rates": sorted(rates), "rows": rows,
              "self_score_mean": round(
                  sum(row.get("own_score", 0) for row in rows) / max(1, len(rows)), 4)}
    out = OWN / "star-reference-audit.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  reference files: {len(rows)}   formats: {sorted(formats)}")
    for row in rows:
        if "header" not in row:
            print(f"    {row['source']:24s} ABSENT")
            continue
        feats = row["features"]
        print(f"    {row['source']:24s} {row['header']['rate']}Hz "
              f"hf={feats['hf_ratio']:<8} dyn={feats['dyn_range']:<7} "
              f"self={row['own_score']:.3f}")
    print(f"\n  mean self-score against its own median: {report['self_score_mean']}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
