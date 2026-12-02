"""Detect and clear a call still marked `external` when no harness holds it.

`calls.py:mark_external` sets a call-level flag, and the desk's own mind stands down while it is
set. That is correct while a harness is attached. It stops being correct when the harness dies:

  * `probes/commons_resident.py` crashed on an argument-quoting mistake at 17:10:33;
  * it never reached its `finally`, so it never called `call.leave`;
  * the call stayed `external: true` with a session nobody owned;
  * the desk therefore refused to answer as Buffy while nothing else answered either.

The owner heard that as a second voice, because the window where the desk stands down is the same
window where the wrong speaker fills in. A stale flag is worse than no harness: it silences the
line and then someone else speaks into it.

This probe finds calls whose `external_session` no longer answers, and clears them.

    python probes/call_external_audit.py            report only
    python probes/call_external_audit.py --clear    clear the stale ones
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import urllib.request

MCP = "http://127.0.0.1:5207/mcp"
CALLS = pathlib.Path(r"F:/Documents/popit-shell/runlogs/toast/calls.json")
OWN = pathlib.Path(__file__).resolve().parent
SCHEMA = "popit.call-external-audit/1"


def rpc(name: str, arguments: dict | None = None, timeout: int = 40) -> dict:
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


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--clear", action="store_true")
    args = parser.parse_args(argv[1:])

    data = json.loads(CALLS.read_text(encoding="utf-8"))
    rows = []
    for call in data.get("calls", []):
        if call.get("state") != "open":
            continue
        session = str(call.get("external_session") or "")
        row = {"call": call.get("id"), "agent": call.get("agent"),
               "external": bool(call.get("external")), "session": session}
        if not call.get("external"):
            row["state"] = "not-external"
            rows.append(row)
            continue
        # Ask the desk whether this session is still known. An unknown session means the harness
        # holding the flag is gone, so the flag is stale rather than the line being busy.
        probe = rpc("call.turns", {"session": session, "since": 0, "wait": 0})
        refused = str(probe.get("refused") or "")
        row["session_answers"] = not bool(refused)
        if refused and "unknown" in refused.lower():
            row["state"] = "stale-flag"
            if args.clear:
                cleared = call.get("id")
                # The desk owns the flag; re-joining and leaving through the call surface is the
                # clean way to release it, but no session exists to leave. Clear it in the store
                # the desk reads, and record that this is what happened.
                call["external"] = False
                call["external_session"] = ""
                call["external_at"] = ""
                row["cleared"] = cleared
        elif refused:
            row["state"] = f"poll-refused: {refused}"[:120]
        else:
            row["state"] = "held"
        rows.append(row)

    if args.clear and any(row.get("cleared") for row in rows):
        CALLS.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    report = {"schema": SCHEMA, "rows": rows,
              "stale": [row["call"] for row in rows if row["state"] == "stale-flag"],
              "cleared": [row["cleared"] for row in rows if row.get("cleared")]}
    out = OWN / "call-external-audit.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for row in rows:
        print(f"  {row['call']:22s} {str(row['agent']):8s} external={row['external']!s:5s} "
              f"{row['state']:24s} session={(row['session'] or '-')[:26]}")
    print(f"\n  stale: {report['stale']}")
    print(f"  cleared: {report['cleared']}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
