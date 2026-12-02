"""Which models declare multiple speakers, and can a civilian's own speaker live in a high model?

Two facts from this session are in tension: the family's speaker ids are real and addressable
(`libritts_r` declares 904 speakers, Buffy is `s450`), and medium-quality models sound worse than
high. Both fixes so far forced a choice between the right person and the better model.

If a high-quality model also declares speakers, the choice disappears: a civilian can have their
own speaker at high quality. This probe reads every model config and reports how many speakers
each declares, so the answer is a measurement rather than an assumption.

    python probes/voice_multispeaker.py
"""
from __future__ import annotations

import json
import pathlib

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
CORPUS = POPIT / "models" / "piper-corpus"
SCHEMA = "popit.voice-multispeaker/1"


def main() -> int:
    rows = []
    for config in sorted(CORPUS.glob("*.onnx.json")):
        try:
            data = json.loads(config.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            rows.append({"config": config.name, "state": f"unreadable: {error}"[:120]})
            continue
        declared = int(data.get("num_speakers") or 0)
        named = len(data.get("speaker_id_map") or {})
        rows.append({
            "config": config.name,
            "quality": "high" if "-high" in config.name else "medium",
            "num_speakers": declared,
            "named_speakers": named,
            "multispeaker": declared > 1,
            "state": "read",
        })
    multispeaker = [row for row in rows if row.get("multispeaker")]
    high_multi = [row for row in multispeaker if row.get("quality") == "high"]
    report = {"schema": SCHEMA, "rows": rows,
              "multispeaker": [row["config"] for row in multispeaker],
              "high_multispeaker": [row["config"] for row in high_multi],
              "answer": ("a high-quality multi-speaker model exists, so a civilian can keep "
                         "their own speaker at high quality"
                         if high_multi else
                         "no high-quality multi-speaker model is present, so the trade is real")}
    out = OWN / "voice-multispeaker.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for row in rows:
        if row.get("state") != "read":
            print(f"  {row['config']:34s} {row['state']}")
            continue
        print(f"  {row['config']:34s} {row['quality']:6s} speakers={row['num_speakers']:>4} "
              f"named={row['named_speakers']:>4}")
    print(f"\n  multispeaker: {report['multispeaker']}")
    print(f"  answer: {report['answer']}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
