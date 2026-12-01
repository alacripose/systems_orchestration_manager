"""Render a civilian line through the live desk and star the result.

The point of this probe is that nothing is stubbed: it constructs the desk's own
`VoiceService`, asks it to render a line for a named civilian, and then hands the produced WAV
to the Axis speech star. If the desk fell back to the synthesizer, the star says so.

    python probes/desk_voice_star.py
    python probes/desk_voice_star.py lattice buffy
"""
from __future__ import annotations

import json
import pathlib
import sys

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(POPIT))
sys.path.insert(0, str(OWN))

import voice  # noqa: E402
import axis_civilian_star as star  # noqa: E402

SCHEMA = "popit.desk-voice-star/1"
LINE = ("The devkit is up. The desk is listening, and this is the voice the family speaks "
        "with now.")


def main(argv: list[str]) -> int:
    names = argv[1:] or ["lattice", "buffy"]
    service = voice.VoiceService(play=False)
    human = json.loads(star.REFERENCE.read_text(encoding="utf-8"))["human"]
    rows = []
    for name in names:
        row = {"civilian": name}
        try:
            made = service.render(name, LINE)
            row["engine"] = made.get("engine")
            row["seconds"] = made.get("seconds")
            row["digest"] = made.get("digest") or made.get("content_digest")
            target = pathlib.Path(str(made.get("audio_path") or made.get("artifact")
                                      or made.get("path") or ""))
            row["path"] = str(target)
            if target.is_file():
                measured = star.features(target)
                judged = star.score(measured, human)
                row["measured"] = {key: measured.get(key) for key in human}
                row["score"] = judged["score"]
                row["state"] = judged["state"]
            else:
                row["refused"] = "no-audio-artifact"
        except Exception as error:  # noqa: BLE001 - a refusal is the measurement
            row["refused"] = f"{type(error).__name__}: {error}"[:240]
        rows.append(row)
        print(f"  {name:10s} engine={row.get('engine')} score={row.get('score')} "
              f"{row.get('state') or row.get('refused')}")
    report = {"schema": SCHEMA, "default_engine": service.default_engine,
              "fallback": getattr(service, "fallback", ""),
              "engines": sorted(service.engines), "rows": rows}
    out = OWN / "desk-voice-star.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"\n  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
