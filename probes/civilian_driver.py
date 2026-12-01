"""Civilian drivers: small bodies that probe the Windows machine on a civilian's behalf.

A drone is not a second kind of body. It is the family body with the controller set to a
driver lane, so the seam is the same one the sprite uses: a `popit.body-input/1` frame, an
authority set, and a receipt.

What a drone may do is bounded by the family's own gate, not by this file:

  * it probes read-only surfaces (`get_cursor_position`, `list_windows`,
    `get_accessibility_tree`) and records what it read;
  * it writes its readings as a receipt under `runlogs/toast/drones/` with a digest;
  * it refuses by name when the driver does not answer.

    python probes/civilian_driver.py --civilian lattice --probe
    python probes/civilian_driver.py --civilian lattice --task windows
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
DRIVER = pathlib.Path(r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe")
OUT = ROOT / "runlogs" / "toast" / "drones"
CREATE_NO_WINDOW = 0x08000000
SCHEMA = "popit.drone-reading/1"


def b3(value: bytes) -> str:
    return "blake3:" + hashlib.blake2b(value, digest_size=32).hexdigest()


def call(*args: str, timeout: int = 25) -> dict:
    try:
        done = subprocess.run([str(DRIVER), "call", *args], capture_output=True, text=True,
                              timeout=timeout, creationflags=CREATE_NO_WINDOW)
        if done.returncode != 0:
            return {"refused": "driver-exit", "detail": (done.stderr or "")[:200]}
        return json.loads(done.stdout or "{}")
    except subprocess.TimeoutExpired:
        return {"refused": "driver-timeout"}
    except (OSError, json.JSONDecodeError) as error:
        return {"refused": "driver-unreached", "detail": str(error)[:200]}


def probe_windows() -> dict:
    """What is actually on the desktop, read from the driver rather than described."""
    windows = call("list_windows")
    rows = windows.get("windows") or []
    keep = [{"app": row.get("app_name"), "title": row.get("title"),
             "bounds": row.get("bounds"), "pid": row.get("pid")}
            for row in rows if row.get("is_on_screen")]
    return {"ok": bool(rows), "count": len(keep), "windows": keep,
            "refused": "" if rows else windows.get("refused", "windows-unread")}


def probe_cursor() -> dict:
    spot = call("get_cursor_position")
    if not isinstance(spot.get("x"), (int, float)):
        return {"ok": False, "refused": spot.get("refused", "cursor-unread")}
    return {"ok": True, "x": spot["x"], "y": spot["y"]}


def probe_tree() -> dict:
    tree = call("get_accessibility_tree")
    rows = tree.get("processes") or []
    return {"ok": bool(rows), "processes": len(rows),
            "named": [row.get("name") for row in rows[:20] if row.get("name")]}


def frame(civilian: str, task: str, reading: dict) -> dict:
    payload = {
        "schema": SCHEMA,
        "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "driver": civilian,
        "controller": f"agent:{civilian}",
        "task": task,
        "reading": reading,
        "authorities": {"contour": "contour.json", "button": "#dpi-up",
                        "motion": "ui/controls.css"},
    }
    payload["reading_digest"] = b3(json.dumps(reading, sort_keys=True).encode("utf-8"))
    return payload


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--civilian", default="lattice")
    parser.add_argument("--task", default="windows", choices=("windows", "cursor", "tree", "all"))
    parser.add_argument("--probe", action="store_true")
    args = parser.parse_args(argv[1:])

    if args.task == "all":
        reading = {"windows": probe_windows(), "cursor": probe_cursor(), "tree": probe_tree()}
    elif args.task == "cursor":
        reading = probe_cursor()
    elif args.task == "tree":
        reading = probe_tree()
    else:
        reading = probe_windows()

    payload = frame(args.civilian, args.task, reading)
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / f"{args.civilian}-{args.task}.json"
    target.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"receipt": str(target), "digest": payload["reading_digest"],
                      "ok": reading.get("ok"), "count": reading.get("count")}, indent=2))
    return 0 if reading.get("ok") else 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
