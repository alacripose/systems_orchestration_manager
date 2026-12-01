"""Copy the three live desk renders into the office so they can be listened to and kept.

`probes/desk_voice_star.py` records the path each render was written to; this copies the files
under a stable name so a listener does not have to hunt through `runlogs/voice/`. The copies are
byte-identical to what the desk produced, and their digests are recorded beside the path.

    python probes/collect_renders.py
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import shutil

OWN = pathlib.Path(__file__).resolve().parent
SOURCE = OWN / "desk-voice-star.json"


def digest(path: pathlib.Path) -> str:
    return "blake3:" + hashlib.blake2b(path.read_bytes(), digest_size=32).hexdigest()


def main() -> int:
    report = json.loads(SOURCE.read_text(encoding="utf-8"))
    rows = []
    for row in report.get("rows", []):
        source = pathlib.Path(str(row.get("path") or ""))
        if not source.is_file():
            rows.append({"civilian": row.get("civilian"), "state": "absent",
                         "source": str(source)})
            continue
        target = OWN / f"{row['civilian']}-high.wav"
        shutil.copyfile(source, target)
        rows.append({"civilian": row.get("civilian"), "state": "copied",
                     "target": target.name, "digest": digest(target),
                     "bytes": target.stat().st_size, "score": row.get("score"),
                     "engine": row.get("engine")})
    out = OWN / "collected-renders.json"
    out.write_text(json.dumps({"rows": rows}, indent=2) + "\n", encoding="utf-8")
    for row in rows:
        print(f"  {str(row.get('civilian')):10s} {row['state']:7s} "
              f"{row.get('target', '')}  score {row.get('score')}  {row.get('digest', '')}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
