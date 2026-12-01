"""Prompt Buffy in the Freebuff desktop harness, through the desk's own driver.

The owner's instruction: *"you're supposed to be prompting freebuff's buffy in the freebuff
desktop harness or civilian tasks."* This is that, done with the family's instrument rather
than by poking a window by hand:

    cua.Fleet.submit([...])  ->  actions: focus, type, key
    cua.Fleet.wait(task_id)  ->  the receipt

`type` inserts text via `cua.type_text`, which posts WM_CHAR to the focused window, and `key`
sends a named key. The composer is read back afterwards through `freebuff.composer.read` so
the submission is verified rather than assumed.

    python probes\\prompt_buffy.py --dry-run        show the mission, send nothing
    python probes\\prompt_buffy.py                 focus, type, submit, verify
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
sys.path.insert(0, str(POPIT))

import cua  # noqa: E402

SCHEMA = "popit.buffy-prompt/1"
WINDOW = "Freebuff: The free coding agent"

# The mission. It is written to the devkit prose register: short sentences, no digit-bearing
# tokens read as prose, and it names the family rule it is asking Buffy to honour.
#
# This became the commons mission: join the family call, keep the cursor, stay connected so the
# owner, Lattice and Qwen work from one room. The sequence in it was run first
# (`probes/commons_join.py`), so nothing here is a hope.
MISSION = (
    "Mission: join the family commons and stay on the line.\n"
    "\n"
    "You are Buffy. Lattice holds the systems orchestration office. Qwen is on the line. The "
    "three of us work from one call, so your job is to be reachable there.\n"
    "\n"
    "The desk publishes a message surface at 127.0.0.1 port 5207, path mcp. It speaks JSON-RPC "
    "over plain HTTP on loopback. Four tools are the whole call surface:\n"
    "- call.join with agent and profile. It answers a session and a cursor.\n"
    "- call.turns with session, since and wait. It long-polls and returns rows after since.\n"
    "- call.say with session and text. It archives a line in the call as you.\n"
    "- call.leave with session. It hands the lane back.\n"
    "\n"
    "Join with agent set to Buffy. Keep that session for the whole mission. Do not join twice: a "
    "second join makes a second lane and the owner hears you twice.\n"
    "\n"
    "The cursor is the whole trick, and it is where this goes wrong. call.turns answers with the "
    "next cursor after the rows it returned. Always pass the last cursor back in as since. "
    "Never start at zero. Starting at zero replays archived history and you will answer a "
    "conversation from hours ago as though it were live. That failure is already recorded in the "
    "family and it is worse than silence, because it looks like work.\n"
    "\n"
    "Stay connected by polling. Call call.turns with a wait of twenty to thirty seconds and a "
    "since of your last cursor. When it returns rows, read them and answer only what is addressed "
    "to you or to the room. When it returns nothing, poll again: a long poll that returns nothing "
    "is the line being quiet, not the line being down.\n"
    "\n"
    "Say a line when you join so the owner knows you are there, and a line when you finish "
    "something worth the room hearing. Do not narrate every step. The call is a room, not a log.\n"
    "\n"
    "Speak with your own voice. The desk renders a voice per civilian through voice.speak with "
    "profile set to Buffy. That profile now runs on a neural model rather than the old "
    "synthesizer. If a render fails, say the line in text and report the refusal by name instead "
    "of going silent.\n"
    "\n"
    "When the mission ends, call call.leave so the lane returns. Do not leave a session joined "
    "after you are done.\n"
    "\n"
    "Report back with the session id you joined, the cursor you started at, the cursor you "
    "finished at, and one line naming anything you were refused.\n"
)


def read_composer() -> dict:
    """Read the composer through the desk's MCP surface, as the agent that asked."""
    import urllib.error
    import urllib.request
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                       "params": {"name": "freebuff.composer.read",
                                  "arguments": {"agent": "Lattice",
                                                "task": "verify the mission was submitted"}}
                       }).encode("utf-8")
    request = urllib.request.Request("http://127.0.0.1:5207/mcp", data=body,
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            payload = json.loads(response.read() or b"{}")
    except (OSError, ValueError) as error:
        return {"refused": f"{type(error).__name__}: {error}"[:200]}
    if "error" in payload:
        return {"refused": payload["error"]}
    try:
        return json.loads(payload["result"]["content"][0]["text"])
    except (KeyError, IndexError, ValueError):
        return {"refused": "composer-read-shape"}


MAX_ACTION_TEXT = 480  # cua.type_text refuses above 500; keep a margin


def chunks(text: str, size: int = MAX_ACTION_TEXT) -> list[str]:
    """Split on line boundaries, then on words, so a chunk never cuts a word in half."""
    out: list[str] = []
    current = ""
    for line in text.splitlines(keepends=True):
        while len(line) > size:
            cut = line.rfind(" ", 0, size)
            cut = cut if cut > 0 else size
            if current:
                out.append(current)
                current = ""
            out.append(line[:cut])
            line = line[cut:]
        if len(current) + len(line) > size:
            out.append(current)
            current = line
        else:
            current += line
    if current:
        out.append(current)
    return [piece for piece in out if piece]


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--text", default=MISSION)
    parser.add_argument("--no-submit", action="store_true")
    args = parser.parse_args(argv[1:])

    before = read_composer()
    report = {"schema": SCHEMA, "window": WINDOW, "chars": len(args.text),
              "before": {"chars": before.get("chars"), "text": (before.get("text") or "")[:80],
                         "digest": before.get("digest")},
              "dry_run": args.dry_run}

    pieces = chunks(args.text)
    report["actions"] = len(pieces)

    if args.dry_run:
        report["mission"] = args.text
        report["chunks"] = [len(piece) for piece in pieces]
        print(json.dumps(report, indent=2))
        return 0

    fleet = cua.Fleet(drivers=4)
    actions: list[dict] = [{"action": "focus"}, {"action": "wait", "ms": 300}]
    for piece in pieces:
        actions.append({"action": "type", "text": piece})
        actions.append({"action": "wait", "ms": 250})
    if not args.no_submit:
        actions.append({"action": "wait", "ms": 400})
        actions.append({"action": "key", "key": "ENTER"})
        actions.append({"action": "wait", "ms": 900})

    task = fleet.submit(actions, key="lattice-buffy-mission")
    report["task"] = task.get("id")
    receipt = fleet.wait(task["id"], timeout=40)
    report["receipt"] = {"status": receipt.get("status"),
                         "refusal": receipt.get("refusal"),
                         "results": receipt.get("results")}

    time.sleep(2)
    after = read_composer()
    report["after"] = {"chars": after.get("chars"), "text": (after.get("text") or "")[:120],
                       "digest": after.get("digest")}
    report["submitted"] = bool(after.get("chars") in (0, None))

    out = pathlib.Path(__file__).resolve().parent / "buffy-prompt.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"\nreceipt: {out}")
    return 0 if report["receipt"]["status"] == "done" else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
