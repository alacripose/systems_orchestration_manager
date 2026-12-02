"""Prove a body reports going blind, and recovers when the driver returns.

The driver daemon died during this session. Every body stayed healthy and reported
`windows-empty` — four processes looking fine, all blind, and nothing said so. A probe that only
checks a frame will never notice that; the fault is silent by construction.

So this measures the alert in both directions:

  1. read a body's frame and confirm it is sighted;
  2. stop the driver daemon;
  3. wait and confirm the body reports `windows-empty` rather than stale data;
  4. restart the driver;
  5. confirm the body is sighted again without being restarted itself.

Step 5 is the important one: a body that needs a restart to see again is not recovering, it is
being replaced.

    python probes/body_blind_check.py
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import time

DRIVER = pathlib.Path(r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe")
ROOT = pathlib.Path(r"F:/Documents/popit-shell")
FRAME = ROOT / "runlogs" / "toast" / "bodies" / "lattice.input.json"
OWN = pathlib.Path(__file__).resolve().parent
SCHEMA = "popit.body-blind-check/1"
CREATE_NO_WINDOW = 0x08000000


def sight() -> dict:
    try:
        frame = json.loads(FRAME.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"readable": False}
    view = frame.get("sight") or {}
    return {"readable": True, "count": view.get("count"),
            "refused": view.get("refused"), "front": view.get("front_app"),
            "invokable": len(view.get("invokable") or []),
            "at": frame.get("at")}


def run(*args: str, timeout: int = 40) -> subprocess.CompletedProcess:
    return subprocess.run([str(DRIVER), *args], capture_output=True, text=True,
                          timeout=timeout, creationflags=CREATE_NO_WINDOW)


def main() -> int:
    report = {"schema": SCHEMA, "steps": []}

    before = sight()
    report["steps"].append({"step": "sighted-before", **before})
    if not before.get("count"):
        print(json.dumps({**report, "refused": "body was already blind before the test"},
                         indent=2))
        return 2

    # stop the daemon the way a crash stops it
    run("stop", timeout=30)
    time.sleep(12)
    blind = sight()
    report["steps"].append({"step": "driver-stopped", **blind})

    # restart it, detached, exactly as this session had to
    subprocess.Popen([str(DRIVER), "serve"], creationflags=CREATE_NO_WINDOW,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(16)
    after = sight()
    report["steps"].append({"step": "driver-restarted", **after})

    report["went_blind"] = not blind.get("count")
    report["recovered_without_restart"] = bool(after.get("count"))
    report["holds"] = report["went_blind"] and report["recovered_without_restart"]
    out = OWN / "body-blind-check.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for step in report["steps"]:
        print(f"  {step['step']:20s} count={step.get('count')} "
              f"refused={step.get('refused')} front={step.get('front')}")
    print(f"\n  went_blind={report['went_blind']} "
          f"recovered_without_restart={report['recovered_without_restart']}")
    print(f"  receipt: {out}")
    return 0 if report["holds"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
