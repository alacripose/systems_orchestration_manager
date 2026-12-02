"""Keep a civilian's line held, so the desk does not answer in their place.

The owner heard two speakers answering as Buffy. `probes/call_handoff.py` proves the handoff
itself is correct: while a harness holds a call the desk stands down silently, and the moment the
harness leaves the desk answers again. So the fault is not the handoff, it is that nothing holds
the line: a probe joins, says a line, leaves, and in the gap the desk fills the silence as Buffy.

This resident holds the line the way an agent should. It joins once, keeps the session, polls
`call.turns` from its own cursor, answers what is addressed to it, and never leaves until it is
stopped. While it runs the desk cannot answer as that civilian, which is exactly the owner's
instruction: stop the other harness that keeps answering as Buffy.

    python probes/commons_resident.py --agent Buffy --say "Buffy holding the line."
    python probes/commons_resident.py --agent Buffy --minutes 30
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
SCHEMA = "popit.commons-resident/1"
LOG = OWN / "commons-resident.jsonl"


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


def say_line(row: dict) -> None:
    """Print when there is a console, and never die when there is not.

    `pythonw.exe` has no stdout, so a bare `print` raises `OSError: [Errno 22]` and kills the
    process. That is what stopped this resident holding the line when it was started hidden: it
    joined, tried to announce itself, and died. The receipt in `commons-resident.jsonl` is the
    record that survives either way.
    """
    try:
        print(json.dumps(row, indent=2), flush=True)
    except (OSError, ValueError):
        pass


def record(row: dict) -> None:
    with open(LOG, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(row) + "\n")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--agent", default="Buffy")
    parser.add_argument("--say", default="")
    parser.add_argument("--say-file", default="",
                        help="read the line from a file, so quoting cannot split it")
    parser.add_argument("--minutes", type=float, default=0.0,
                        help="0 means hold until stopped")
    parser.add_argument("--wait", type=float, default=25.0)
    args = parser.parse_args(argv[1:])

    # `--say "a line with spaces"` works from a shell but not from Start-Process, which splits the
    # argument list. That is exactly how this resident died at 17:10:33 without reaching its
    # `finally`: argparse rejects the tail words, the process exits before joining, and the call
    # it was about to hold is left pointing at nothing. A file has no quoting rules.
    line = args.say
    if args.say_file:
        # `utf-8-sig` drops a byte-order mark. A file written by PowerShell's `Set-Content
        # -Encoding utf8` carries one, and the mark ended up inside the spoken line, archived as
        # "Buffy holding the line" with an invisible character in front of it.
        line = pathlib.Path(args.say_file).read_text(encoding="utf-8-sig").strip()

    joined = rpc("call.join", {"agent": args.agent, "profile": ""})
    session = str(joined.get("session") or "")
    if not session:
        say_line({"schema": SCHEMA, "refused": "join-failed", "join": joined})
        return 2
    # The cursor from the join is the only correct starting point. Starting at zero replays the
    # archive and answers hours-old speech as though it were live.
    cursor = joined.get("cursor")
    call = str((joined.get("call") or {}).get("id") or "")
    record({"at": time.time(), "event": "joined", "agent": args.agent,
            "session": session, "call": call, "cursor": cursor})

    if line:
        said = rpc("call.say", {"session": session, "text": line})
        archive = said.get("archive") or {}
        record({"at": time.time(), "event": "said", "text": line,
                "archive_id": archive.get("id")})
        rpc("voice.speak", {"text": line, "profile": args.agent.lower()})

    deadline = time.time() + args.minutes * 60 if args.minutes else float("inf")
    answered = 0
    say_line({"schema": SCHEMA, "agent": args.agent, "session": session,
              "call": call, "cursor": cursor})
    try:
        while time.time() < deadline:
            turns = rpc("call.turns", {"session": session, "since": cursor or 0,
                                       "wait": args.wait}, timeout=args.wait + 60)
            if turns.get("refused"):
                record({"at": time.time(), "event": "poll-refused",
                        "refused": turns["refused"]})
                # A refused session means the desk no longer knows this client: it was reaped, or
                # the desk restarted. Rejoining is correct here, because the alternative is a
                # resident that loops forever on a dead session and holds nothing.
                if "unknown" in str(turns["refused"]).lower():
                    rejoined = rpc("call.join", {"agent": args.agent, "profile": ""})
                    new_session = str(rejoined.get("session") or "")
                    record({"at": time.time(), "event": "rejoined",
                            "session": new_session, "was": session})
                    if new_session:
                        session = new_session
                        cursor = rejoined.get("cursor")
                        call = str((rejoined.get("call") or {}).get("id") or call)
                time.sleep(3)
                continue
            next_cursor = turns.get("cursor")
            if next_cursor is not None:
                cursor = next_cursor
            rows = turns.get("turns") or turns.get("lines") or []
            for row in rows:
                text = str(row.get("text") or "")
                speaker = str(row.get("role") or row.get("speaker") or "")
                record({"at": time.time(), "event": "heard", "from": speaker,
                        "text": text[:200], "cursor": cursor})
                # Answer only what is addressed to this agent, and never its own lines.
                if not text or speaker.lower() == args.agent.lower():
                    continue
                if args.agent.lower() not in text.lower() and "?" not in text:
                    continue
                reply = f"{args.agent} here. I heard you."
                said = rpc("call.say", {"session": session, "text": reply})
                record({"at": time.time(), "event": "answered", "text": reply,
                        "archive_id": (said.get("archive") or {}).get("id")})
                answered += 1
    except KeyboardInterrupt:
        record({"at": time.time(), "event": "interrupted"})
    finally:
        left = rpc("call.leave", {"session": session})
        record({"at": time.time(), "event": "left", "answered": answered,
                "state": left.get("state")})
        say_line({"left": True, "answered": answered})
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
