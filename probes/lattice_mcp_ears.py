"""Lattice's ears, on the live MCP surface.

The mistake this replaces read `archive.jsonl` by hand and started at cursor zero, so four
months of history arrived as if it were this afternoon. The toast already exposes the right
surface: `/mcp` with `call.join`, `call.turns`, `call.say`, `call.leave`, where `call.turns`
long-polls only rows after a cursor and advances it.

So this client never touches the archive. It joins as Lattice, keeps the cursor the surface
hands it, and prints what actually arrives. `--once` reads one batch and exits; the default
loop polls forever.

    python probes/lattice_mcp_ears.py            # poll forever
    python probes/lattice_mcp_ears.py --once     # one batch, print, exit
    python probes/lattice_mcp_ears.py --say "x"  # say one line on the call
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request

ENDPOINT = "http://127.0.0.1:5207/mcp"
AGENT = "Lattice"
PROFILE = "lattice"
SESSION_FILE = None
_id = 0


def rpc(method: str, params: dict | None = None, timeout: float = 60.0) -> dict:
    global _id
    _id += 1
    body = json.dumps({"jsonrpc": "2.0", "id": _id, "method": method,
                       "params": params or {}}).encode("utf-8")
    request = urllib.request.Request(ENDPOINT, data=body,
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read() or b"{}")


def tool(name: str, args: dict | None = None, timeout: float = 60.0) -> dict:
    payload = rpc("tools/call", {"name": name, "arguments": args or {}}, timeout=timeout)
    if "error" in payload:
        raise SystemExit("mcp error: " + json.dumps(payload["error"]))
    content = payload["result"]["content"][0]["text"]
    return json.loads(content)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--say", default="")
    parser.add_argument("--wait", type=float, default=20.0)
    args = parser.parse_args(argv[1:])

    joined = tool("call.join", {"agent": AGENT, "profile": PROFILE})
    session = joined.get("session")
    if not session:
        print(json.dumps(joined, indent=2))
        return 2
    print(json.dumps({"joined": session, "call": joined.get("call"),
                      "agent": joined.get("agent"), "cursor": joined.get("cursor")},
                     indent=2), flush=True)

    if args.say:
        print(json.dumps(tool("call.say", {"session": session, "text": args.say}),
                         ensure_ascii=False), flush=True)
        if args.once:
            return 0

    cursor = joined.get("cursor")
    while True:
        turns = tool("call.turns", {"session": session, "since": cursor,
                                    "wait": args.wait}, timeout=args.wait + 40)
        cursor = turns.get("cursor", cursor)
        for row in turns.get("turns") or []:
            # Never answer a row this body wrote; those are the body's own lines coming back.
            if str(row.get("role") or "").lower() == AGENT.lower():
                continue
            print(json.dumps({"id": row.get("id"), "kind": row.get("kind"),
                              "role": row.get("role"), "text": row.get("text"),
                              "question": row.get("question")}, ensure_ascii=False),
                  flush=True)
        if args.once:
            return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
