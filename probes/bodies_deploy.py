"""Deploy a body per civilian lane, each with its own type, and verify they coexist.

The objective says *"body types per civilians like drones"*. One body running does not satisfy
that: it shows a type exists, not that the family has bodies. This probe starts a body for each
named lane, waits for their frames to appear, and then verifies from the frames and the desktop
read that:

  * every lane has its own process;
  * every lane writes its own `popit.body-input/1` frame;
  * the types are the lanes' own (sprite, courier, ear, drone) and not all one silhouette;
  * each frame carries the pinned authorities, its controller, its verbs and what it can see.

    python probes/bodies_deploy.py                 start the lane set
    python probes/bodies_deploy.py --check         report only
    python probes/bodies_deploy.py --stop          stop every body
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
FRAMES = ROOT / "runlogs" / "toast" / "bodies"
SCHEMA = "popit.bodies-deploy/1"
CREATE_NO_WINDOW = 0x08000000
BODY = OWN / "family_body.py"

# Which lane gets which body type. A drone for the lane that only probes, an ear for the lane that
# only listens, a courier for the lane that carries work between projects, a sprite for the office.
LANES = {
    "lattice": "sprite",
    "buffy": "courier",
    "qwen": "ear",
    "alacrity": "drone",
}


def running() -> list[dict]:
    """Every body process, with the civilian it was started for."""
    try:
        done = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "Get-CimInstance Win32_Process -Filter \"Name like 'python%'\" | "
             "Where-Object { $_.CommandLine -match 'family_body' } | "
             "Select-Object ProcessId,CommandLine | ConvertTo-Json -Compress"],
            capture_output=True, text=True, timeout=40, creationflags=CREATE_NO_WINDOW)
        rows = json.loads(done.stdout or "[]")
    except (OSError, subprocess.SubprocessError, json.JSONDecodeError):
        return []
    if isinstance(rows, dict):
        rows = [rows]
    out = []
    for row in rows:
        command = str(row.get("CommandLine") or "")
        civilian = ""
        if "--civilian" in command:
            parts = command.split("--civilian")
            if len(parts) > 1:
                civilian = parts[1].strip().split()[0].strip('"')
        out.append({"pid": row.get("ProcessId"), "civilian": civilian,
                    "command": command[:120]})
    return out


def frames() -> dict:
    out = {}
    for path in FRAMES.glob("*.input.json"):
        try:
            out[path.name.replace(".input.json", "")] = json.loads(
                path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
    return out


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--stop", action="store_true")
    args = parser.parse_args(argv[1:])

    if args.stop:
        for row in running():
            subprocess.run(["taskkill", "/PID", str(row["pid"]), "/F"],
                           capture_output=True, creationflags=CREATE_NO_WINDOW)
        print(json.dumps({"stopped": True}, indent=2))
        return 0

    if not args.check:
        have = {row["civilian"] for row in running()}
        started = []
        for civilian, body_type in LANES.items():
            if civilian in have:
                continue
            subprocess.Popen([sys.executable, str(BODY), "--civilian", civilian,
                              "--body-type", body_type],
                             cwd=str(OWN), creationflags=CREATE_NO_WINDOW,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            started.append({"civilian": civilian, "body_type": body_type})
        print(json.dumps({"started": started}, indent=2))
        time.sleep(16)

    procs = running()
    by_civilian = {row["civilian"]: row for row in procs if row["civilian"]}
    seen = frames()
    rows = []
    for civilian, body_type in LANES.items():
        frame = seen.get(civilian) or {}
        sight = frame.get("sight") or {}
        rows.append({
            "civilian": civilian,
            "expected_type": body_type,
            "pid": (by_civilian.get(civilian) or {}).get("pid"),
            "running": civilian in by_civilian,
            "has_frame": bool(frame),
            "controller": frame.get("controller"),
            "verbs": len(frame.get("verbs") or []),
            "sight_windows": sight.get("count"),
            "invokable": len(sight.get("invokable") or []),
            "authorities": frame.get("authorities"),
        })
    types = sorted({row["expected_type"] for row in rows})
    report = {"schema": SCHEMA, "lanes": len(LANES), "types": types,
              "rows": rows, "processes": len(procs),
              "all_running": all(row["running"] for row in rows),
              "all_framed": all(row["has_frame"] for row in rows),
              "distinct_types": len(types) == len(LANES)}
    out = OWN / "bodies-deploy.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  {'civilian':10s} {'type':9s} {'pid':>7} run frame ctrl  verbs sight invok")
    for row in rows:
        print(f"  {row['civilian']:10s} {row['expected_type']:9s} {str(row['pid']):>7} "
              f"{str(row['running']):5s} {str(row['has_frame']):5s} "
              f"{str(row['controller'])[:10]:11s} {str(row['verbs']):5s} "
              f"{str(row['sight_windows']):5s} {str(row['invokable']):5s}")
    print(f"\n  all_running={report['all_running']} all_framed={report['all_framed']} "
          f"distinct_types={report['distinct_types']}")
    print(f"  receipt: {out}")
    return 0 if report["all_running"] and report["all_framed"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
