"""Join the commons, speak with the neural voice, and prove the room hears it.

`probes/commons_join.py` joins and polls. This adds the part the objective actually asks for: the
line must be *spoken* on the desk's voice surface, not only archived as text, so a sibling agent
on the same call hears a voice rather than reading a transcript.

It checks the three things that can each be false:

  1. `call.join` returns a session and a cursor;
  2. `voice.speak` queues and then actually renders — `state: played`, `engine: piper`, and a
     digest, since a queued line that never plays is silence;
  3. `call.turns` from the join cursor returns the spoken line to a listener.

    python probes/commons_speak.py --agent Lattice --text "..." --wait 10
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time
import urllib.request

MCP = "http://127.0.0.1:5207/mcp"
OWN = pathlib.Path(__file__).resolve().parent
SCHEMA = "popit.commons-speak/1"


def rpc(name: str, arguments: dict, timeout: int = 180) -> dict:
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                       "params": {"name": name, "arguments": arguments}}).encode("utf-8")
    request = urllib.request.Request(MCP, data=body,
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read() or b"{}")
    except Exception as error:  # noqa: BLE001 - a refusal is the measurement
        return {"refused": f"{type(error).__name__}: {error}"[:200]}
    if "error" in payload:
        return {"refused": payload["error"]}
    try:
        return json.loads(payload["result"]["content"][0]["text"])
    except (KeyError, IndexError, ValueError):
        return {"refused": "unexpected-shape"}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--agent", default="Lattice")
    parser.add_argument("--text", default="Lattice on the commons.")
    parser.add_argument("--wait", type=int, default=10)
    parser.add_argument("--keep-joined", action="store_true")
    args = parser.parse_args(argv[1:])

    report = {"schema": SCHEMA, "agent": args.agent, "text": args.text}

    joined = rpc("call.join", {"agent": args.agent, "profile": ""})
    session = str(joined.get("session") or joined.get("id") or "")
    cursor = joined.get("cursor")
    report.update({"session": session, "cursor": cursor, "join_state": joined.get("state")})
    if not session:
        report["refused"] = "join-returned-no-session"
        print(json.dumps(report, indent=2))
        return 2

    spoken = rpc("call.say", {"session": session, "text": args.text})
    # `call.say` answers with the archive row nested under `archive`, and a probe that reads only
    # top-level `state`/`ids` records null for a line that was spoken. Report what came back.
    archive = spoken.get("archive") or {}
    report["say"] = {"state": spoken.get("state") or ("archived" if archive else "refused"),
                     "archive_id": archive.get("id"),
                     "role": archive.get("role"),
                     "call": spoken.get("call"),
                     "refused": spoken.get("refused")}

    # The voice surface is separate from the call ledger: a call line is text until it renders.
    # The voice profile is the agent's own, never whatever the join happened to echo back. This
    # read `joined.get("profile")` first and rendered Lattice's line through Buffy's voice,
    # which is exactly the impersonation the family tickets as `signature-absent` in spirit: a
    # line that reaches the room under a voice that is not its speaker's.
    profile = args.agent.lower()
    voiced = rpc("voice.speak", {"text": args.text, "profile": profile})
    ids = voiced.get("ids") or []
    report["voice_queued"] = {"state": voiced.get("state"), "ids": ids,
                              "profile": voiced.get("profile"),
                              "requested_profile": profile}
    # `voice.speak` only queues, and `voice.status.last` is whichever line finished most recently
    # across the whole desk. With Buffy speaking at the same time, reading `last` reported her
    # render as mine. Poll until `last` names one of the ids this call was given.
    mine: dict = {}
    deadline = time.time() + 60
    while time.time() < deadline:
        status = (rpc("voice.status", {}).get("voice") or {})
        last = status.get("last") or {}
        if not ids or str(last.get("id")) in ids:
            mine = last
            if last.get("state") in ("played", "produced", "refused"):
                break
        time.sleep(1.5)
    report["voice_rendered"] = {"state": mine.get("state"), "engine": mine.get("engine"),
                                "model": mine.get("model"), "digest": mine.get("digest"),
                                "refusal": mine.get("refusal"), "reason": mine.get("reason"),
                                "profile": mine.get("profile"),
                                "own_line": str(mine.get("id")) in ids if ids else None}

    turns = rpc("call.turns", {"session": session,
                               "since": cursor if cursor is not None else 0,
                               "wait": args.wait}, timeout=args.wait + 60)
    lines = turns.get("turns") or turns.get("lines") or []
    report["turns"] = {"seen": len(lines), "next_cursor": turns.get("cursor"),
                       "saw_own": any(args.text[:20] in str(row.get("text", ""))
                                      for row in lines)}

    if not args.keep_joined:
        report["leave"] = rpc("call.leave", {"session": session}).get("state")

    out = OWN / "commons-speak.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"  receipt: {out}")
    ok = (report["voice_rendered"].get("state") == "played"
          and report["voice_rendered"].get("engine") == "piper")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
