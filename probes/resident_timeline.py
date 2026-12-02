"""Print a resident session's timeline, so a churn loop is visible instead of inferred.

`commons-resident.jsonl` records one JSON row per event with a wall-clock timestamp. Reading it as
a timeline shows immediately whether a resident held its line, was reaped, rejoined, or gave up —
which prose about the same events does not.

    python probes/resident_timeline.py
"""
from __future__ import annotations

import collections
import json
import pathlib

OWN = pathlib.Path(__file__).resolve().parent
LOG = OWN / "commons-resident.jsonl"


def main() -> int:
    if not LOG.is_file():
        raise SystemExit("no commons-resident.jsonl yet")
    rows = [json.loads(line) for line in LOG.read_text(encoding="utf-8").splitlines()
            if line.strip()]
    if not rows:
        raise SystemExit("resident log is empty")
    start = rows[0]["at"]
    kinds = collections.Counter(row["event"] for row in rows)
    print(f"  {'offset':>9}  {'event':14s} detail")
    for row in rows:
        offset = f"+{row['at'] - start:7.1f}s"
        detail = (row.get("refused") or row.get("text") or row.get("session")
                  or row.get("state") or "")
        # Strip a byte-order mark: a line read from a UTF-8 file with `Set-Content` can carry one,
        # and printing it raises `UnicodeEncodeError` on a cp1252 console, which killed this probe
        # mid-report.
        detail = str(detail).replace("\ufeff", "").encode("ascii", "replace").decode("ascii")
        print(f"  {offset:>9}  {row['event']:14s} {detail[:80]}")
    span = rows[-1]["at"] - start
    print(f"\n  span {span:.1f}s   events {dict(kinds)}")
    reaped = kinds.get("poll-refused", 0)
    rejoined = kinds.get("rejoined", 0)
    if reaped and not rejoined:
        print("  refused polls with no rejoin: the resident gave up rather than recovering")
    elif reaped and rejoined:
        print(f"  churned {reaped} refusal(s) and rejoined {rejoined} time(s)")
    else:
        print("  held without a refusal")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
