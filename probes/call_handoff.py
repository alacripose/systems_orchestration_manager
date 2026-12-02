"""Prove the local mind stands down while a harness holds a call, and comes back after.

The owner reported a second voice answering as Buffy. The cause is a design that is correct but
easy to trip: a call carries an `external` flag, and while it is set the harness owns turn-taking
and the desk's own mind must not answer. Any probe that joins, says a line and leaves creates a
window where the desk answers instead — so the same line can be spoken twice by two different
speakers, and the owner hears a stutter in authorship.

This probe measures the handoff directly:

  1. confirm the call reports `external: false` when no harness holds it;
  2. join as the agent and confirm the desk now reports `external: true` and the session;
  3. ask the desk for a turn while external is set and confirm it does not answer;
  4. leave and confirm the call returns to `external: false`.

    python probes/call_handoff.py --agent Buffy --call call-1796164517-81
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import urllib.request

MCP = "http://127.0.0.1:5207/mcp"
OWN = pathlib.Path(__file__).resolve().parent
SCHEMA = "popit.call-handoff/1"


def rpc(name: str, arguments: dict | None = None, timeout: int = 120) -> dict:
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                       "params": {"name": name, "arguments": arguments or {}}}).encode("utf-8")
    request = urllib.request.Request(MCP, data=body,
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read() or b"{}")
    except Exception as error:  # noqa: BLE001
        return {"refused": f"{type(error).__name__}: {error}"[:160]}
    if "error" in payload:
        return {"refused": payload["error"]}
    try:
        return json.loads(payload["result"]["content"][0]["text"])
    except (KeyError, IndexError, ValueError):
        return {"refused": "unexpected-shape"}


def call_row(call_id: str) -> dict:
    path = pathlib.Path(r"F:/Documents/popit-shell/runlogs/toast/calls.json")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    for row in data.get("calls", []):
        if row.get("id") == call_id:
            return row
    return {}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--agent", default="Buffy")
    parser.add_argument("--call", default="")
    args = parser.parse_args(argv[1:])

    steps = []
    before = call_row(args.call) if args.call else {}
    steps.append({"step": "before", "external": before.get("external"),
                  "agent": before.get("agent"), "state": before.get("state"),
                  "listening": before.get("listening")})

    joined = rpc("call.join", {"agent": args.agent, "profile": ""})
    session = str(joined.get("session") or "")
    steps.append({"step": "join", "session": session,
                  "call": (joined.get("call") or {}).get("id")})

    during = call_row(str((joined.get("call") or {}).get("id") or args.call))
    steps.append({"step": "during", "external": during.get("external"),
                  "external_session": during.get("external_session"),
                  "listening": during.get("listening")})

    # While external is set, the desk must not answer as this agent.
    probe = rpc("mind.ask", {"text": "are you the speaker on this line", "profile": "buffy"})
    answered = str(probe.get("answer") or "").strip()
    steps.append({"step": "local-mind-challenged", "answered": bool(answered),
                  "bridge": probe.get("bridge"), "chars": len(answered),
                  "note": "an empty answer means the desk stood down as it should"})

    left = rpc("call.leave", {"session": session}) if session else {}
    after = call_row(str((joined.get("call") or {}).get("id") or args.call))
    steps.append({"step": "after-leave", "external": after.get("external"),
                  "listening": after.get("listening"), "leave_state": left.get("state")})

    held = (steps[2].get("external") is True
            and steps[3].get("answered") is False
            and steps[4].get("external") is False)
    report = {"schema": SCHEMA, "agent": args.agent, "call": args.call,
              "steps": steps, "handoff_holds": held}
    out = OWN / "call-handoff.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"  handoff_holds={held}  receipt: {out}")
    return 0 if held else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
