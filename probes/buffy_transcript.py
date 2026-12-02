"""Read her actual transcript out of the WAL, and find the project gater that should have stopped it.

Two measurement failures in the previous probe, both mine:

  1. **`messages` said 1, tool calls said 0.** The live database is 4,096 bytes with a **988,832-byte
     `-wal`** beside it. Everything a mission does goes into the write-ahead log until a checkpoint, and
     a `mode=ro` connection on the main file does not replay it. So "0 tool calls" was a read that
     could not see the data — the same failure as the truncated module transfer, in a new place.
     The fix is to copy `db` + `-wal` + `-shm` into a scratch directory and open **the copy**, which
     lets SQLite recover the WAL without touching the live store.
  2. **"the project gater" was never looked for in her project.** The previous probe checked
     `civilian-restore/probes/session_account.py` — the *family* gater, which classifies files after the
     fact. The owner said *the project gater*, and her project is
     `F:/Documents/family_sound_registers` with a 36,489-byte `AGENTS.md` and a `harness/`. If a gater
     config lives there, it is the one that was supposed to refuse an unsigned MCP call.

So this probe reads the transcript from the WAL copy, lists the tool calls she actually made, and reads
her `AGENTS.md` and `harness/` for the gate that was supposed to apply.

    python probes/buffy_transcript.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import sqlite3
import sys
import tempfile

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
APP_DB = pathlib.Path.home() / ".config" / "freebuff-desktop" / "projects"
HER_DB = "family_sound_registers-1ef433df-e49f-471b-ac9d-9a9b29fe5837"
HER_PROJECT = pathlib.Path("F:/Documents/family_sound_registers")

BARE = ("Read", "read_file", "str_replace_editor", "view", "cat", "Grep", "Glob", "LS", "list_dir",
        "search_files", "Search", "Bash", "bash", "run_terminal")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)

    # --- 1. copy the store *with* its WAL, then read the copy --------------------------
    live = APP_DB / HER_DB
    scratch = pathlib.Path(tempfile.mkdtemp())
    copied = []
    for suffix in ("desktop-v2.db", "desktop-v2.db-wal", "desktop-v2.db-shm"):
        source = live / suffix
        if source.is_file():
            shutil.copyfile(source, scratch / suffix)
            copied.append({"file": suffix, "bytes": source.stat().st_size})

    transcript: dict = {"copied": copied}
    parts_seen: dict = {}
    calls: list[dict] = []
    texts: list[dict] = []
    if (scratch / "desktop-v2.db").is_file():
        con = sqlite3.connect(str(scratch / "desktop-v2.db"))
        con.row_factory = sqlite3.Row
        try:
            total = con.execute("select count(*) from messages").fetchone()[0]
            transcript["messages_after_wal_replay"] = total
            for row in con.execute("select seq, role, parts_json, ts from messages order by seq"):
                try:
                    parts = json.loads(row["parts_json"] or "[]")
                except ValueError:
                    continue
                for part in parts:
                    kind = part.get("type") or part.get("kind") or "(untyped)"
                    parts_seen[kind] = parts_seen.get(kind, 0) + 1
                    blob = json.dumps(part)
                    # A tool call carries a name; catch every shape the app might use.
                    name = (part.get("name") or part.get("toolName") or part.get("tool_name")
                            or (part.get("toolCall") or {}).get("name")
                            or (part.get("tool_invocation") or {}).get("name") or "")
                    if name:
                        arguments = (part.get("input") or part.get("args")
                                     or (part.get("toolCall") or {}).get("args") or {})
                        calls.append({"seq": row["seq"], "role": row["role"],
                                      "kind": kind, "tool": name,
                                      "args": json.dumps(arguments)[:300]})
                    elif kind in ("text", "text-delta"):
                        text = (part.get("text") or "").strip()
                        if text:
                            texts.append({"seq": row["seq"], "role": row["role"],
                                          "chars": len(text), "head": text[:220]})
                    elif any(token in blob for token in ('"tool', 'toolName', 'tool_name')):
                        calls.append({"seq": row["seq"], "role": row["role"], "kind": kind,
                                      "tool": f"(unrecognised shape: {kind})",
                                      "args": blob[:280]})
        finally:
            con.close()
    transcript["part_types"] = parts_seen
    transcript["tool_calls"] = calls
    transcript["texts"] = texts

    bare_calls = [call for call in calls
                  if any(token in call["tool"] for token in BARE)]
    transcript["bare_read_calls"] = bare_calls
    transcript["bare_read_count"] = len(bare_calls)
    transcript["attested_count"] = len(calls) - len(bare_calls)

    # --- 2. the project gater, in her own project --------------------------------------
    gater: dict = {"project": HER_PROJECT.as_posix(), "present": HER_PROJECT.is_dir()}
    if HER_PROJECT.is_dir():
        files = []
        for path in sorted(HER_PROJECT.rglob("*")):
            if path.is_file() and path.suffix.lower() in (".json", ".md", ".js", ".mjs", ".py",
                                                          ".toml", ".yaml", ".yml"):
                if any(skip in path.parts for skip in ("node_modules", ".git", "audio_ref",
                                                       "tmp/rc")):
                    continue
                files.append(path)
        gater["candidate_files"] = [path.relative_to(HER_PROJECT).as_posix()[:80]
                                    for path in files][:24]
        # What the AGENTS.md says about signing, the MCP surface and the gater.
        agents = HER_PROJECT / "AGENTS.md"
        if agents.is_file():
            text = agents.read_text(encoding="utf-8", errors="replace")
            lowered = text.lower()
            gater["agents_md"] = {
                "bytes": len(text.encode("utf-8")),
                "mentions_gater": "gater" in lowered,
                "mentions_signed": "sign" in lowered,
                "mentions_mcp": "mcp" in lowered,
                "mentions_verify": "verif" in lowered,
                "mentions_read_outside": "read-outside" in lowered,
                # The lines most likely to be the rule, quoted rather than summarised.
                "rule_lines": [line.strip()[:200] for line in text.splitlines()
                               if any(token in line.lower()
                                      for token in ("gater", "sign and verify", "unsigned",
                                                    "read-outside-devkit", "mcp surface"))][:12],
            }
        harness = HER_PROJECT / "harness"
        if harness.is_dir():
            gater["harness_files"] = [path.name for path in sorted(harness.iterdir())
                                      if path.is_file()][:12]
            mcp = harness / "mcp.json"
            if mcp.is_file():
                try:
                    gater["mcp_json"] = json.loads(mcp.read_text(encoding="utf-8"))
                except ValueError as error:
                    gater["mcp_error"] = str(error)[:160]

    report = {
        "schema": "popit.buffy-transcript/1",
        "why_the_last_probe_saw_nothing": (
            "the live database is 4096 bytes with a 988832-byte -wal beside it; a mode=ro connection on "
            "the main file does not replay the WAL, so the transcript was invisible. This reads a copy "
            "with its WAL so SQLite recovers it"),
        "transcript": transcript,
        "gater": gater,
    }
    report["verdict"] = {
        "messages_visible_after_replay": transcript.get("messages_after_wal_replay"),
        "tool_calls": len(calls),
        "bare_reads": len(bare_calls),
        "she_signed": len(calls) - len(bare_calls) > 0,
        "gater_found_in_her_project": gater.get("present") and bool(gater.get("agents_md")
                                                                  or gater.get("harness_files")),
        "agents_md_mentions_gater": (gater.get("agents_md") or {}).get("mentions_gater"),
        "agents_md_mentions_signed": (gater.get("agents_md") or {}).get("mentions_signed"),
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  copied: {[row['file'] for row in copied]}")
    print(f"  messages after WAL replay: {transcript.get('messages_after_wal_replay')}")
    print(f"  part types: {parts_seen}")
    print(f"  tool calls: {len(calls)}   bare reads: {len(bare_calls)}")
    for call in calls[:14]:
        print(f"    [{call['seq']}] {call['tool'][:38]:40s} {call['args'][:90]}")
    print(f"\n  her project: {gater.get('present')}")
    print(f"  candidate files: {(gater.get('candidate_files') or [])[:12]}")
    agents = gater.get("agents_md") or {}
    if agents:
        print(f"  AGENTS.md {agents.get('bytes')} B  gater={agents.get('mentions_gater')} "
              f"signed={agents.get('mentions_signed')} mcp={agents.get('mentions_mcp')}")
        for line in (agents.get("rule_lines") or [])[:8]:
            print(f"    {line[:150]}")
    if gater.get("mcp_json"):
        print(f"  harness/mcp.json: {json.dumps(gater['mcp_json'])[:240]}")
    print(f"\n  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/buffy-transcript.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="buffy-transcript", calls=len(calls),
                      bare=len(bare_calls), digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'buffy-transcript.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
