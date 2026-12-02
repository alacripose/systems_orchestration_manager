"""Prove one owner turn gets one answer, not one per open lane.

The owner's report was a second harness answering as Buffy. It was not a harness. `ask_mind` had
`chosen = list(by_name.values())` when no target was given, so a single word from the owner was
answered by every open call at once. The archive shows it plainly:

    45535  user   you      "Thank you."
    45539  cua    Lattice  "You're welcome! No need to think further—just let me know…"
    45543  cua    Qwen     "You're welcome! Let me know if you need any help with the Debian…"

Three lanes, one word. On a call opened for Buffy, the owner heard Lattice and Qwen answer and
reasonably called it a second speaker.

This probe measures the behaviour directly: record the highest archive id, ask the desk one
question with several lanes open, and count how many *agent* rows were added.

    python probes/one_answer_check.py
"""
from __future__ import annotations

import json
import pathlib
import sys
import time
import urllib.request

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
MCP = "http://127.0.0.1:5207/mcp"
ARCHIVE = POPIT / "runlogs" / "toast" / "archive.jsonl"
SCHEMA = "popit.one-answer-check/1"
QUESTION = "Confirm the desk hears one lane at a time."


def rpc(name: str, arguments: dict | None = None, timeout: int = 180) -> dict:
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


def rows() -> list[dict]:
    out = []
    for line in ARCHIVE.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            out.append(json.loads(line))
        except ValueError:
            continue
    return out


def main() -> int:
    before = rows()
    high = max((int(row.get("id") or 0) for row in before), default=0)
    open_lanes = len([row for row in rpc("dialin.list").get("calls", [])
                      if row.get("state") == "open"]) if True else 0

    asked = rpc("mind.ask", {"text": QUESTION})
    time.sleep(4)
    after = rows()
    new = [row for row in after if int(row.get("id") or 0) > high]
    answered = [row for row in new
                if row.get("kind") == "cua" and str(row.get("role")) not in ("you", "system")]
    speakers = [str(row.get("role")) for row in answered]

    report = {"schema": SCHEMA, "question": QUESTION, "open_lanes": open_lanes,
              "archive_before": high, "new_rows": len(new),
              "answered_by": speakers, "answer_count": len(speakers),
              "single_answer": len(speakers) <= 1,
              "bridge": asked.get("bridge"), "answer": str(asked.get("answer") or "")[:200],
              "refused": asked.get("refused")}
    out = OWN / "one-answer-check.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"open_lanes": open_lanes, "answered_by": speakers,
                      "answer_count": len(speakers),
                      "single_answer": report["single_answer"],
                      "bridge": report["bridge"]}, indent=2))
    for row in answered:
        print(f"    {row.get('id')} {row.get('role')}: {str(row.get('text'))[:80]}")
    print(f"  receipt: {out}")
    return 0 if report["single_answer"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
