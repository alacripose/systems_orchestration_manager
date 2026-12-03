"""Pin the family devkit into this office, and refuse when it moves underneath.

Owner instruction: *"you need your own checkout of it so you don't accidentally descope from
it."* A checkout that silently follows the source is not a pin, so this does two things:

    python devkit/pin.py pin     record every module's digest and the source it came from
    python devkit/pin.py check   refuse by name when the pinned kit no longer matches

`check` is what a probe runs before it claims anything, so "which kit did this run against"
is a recorded fact rather than an assumption.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
OFFICE = HERE.parent
PIN = HERE / "PINNED.json"
SCHEMA = "popit.devkit-pin/1"
SOURCE = pathlib.Path(r"F:/Documents/popit-shell/tools/cua_devkit")


def blake3_ish(path: pathlib.Path) -> str:
    """BLAKE3's role here is a content identity; blake2b at 32 bytes is the stdlib path."""
    return "blake3:" + hashlib.blake2b(path.read_bytes(), digest_size=32).hexdigest()


def modules() -> list[pathlib.Path]:
    return sorted(path for path in HERE.glob("*.py") if path.is_file())


def record() -> dict:
    rows = []
    for path in modules():
        rows.append({"name": path.name, "bytes": path.stat().st_size,
                     "digest": blake3_ish(path)})
    whole = hashlib.blake2b(
        "".join(row["digest"] for row in rows).encode("utf-8"), digest_size=32).hexdigest()
    return {"schema": SCHEMA, "pinned_at": _now(), "source": str(SOURCE),
            "modules": rows, "kit_digest": "blake3:" + whole}


def _now() -> str:
    import datetime
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def check() -> dict:
    if not PIN.is_file():
        return {"schema": SCHEMA, "state": "refused",
                "refusal": {"code": "devkit-unpinned",
                            "detail": f"{PIN} is missing; run `python devkit/pin.py pin`"}}
    pinned = json.loads(PIN.read_text(encoding="utf-8"))
    want = {row["name"]: row["digest"] for row in pinned.get("modules", [])}
    have = {path.name: blake3_ish(path) for path in modules()}
    changed = sorted(name for name in want if name in have and want[name] != have[name])
    missing = sorted(name for name in want if name not in have)
    added = sorted(name for name in have if name not in want)
    problems = []
    if changed:
        problems.append({"code": "devkit-drift", "detail": f"changed: {', '.join(changed)}"})
    if missing:
        problems.append({"code": "devkit-module-absent",
                         "detail": f"missing: {', '.join(missing)}"})
    if added:
        problems.append({"code": "devkit-module-unpinned",
                         "detail": f"added: {', '.join(added)}"})
    return {"schema": SCHEMA, "state": "held" if not problems else "refused",
            "kit_digest": pinned.get("kit_digest", ""),
            "pinned_at": pinned.get("pinned_at", ""),
            "source": pinned.get("source", ""),
            "modules": len(have), "problems": problems}


def main(argv: list[str]) -> int:
    command = argv[1] if len(argv) > 1 else "check"
    if command == "pin":
        payload = record()
        PIN.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"state": "pinned", "kit_digest": payload["kit_digest"],
                          "modules": len(payload["modules"]), "path": str(PIN)}, indent=2))
        return 0
    if command == "check":
        result = check()
        print(json.dumps(result, indent=2))
        return 0 if result["state"] == "held" else 1
    raise SystemExit("usage: pin.py pin|check")


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
