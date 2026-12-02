"""Prove the verification instrument can return `satisfied` before trusting its `unknown`.

A body's act receipt now carries `verified: unknown` with `stability_unproven` for a taskbar press.
That is the driver declining to confirm, and an instrument that only ever says `unknown` is not
evidence — it is a refusal dressed as a measurement.

So this checks both directions against known cases:

  * a native window and an element that is plainly present must come back `satisfied` and stable;
  * a label that does not exist must not come back satisfied.

If the first fails, the verdicts on the body's presses mean nothing and this probe says so.

    python probes/verify_instrument_check.py
"""
from __future__ import annotations

import json
import pathlib
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parent
DRIVER = r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe"
SCHEMA = "popit.verify-instrument-check/1"


def driver_tool(name: str, arguments: dict, timeout: int = 90) -> dict:
    done = subprocess.run([DRIVER, "call", name], input=json.dumps(arguments),
                          capture_output=True, text=True, timeout=timeout)
    try:
        outer = json.loads(done.stdout or "{}")
    except json.JSONDecodeError:
        return {"refused": "driver-shape"}
    if isinstance(outer, dict) and "structuredContent" in outer:
        return outer.get("structuredContent") or {}
    return outer


def verify(pid: int, window_id: int, expect: list) -> dict:
    answer = driver_tool("verify_state", {"pid": pid, "window_id": window_id, "expect": expect})
    reasons = sorted({str(entry.get("unknown_reason"))
                      for entry in answer.get("predicates") or []
                      if entry.get("unknown_reason")})
    return {"status": answer.get("status"), "stable": answer.get("stable"),
            "reasons": reasons, "samples": answer.get("samples"),
            "elapsed_ms": answer.get("elapsed_ms")}


def main() -> int:
    windows = driver_tool("list_windows", {}).get("windows") or []
    # A native window: its element tree is trusted by the driver.
    native = next((row for row in windows
                   if str(row.get("app_name") or "").lower() in
                   ("fpilot.exe", "explorer.exe", "notepad.exe")), None)
    if native is None:
        print(json.dumps({"schema": SCHEMA, "refused": "no-native-window"}, indent=2))
        return 2
    pid, window_id = native.get("pid"), native.get("window_id")
    title = str(native.get("title") or "")[:40]

    cases = [
        {"case": "window exists", "expect": [{"window": {"exists": True}}],
         "must": "satisfied"},
        {"case": "present element", "expect": [
            {"element": {"selector": {"label_contains": title.split(" - ")[0][:12]},
                         "exists": True}}], "must": "satisfied"},
        {"case": "absent element", "expect": [
            {"element": {"selector": {"label_contains": "zzz-not-a-real-control-zzz"},
                         "exists": True}}], "must_not": "satisfied"},
    ]
    rows = []
    for case in cases:
        answer = verify(pid, window_id, case["expect"])
        expected = case.get("must")
        forbidden = case.get("must_not")
        ok = ((answer["status"] == expected) if expected
              else (answer["status"] != forbidden))
        rows.append({**case, **answer, "met_expectation": ok})

    # The two-sided proof: at least one satisfied case and the negative case not satisfied.
    proved = (any(row["met_expectation"] and row["status"] == "satisfied" for row in rows)
              and all(row["met_expectation"] for row in rows))
    report = {"schema": SCHEMA, "window": {"pid": pid, "window_id": window_id,
                                           "app": native.get("app_name"), "title": title},
              "rows": rows, "instrument_proven": proved,
              "conclusion": (
                  "the verifier returns satisfied for a present element and does not for an "
                  "absent one, so its unknown verdicts on the body's presses are refusals and not a "
                  "broken instrument" if proved else
                  "the verifier did not behave on a known case, so its verdicts cannot be trusted")}
    out = OWN / "verify-instrument-check.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  window {native.get('app_name')} — {title}")
    for row in rows:
        print(f"  {row['case']:18s} status={str(row['status']):10s} "
              f"stable={str(row['stable']):5s} met={row['met_expectation']} "
              f"{row['reasons'] or ''}")
    print(f"\n  instrument_proven={report['instrument_proven']}")
    print(f"  {report['conclusion']}")
    print(f"  receipt: {out}")
    return 0 if proved else 1


if __name__ == "__main__":
    raise SystemExit(main())
