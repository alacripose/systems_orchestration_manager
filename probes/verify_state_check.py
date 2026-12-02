"""Verify a window's state with the driver's own deterministic predicates.

`verify_state` is the instrument the press has been missing. It takes a list of predicates and
polls them, returning per-predicate `satisfied` / `refused` / `unknown` plus whether the answer was
stable — so a claim about a window does not have to rest on my own before-and-after comparison.

Its answers on this machine are already worth recording, and they are the point of this probe:

  * on a native window it returns `status: satisfied`, `stable: true`;
  * on the desk it returns `unknown` with `unknown_reason: "untrusted_source"`.

The second is the driver independently confirming what `docs/2026-12-01-why-the-pinned-press-does-
nothing.md` concluded by measurement: the desk's tree cannot be trusted, which is why a press there
is delivered and discarded.

Predicates are passed as a JSON file rather than a command-line argument, because PowerShell strips
the quotes around JSON field names and the payload then fails to parse — the same failure that has
produced four wrong driver call forms in this project already.

    python probes/verify_state_check.py --pid 12152 --window-id 395210 --label "This PC"
    python probes/verify_state_check.py --desk --label "Pin"
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
DRIVER = r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe"
SCHEMA = "popit.verify-state-check/1"


def driver_tool(name: str, arguments: dict, timeout: int = 90) -> dict:
    done = subprocess.run([DRIVER, "call", name], input=json.dumps(arguments),
                          capture_output=True, text=True, timeout=timeout)
    try:
        outer = json.loads(done.stdout or "{}")
    except json.JSONDecodeError:
        return {"refused": "driver-shape", "detail": (done.stdout or "")[:200]}
    if isinstance(outer, dict) and "structuredContent" in outer:
        return outer.get("structuredContent") or {}
    return outer


def desk_window() -> dict:
    for row in driver_tool("list_windows", {}).get("windows") or []:
        if "popit" in str(row.get("title") or "").lower():
            return {"pid": row.get("pid"), "window_id": row.get("window_id"),
                    "title": row.get("title"), "host": row.get("app_name")}
    return {}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pid", type=int, default=0)
    parser.add_argument("--window-id", type=int, default=0)
    parser.add_argument("--label", default="Pin")
    parser.add_argument("--desk", action="store_true",
                        help="verify against the desk window instead of explicit ids")
    args = parser.parse_args(argv[1:])

    if args.desk:
        window = desk_window()
        if not window:
            print(json.dumps({"schema": SCHEMA, "refused": "desk-window-not-found"}, indent=2))
            return 2
        pid, window_id = window["pid"], window["window_id"]
        host = window.get("host")
    else:
        pid, window_id = args.pid, args.window_id
        host = next((row.get("app_name") for row in driver_tool("list_windows", {})
                     .get("windows") or [] if int(row.get("pid") or 0) == pid), "")

    expect = [{"window": {"exists": True}},
              {"element": {"selector": {"label_contains": args.label}, "exists": True}}]
    answer = driver_tool("verify_state", {"pid": pid, "window_id": window_id,
                                          "expect": expect})
    predicates = answer.get("predicates") or []
    report = {
        "schema": SCHEMA, "window": {"pid": pid, "window_id": window_id, "host": host},
        "label": args.label, "expect": expect,
        "status": answer.get("status"), "stable": answer.get("stable"),
        "samples": answer.get("samples"), "elapsed_ms": answer.get("elapsed_ms"),
        "predicates": [{"index": entry.get("index"), "status": entry.get("status"),
                        "unknown_reason": entry.get("unknown_reason"),
                        "observed": entry.get("observed_json")} for entry in predicates],
        "refused": answer.get("refused") or "",
    }
    reasons = [entry.get("unknown_reason") for entry in predicates if entry.get("unknown_reason")]
    report["distinct_unknown_reasons"] = sorted({r for r in reasons if r})
    out = OWN / "verify-state-check.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  window {host} (pid {pid}) · label {args.label!r}")
    print(f"  status={report['status']} stable={report['stable']} "
          f"samples={report['samples']} elapsed={report['elapsed_ms']}ms")
    for entry in report["predicates"]:
        print(f"    [{entry['index']}] {entry['status']:10s} "
              f"{str(entry.get('unknown_reason') or ''):20s} "
              f"{str(entry.get('observed'))[:70]}")
    print(f"\n  unknown_reasons: {report['distinct_unknown_reasons'] or 'none'}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
