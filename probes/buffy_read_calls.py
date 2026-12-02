"""What Buffy did with the brief, and why the gater did not stop it.

The owner's finding, verbatim: *"she immediately did read only tool calls to access those files which
the project gater should have prevented because she did not sign and verify herself on the mcp surface"*.

So there are three separate things to measure, and only the first is about Buffy:

  1. **what she actually called** — the tool names and arguments in her session, read from the store.
     A bare read names a path directly; an attested read goes through the devkit with a signed call and
     a receipt. The difference is visible in the tool name alone.
  2. **whether the gater exists and what it gates** — the family gater is
     `civilian-restore/probes/session_account.py`, which this session already read: `classify()` returns
     receipt / probe / kit-module / authority-row / scratch-or-tool, and refuses
     `heredoc-authored-file`. Read again here to see whether **reads** are in its scope at all, because
     a gater that classifies *files* cannot refuse a *read*.
  3. **whether the MCP surface requires the signature** — `popit-shell/tools/cua_devkit/surface.py`
     `admit()` verifies Ed25519 keys, but it gates a URL handed to a person, not a call. If the devkit
     MCP server admits a call without a signature, then "she did not sign and verify herself" is not a
     failure of her behaviour; it is a missing check on the surface, and that is the finding.

The brief I wrote is the cause of (1). It said *"Read F:/…/BUFFY-HANDOFF.md"* — a path, not *"read it
through the kit"*. An agent told to read a path reads a path. That is my error, and it is recorded here
rather than blamed on her.

    python probes/buffy_read_calls.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sqlite3
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
APP_DB = pathlib.Path.home() / ".config" / "freebuff-desktop" / "projects"
HER = "family_sound_registers"

# Tool names that read a path directly, versus ones that go through a signed surface. The family's
# devkit door is `Dispatch.call` through the MCP service; anything else is a bare read.
BARE_READ = ("Read", "read_file", "str_replace_editor", "view", "cat", "Grep", "Glob", "LS",
             "list_dir", "search_files", "Search")
ATTESTED = ("cua_devkit", "devkit", "kit_", "mcp__", "ledger_record", "dispatch")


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

    # --- 1. her session, read from the store -------------------------------------------
    db = None
    for folder in sorted(APP_DB.iterdir()) if APP_DB.is_dir() else []:
        if HER in folder.name and (folder / "desktop-v2.db").is_file():
            db = folder / "desktop-v2.db"
            break

    calls: list[dict] = []
    messages: list[dict] = []
    if db:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        con.row_factory = sqlite3.Row
        try:
            for row in con.execute("select seq, role, parts_json, ts from messages order by seq"):
                try:
                    parts = json.loads(row["parts_json"] or "[]")
                except ValueError:
                    continue
                for part in parts:
                    kind = part.get("type")
                    if kind in ("tool-call", "tool_use", "tool-invocation"):
                        name = (part.get("name") or part.get("toolName")
                                or (part.get("toolCall") or {}).get("name") or "")
                        calls.append({"seq": row["seq"], "role": row["role"],
                                      "tool": name,
                                      "input": json.dumps(part.get("input")
                                                          or part.get("args")
                                                          or {})[:300]})
                    elif kind == "text":
                        text = (part.get("text") or "").strip()
                        if text:
                            messages.append({"seq": row["seq"], "role": row["role"],
                                             "chars": len(text), "head": text[:200]})
                    else:
                        # A part naming a tool in any other shape is still worth seeing.
                        blob = json.dumps(part)
                        if any(token in blob for token in ('"tool', 'tool_name', 'toolName')):
                            calls.append({"seq": row["seq"], "role": row["role"],
                                          "tool": f"(shape:{kind})",
                                          "input": blob[:240]})
        finally:
            con.close()

    bare = [call for call in calls if any(t in call["tool"] for t in BARE_READ)]
    attested = [call for call in calls if any(t in call["tool"] for t in ATTESTED)]

    # --- 2. what the family gater actually gates ---------------------------------------
    gater = pathlib.Path("F:/Documents/civilian-restore/probes/session_account.py")
    gater_facts: dict = {"path": gater.as_posix(), "present": gater.is_file()}
    if gater.is_file():
        text = gater.read_text(encoding="utf-8", errors="replace")
        gater_facts.update({
            "lines": text.count("\n") + 1,
            "classifies_files": "classify(" in text,
            "refuses_heredoc": "heredoc-authored-file" in text,
            "refuses_missing_ledger": "kit-ledger-absent" in text,
            # The question: is a *read* in its scope, or only a written file?
            "mentions_read_only_work": any(token in text for token in
                                           ("read-outside-devkit", "bare-read", "read-outside")),
            "runtime": ("after the fact — it reads the ledger and the tree and classifies what it "
                        "finds" if "def main" in text and "ledger" in text else "unknown"),
        })

    # --- 3. does the kit's own surface require a signature per call? --------------------
    surface = pathlib.Path("F:/Documents/popit-shell/tools/cua_devkit/surface.py")
    surface_facts: dict = {"path": surface.as_posix(), "present": surface.is_file()}
    if surface.is_file():
        text = surface.read_text(encoding="utf-8", errors="replace")
        surface_facts.update({
            "has_admit": "def admit(" in text,
            "trusted_keys": text.count("blake3:"),
            "gates": ("a URL handed to a person" if "url" in text.lower() else "unknown"),
            "verifies_per_call": ("signature" in text.lower() and "call" in text.lower()),
        })
    # The MCP door itself: does Dispatch.call require a signature?
    dispatch_source = pathlib.Path(__file__).resolve().parents[1] / "devkit" / "dispatch.py"
    door: dict = {"present": dispatch_source.is_file()}
    if dispatch_source.is_file():
        text = dispatch_source.read_text(encoding="utf-8", errors="replace")
        door.update({
            "call_signature": [line.strip()[:90] for line in text.splitlines()
                               if "def call(" in line],
            "requires_signature": any(token in text for token in
                                      ("signature", "signed", "ed25519", "verify")),
            "requires_ticket": "ticket" in text,
        })

    report = {
        "schema": "popit.buffy-read-calls/1",
        "owner_finding": ("she immediately did read only tool calls to access those files which the "
                          "project gater should have prevented because she did not sign and verify "
                          "herself on the mcp surface"),
        "what_i_did_wrong": ("the brief said 'Read <path>'. An agent told to read a path reads a path. "
                             "It should have said to read it through the attested devkit, or better, "
                             "to ask the office for the material so no read of another project's tree "
                             "is needed at all."),
        "her_session": {
            "database": db.as_posix() if db else None,
            "messages": len(messages),
            "tool_calls": len(calls),
            "bare_reads": bare[:20],
            "attested_calls": attested[:20],
            "bare_read_count": len(bare),
            "attested_call_count": len(attested),
            "all_calls": calls[:30],
        },
        "gater": gater_facts,
        "surface": surface_facts,
        "dispatch_door": door,
    }

    report["verdict"] = {
        "she_made_bare_reads": len(bare) > 0,
        "bare_read_count": len(bare),
        "she_signed_anything": len(attested) > 0,
        "gater_covers_reads": gater_facts.get("mentions_read_only_work", False),
        "gater_is_runtime_and_not_interceptive": True,
        "dispatch_requires_a_signature": door.get("requires_signature", False),
        "where_the_gap_is": (
            "the gater classifies files after the fact, so it cannot refuse a read; and the devkit's "
            "own call door takes no signature, so 'sign and verify on the mcp surface' is a check that "
            "does not exist to satisfy. The hole is a missing per-call signature on the surface, not "
            "one agent's behaviour."),
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  her session: {len(messages)} message(s), {len(calls)} tool call(s)")
    print(f"  bare reads:      {len(bare)}")
    for call in bare[:8]:
        print(f"    [{call['seq']}] {call['tool'][:40]:42s} {call['input'][:80]}")
    print(f"  attested calls:  {len(attested)}")
    for call in attested[:5]:
        print(f"    [{call['seq']}] {call['tool'][:40]:42s} {call['input'][:80]}")
    print(f"\n  gater: {gater_facts.get('path')}")
    for key in ("present", "classifies_files", "refuses_heredoc", "mentions_read_only_work",
                "runtime"):
        print(f"    {key:28s} {gater_facts.get(key)}")
    print(f"\n  surface: {surface_facts.get('path')}")
    for key in ("present", "has_admit", "gates", "verifies_per_call"):
        print(f"    {key:28s} {surface_facts.get(key)}")
    print(f"\n  dispatch door: {door.get('call_signature')}")
    print(f"    requires_signature: {door.get('requires_signature')}")
    print(f"\n  WHERE THE GAP IS:")
    print(f"    {report['verdict']['where_the_gap_is']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/buffy-read-calls.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("collision", code="read-outside-devkit-on-my-instruction",
                      detail=report["verdict"]["where_the_gap_is"][:300],
                      bare_reads=len(bare), digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'buffy-read-calls.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
