"""Print the own-speaker versus high-substitute comparison as a table.

`voice-choose-raw.json` is written by `voice_choose_per_civilian.py --dry-run`; this reads it and
prints the trade per civilian in one screen, because the evidence for a voice decision should be
readable without opening a few thousand lines of JSON.

    python probes/voice_choice_table.py
"""
from __future__ import annotations

import json
import pathlib

OWN = pathlib.Path(__file__).resolve().parent


def main() -> int:
    source = OWN / "voice-choose-raw.json"
    if not source.is_file():
        raise SystemExit("no voice-choose-raw.json: run voice_choose_per_civilian.py --dry-run")
    report = json.loads(source.read_text(encoding="utf-8"))
    print(f"  {'profile':12s} {'own speaker':>12} {'high subst':>11}   winner")
    print(f"  {'':12s} {'(themselves)':>12} {'(a stranger)':>11}")
    own_wins = high_wins = 0
    for row in report.get("decisions", []):
        if row.get("state") != "chosen":
            print(f"  {row['profile']:12s} {'--':>12} {'--':>11}   {row['state']}")
            continue
        options = {entry["path"]: entry for entry in row.get("options", [])}
        own = options.get("own-speaker-medium", {})
        high = options.get("high-substitute", {})
        own_score = own.get("score")
        high_score = high.get("score")
        winner = row["best"]["path"]
        own_wins += 1 if winner == "own-speaker-medium" else 0
        high_wins += 1 if winner == "high-substitute" else 0
        own_text = f"{own_score:.3f}" if own_score is not None else "refused"
        high_text = f"{high_score:.3f}" if high_score is not None else "refused"
        mark = "own" if winner == "own-speaker-medium" else "high"
        print(f"  {row['profile']:12s} {own_text:>12} {high_text:>11}   {mark}")
    print(f"\n  own speaker won {own_wins}, high substitute won {high_wins}")
    print(f"  trade: {report.get('trade')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
