"""Join the commons, say a line, read it back, and stay joined — the sequence Buffy needs.

The owner's instruction: *"buffy also needs a mission prompt for connecting to the call like you
have with mcp and staying connected so you me buffy and qwen can all work together."*

So this probe proves the sequence before it is written into a mission, because a mission that
has not been run is a guess. The four tools are the whole surface:

    call.join   {agent, profile}      -> a session cursor
    call.turns  {session, since, wait} -> owner speech, siblings, call edges since the cursor
    call.say    {session, text}        -> a line archived as this agent
    call.leave  {session}              -> hand the lane back to the local mind

"A cursor" is the whole staying-connected mechanism: `turns` long-polls and returns rows after
`since`, and its own answer carries the next cursor. A listener that reuses the last cursor is
live; one that starts at zero replays archived history, which is the failure recorded in
`docs/2026-12-01-lattice-answered-archived-history.md`.

    python probes/commons_join.py --agent Buffy --dry-run
    python probes/commons_join.py --agent Buffy --say "Buffy on the commons."
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request

SCHEMA = "popit.commons-join/1"
MCP = "http://127.0.0.1:5207/mcp"
OWN = pathlib.Path(__file__).resolve().parent


def rpc(name: str, arguments: dict, ident: int = 1, timeout: int = 120) -> dict:
    body = json.dumps({"jsonrpc": "2.0", "id": ident, "method": "tools/call",
                       "params": {"name": name, "arguments": arguments}}).encode("utf-8")
    request = urllib.request.Request(MCP, data=body,
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read() or b"{}")
    if "error" in payload:
        return {"refused": payload["error"]}
    try:
        return json.loads(payload["result"]["content"][0]["text"])
    except (KeyError, IndexError, ValueError):
        return {"refused": "unexpected-shape", "raw": str(payload)[:300]}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--agent", default="Buffy")
    parser.add_argument("--profile", default="")
    parser.add_argument("--say", default="")
    parser.add_argument("--wait", type=int, default=20)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--keep-joined", action="store_true",
                        help="leave the session joined rather than calling call.leave")
    args = parser.parse_args(argv[1:])

    report = {"schema": SCHEMA, "agent": args.agent, "steps": []}

    joined = rpc("call.join", {"agent": args.agent, "profile": args.profile})
    report["join"] = joined
    report["steps"].append("call.join")
    session = str(joined.get("session") or joined.get("id") or "")
    cursor = joined.get("cursor")
    report["session"] = session
    report["cursor_from_join"] = cursor
    if not session:
        report["refused"] = "join-returned-no-session"
        print(json.dumps(report, indent=2))
        return 1
    if args.dry_run:
        report["note"] = "dry run: joined, with no line spoken and no poll"
        print(json.dumps(report, indent=2))
        return 0

    if cursor is None:
        # Never assume; ask the desk for the current head instead of starting at zero.
        polled = rpc("call.turns", {"session": session, "wait": 0})
        cursor = polled.get("cursor")
        report["cursor_from_turns"] = cursor
    report["steps"].append("call.turns")

    if args.say:
        spoken = rpc("call.say", {"session": session, "text": args.say})
        report["say"] = spoken
        report["steps"].append("call.say")
        time.sleep(0.4)

    turns = rpc("call.turns", {"session": session,
                               "since": cursor if cursor is not None else 0,
                               "wait": args.wait}, timeout=args.wait + 60)
    report["turns"] = turns
    report["steps"].append("call.turns(long-poll)")
    report["next_cursor"] = turns.get("cursor")
    lines = turns.get("turns") or turns.get("lines") or []
    report["lines_seen"] = len(lines)
    report["saw_own_line"] = any(args.say and args.say[:24] in str(row.get("text", ""))
                                 for row in lines) if args.say else None

    if not args.keep_joined:
        report["leave"] = rpc("call.leave", {"session": session})
        report["steps"].append("call.leave")
    out = OWN / "commons-join.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in
                      ("schema", "agent", "session", "cursor_from_join", "next_cursor",
                       "lines_seen", "saw_own_line", "steps") if key in report}, indent=2))
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
