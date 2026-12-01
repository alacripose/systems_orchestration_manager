"""Measure the star's own stability: does the same audio get the same score twice?

A judge that changes its mind about identical input cannot arbitrate anything. During this
session two runs over the same models produced materially different scores for the same voice
(`lessac` 0.941 then 0.870, `libritts_r` 0.837 then 0.797), and the ranking changed order. The
render was deterministic — `hf_ratio` moved from 0.2596 to 0.2414 on the same text — so either
the synthesis has a random element or the measurement does.

This probe settles which. It renders the same text three times with the same model, and measures
each render twice, separating:

  * **synthesis variance** — different audio from the same text (Piper has a noise scale, so
    some variance is expected and legitimate);
  * **measurement variance** — different features from the same file, which would be a bug.

    python probes/star_stability.py
"""
from __future__ import annotations

import json
import pathlib
import statistics
import sys
import tempfile

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(POPIT))
sys.path.insert(0, str(OWN))

import voice_piper  # noqa: E402
import axis_civilian_star as star  # noqa: E402

SCHEMA = "popit.star-stability/1"
TEXT = "The family speaks on the commons and the desk is listening."


def main() -> int:
    human = json.loads(star.REFERENCE.read_text(encoding="utf-8"))["human"]
    engine = voice_piper.PiperEngine(play=False)
    renders, remeasure = [], []
    with tempfile.TemporaryDirectory() as folder:
        for index in range(3):
            target = pathlib.Path(folder) / f"take-{index}.wav"
            engine.synthesize({"id": "stability", "piper_model": "lessac"}, TEXT, target)
            first = star.features(target)
            second = star.features(target)          # same file, measured again
            renders.append({"take": index, "digest": target.read_bytes().__len__(),
                            "score": star.score(first, human)["score"],
                            "features": {k: first.get(k) for k in human}})
            remeasure.append(all(abs(float(first.get(k) or 0) - float(second.get(k) or 0)) < 1e-9
                                 for k in human))
    for key in human:
        values = [float(row["features"][key]) for row in renders]
        spread = statistics.pstdev(values)
        print(f"  {key:18s} {values}  spread {spread:.4f}")
    scores = [row["score"] for row in renders]
    report = {"schema": SCHEMA, "text": TEXT, "model": "lessac",
              "renders": renders, "scores": scores,
              "score_spread": round(statistics.pstdev(scores), 4),
              "measurement_deterministic": all(remeasure),
              "verdict": (
                  "deterministic" if not any(remeasure) is False
                  and round(statistics.pstdev(scores), 4) == 0.0
                  else "measurement stable, synthesis varies" if all(remeasure)
                  else "measurement unstable")}
    out = OWN / "star-stability.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"\n  scores {scores}  spread {report['score_spread']:.4f}")
    print(f"  measurement deterministic: {report['measurement_deterministic']}")
    print(f"  verdict: {report['verdict']}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
