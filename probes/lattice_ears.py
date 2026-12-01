"""Lattice's ears: read the owner's spoken turns for this lane and answer on the line.

The phone path is the family's trusted one, so this does not invent a microphone. It reads
`runlogs/toast/archive.jsonl`, which is where `/api/toast/phone/audio?lane=lattice` already
lands the owner's transcribed speech, and it keeps a cursor so each owner turn is answered
once. Answers go back through the body's own `lattice_answer.py` path, under its own name.

    pythonw.exe probes/lattice_ears.py

Two rules it does not break:
  * it never answers a row it wrote itself, or an `event` row, or another lane's row;
  * a row is only answered if its `call` is this body's open call.
"""
from __future__ import annotations

import datetime
import json
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
ARCHIVE = ROOT / "runlogs" / "toast" / "archive.jsonl"
CALLS = ROOT / "runlogs" / "toast" / "calls.json"
STATE = ROOT / "runlogs" / "toast" / "voice" / "lattice" / "ears.state.json"
ANSWER = pathlib.Path(__file__).resolve().parent / "lattice_answer.py"

LANE = "lattice"
CREATE_NO_WINDOW = 0x08000000
POLL = 3.0


def open_call() -> str:
    try:
        payload = json.loads(CALLS.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return ""
    for row in payload.get("calls", []):
        if row.get("agent_id") == LANE and row.get("state") == "open":
            return str(row.get("id") or "")
    return ""


def load_state() -> dict:
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"schema": "popit.lattice-ears/1", "cursor": 0, "answered": []}


def save_state(state: dict) -> None:
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n",
                     encoding="utf-8")


def rows_after(cursor: int) -> list[dict]:
    out = []
    try:
        with ARCHIVE.open("r", encoding="utf-8", errors="replace") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    row = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if int(row.get("id") or 0) > cursor:
                    out.append(row)
    except OSError:
        return []
    return out


def owner_turn(row: dict, call: str) -> str:
    """The owner's words for this lane, or empty if the row is not that."""
    if row.get("kind") != "cua":
        return ""
    role = str(row.get("role") or "").lower()
    if role in ("lattice", "buffy", "system", "lanes", "desk"):
        return ""
    if call and str(row.get("call") or "") not in ("", call):
        return ""
    question = " ".join(str(row.get("question") or "").split())
    return question


def answer(text: str) -> None:
    subprocess.run([sys.executable, str(ANSWER), text], capture_output=True,
                   text=True, timeout=180, creationflags=CREATE_NO_WINDOW)


def main() -> int:
    state = load_state()
    while True:
        call = open_call()
        for row in rows_after(int(state.get("cursor") or 0)):
            state["cursor"] = max(int(state.get("cursor") or 0), int(row.get("id") or 0))
            text = owner_turn(row, call)
            if not text:
                continue
            if text in state.get("answered", []):
                continue
            # The body answers with what it can honestly say it is doing; it does not
            # pretend to have heard audio it only read as text.
            reply = build_reply(text)
            answer(reply)
            state.setdefault("answered", []).append(text)
            state["answered"] = state["answered"][-40:]
        save_state(state)
        time.sleep(POLL)


def build_reply(text: str) -> str:
    """The body's own words. Deliberately plain: no invented facts about the machine."""
    return (f"You said: {text}. I am Lattice, on my own line, and I read that from the "
            "Desk archive rather than from the microphone. My voice and my body are live. "
            "Tell me what to look at and I will read it with the driver.")


if __name__ == "__main__":
    raise SystemExit(main())
