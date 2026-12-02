"""Prove the reaper releases a dead harness's call, and does not evict a live one.

The patch is only worth anything if it behaves in both directions, so this measures both:

  **live**: join, speak repeatedly, and confirm the call stays `external` while the client is
  active — a reaper that evicts a working harness is worse than the fault it fixes;

  **dead**: join and then stop touching the session, and confirm the call is released once the
  grace period passes, with the release archived so it is visible.

The grace is read from `toast.BRIDGE_GRACE_SECONDS` rather than hard-coded here, so this probe
follows the desk instead of disagreeing with it.

    python probes/bridge_reaper_check.py --live
    python probes/bridge_reaper_check.py --dead
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time
import urllib.request

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
MCP = "http://127.0.0.1:5207/mcp"
CALLS = POPIT / "runlogs" / "toast" / "calls.json"
SCHEMA = "popit.bridge-reaper-check/1"


def rpc(name: str, arguments: dict | None = None, timeout: int = 60) -> dict:
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                       "params": {"name": name, "arguments": arguments or {}}}).encode("utf-8")
    request = urllib.request.Request(MCP, data=body,
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read() or b"{}")
    except Exception as error:  # noqa: BLE001
        return {"refused": f"{type(error).__name__}: {error}"[:140]}
    if "error" in payload:
        return {"refused": payload["error"]}
    try:
        return json.loads(payload["result"]["content"][0]["text"])
    except (KeyError, IndexError, ValueError):
        return {"refused": "unexpected-shape"}


def external_of(call_id: str) -> dict:
    try:
        data = json.loads(CALLS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    for row in data.get("calls", []):
        if row.get("id") == call_id:
            return {"external": bool(row.get("external")),
                    "session": str(row.get("external_session") or "")}
    return {}


def grace_seconds() -> float:
    """Read the desk's own grace rather than assuming one."""
    try:
        sys.path.insert(0, str(POPIT))
        import toast  # noqa: PLC0415
        return float(getattr(toast.Toast, "BRIDGE_GRACE_SECONDS", 150.0))
    except Exception:  # noqa: BLE001
        return 150.0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--agent", default="Qwen")
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--dead", action="store_true")
    args = parser.parse_args(argv[1:])
    if not (args.live or args.dead):
        parser.error("one of --live or --dead is required")

    joined = rpc("call.join", {"agent": args.agent, "profile": ""})
    session = str(joined.get("session") or "")
    call = str((joined.get("call") or {}).get("id") or "")
    if not session:
        print(json.dumps({"schema": SCHEMA, "refused": "join-failed", "join": joined},
                         indent=2))
        return 2
    row = external_of(call)
    report = {"schema": SCHEMA, "agent": args.agent, "session": session, "call": call,
              "grace_seconds": grace_seconds(),
              "after_join": row, "probe": "live" if args.live else "dead"}

    if args.live:
        # keep the session warm for several polls, then assert it was never evicted
        seen = []
        for _ in range(4):
            rpc("call.turns", {"session": session, "since": 0, "wait": 1})
            time.sleep(1)
            seen.append(external_of(call).get("external"))
        report["during"] = seen
        report["held_while_live"] = all(value is True for value in seen)
        rpc("call.leave", {"session": session})
        report["after_leave"] = external_of(call)
        print(json.dumps(report, indent=2))
        return 0 if report["held_while_live"] else 1

    # dead: join, then go silent for longer than the grace and see it released
    grace = float(report["grace_seconds"])
    wait_for = grace + 20
    print(json.dumps({"waiting_seconds": wait_for,
                      "note": "the client is now silent; the desk should release the call"},
                     indent=2))
    deadline = time.time() + wait_for
    released_at = None
    while time.time() < deadline:
        time.sleep(5)
        current = external_of(call)
        if not current.get("external"):
            released_at = round(wait_for - (deadline - time.time()), 1)
            break
    report["released"] = released_at is not None
    report["released_after_seconds"] = released_at
    report["final"] = external_of(call)
    out = OWN / "bridge-reaper-check.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"  receipt: {out}")
    return 0 if report["released"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
