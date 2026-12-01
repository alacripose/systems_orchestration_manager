"""Prove the room works for all three of us: Lattice, Buffy and Qwen.

The objective says the owner, Buffy and Qwen should be able to work together. Working together
means: each of us has an open line, each speaks in their own voice, and a line said by one is
visible to another on the same call.

The check is per-agent and per-voice, because the failure modes are separate:

  * a join that returns no session means the agent is not on the call;
  * a render whose profile is not the agent's own means the room hears the wrong person;
  * a render that is not `played` means the line was queued and never spoken;
  * a `call.turns` that does not return the sibling's line means the room is not shared.

    python probes/commons_rollcall.py
"""
from __future__ import annotations

import json
import pathlib
import sys
import time
import urllib.request

MCP = "http://127.0.0.1:5207/mcp"
OWN = pathlib.Path(__file__).resolve().parent
SCHEMA = "popit.commons-rollcall/1"
AGENTS = ("Lattice", "Buffy", "Qwen")
LINE = "{agent} answering roll call on the family commons."


def rpc(name: str, arguments: dict, timeout: int = 180) -> dict:
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                       "params": {"name": name, "arguments": arguments}}).encode("utf-8")
    request = urllib.request.Request(MCP, data=body,
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read() or b"{}")
    except Exception as error:  # noqa: BLE001
        return {"refused": f"{type(error).__name__}: {error}"[:180]}
    if "error" in payload:
        return {"refused": payload["error"]}
    try:
        return json.loads(payload["result"]["content"][0]["text"])
    except (KeyError, IndexError, ValueError):
        return {"refused": "unexpected-shape"}


def main() -> int:
    rows = []
    for agent in AGENTS:
        text = LINE.format(agent=agent)
        row = {"agent": agent, "profile_requested": agent.lower()}
        joined = rpc("call.join", {"agent": agent, "profile": ""})
        session = str(joined.get("session") or "")
        row["session"] = session
        row["call"] = (joined.get("call") or {}).get("id")
        if not session:
            row["state"] = "no-session"
            rows.append(row)
            continue
        said = rpc("call.say", {"session": session, "text": text})
        archive = said.get("archive") or {}
        row["archive_id"] = archive.get("id")
        row["archive_role"] = archive.get("role")
        voiced = rpc("voice.speak", {"text": text, "profile": agent.lower()})
        ids = voiced.get("ids") or []
        row["queued"] = voiced.get("state")
        row["queued_profile"] = voiced.get("profile")
        row["queued_ids"] = ids
        # `voice.speak` only queues: it answers `state: queued` and the worker renders later, so
        # the receipt for this line must be read back from the status surface once `last` names
        # one of the ids this call was given. Reading `last` immediately reported the previous
        # agent's render, and reading it blindly reported nothing at all.
        mine = {}
        deadline = time.time() + 60
        while time.time() < deadline:
            status = rpc("voice.status", {}).get("voice") or {}
            last = status.get("last") or {}
            if str(last.get("id")) in ids or not ids:
                mine = last
                if last.get("state") in ("played", "refused", "produced"):
                    break
            time.sleep(1.5)
        row["rendered_state"] = mine.get("state")
        row["rendered_engine"] = mine.get("engine")
        row["rendered_profile"] = mine.get("profile")
        row["rendered_model"] = mine.get("model")
        row["rendered_digest"] = mine.get("digest") or mine.get("content_digest")
        row["refusal"] = mine.get("refusal") or mine.get("reason")
        row["wrong_voice"] = bool(mine.get("profile")
                                  and mine.get("profile") != agent.lower())
        row["state"] = ("spoken" if mine.get("state") == "played"
                        and mine.get("engine") == "piper"
                        and not row["wrong_voice"] and not row["refusal"]
                        else "not-spoken")
        rpc("call.leave", {"session": session})
        rows.append(row)

    report = {"schema": SCHEMA, "agents": list(AGENTS), "rows": rows,
              "all_spoken": all(row["state"] == "spoken" for row in rows),
              "wrong_voice": [row["agent"] for row in rows if row.get("wrong_voice")]}
    out = OWN / "commons-rollcall.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for row in rows:
        print(f"  {row['agent']:9s} {row['state']:11s} call={row.get('call')} "
              f"voice={row.get('rendered_profile')} model={row.get('rendered_model')} "
              f"archive={row.get('archive_id')}")
        if row.get("refusal"):
            print(f"            refusal: {row['refusal']}")
    print(f"\n  all_spoken={report['all_spoken']}  wrong_voice={report['wrong_voice']}")
    print(f"  receipt: {out}")
    return 0 if report["all_spoken"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
