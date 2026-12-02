"""Read what the recovered `gater` threads actually say, rather than counting hits.

The keyword search found threads containing "gater" and "project gate" in three projects
(`ala_civ_bots_prototype`, `shploingus-clean`, `openlock` and one local project). A hit count is not
evidence: the question is whether any of those threads **specifies a gate that requires dual signing
before a call enters a family project**, which is the gate the owner remembers.

So this pulls the surrounding text of each hit — the message and its neighbours — and prints it. It
searches `parts_json` only, because the `messages` table has no `text` column and a naive query
against one silently returns nothing.

    python probes/gater_threads.py
    python probes/gater_threads.py --thread <id>
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import pathlib
import re
import sqlite3
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
DB_GLOB = os.path.expanduser("~/.config/freebuff-desktop/projects/*/desktop-v2.db")
PATTERN = re.compile(r"gater|geyter|dual[- ]?sign|sign your call|project gate", re.I)
CONTEXT = 700


def clean_parts(parts_json: str) -> str:
    """Text from one message, excluding reasoning and ad noise."""
    try:
        parts = json.loads(parts_json or "[]")
    except ValueError:
        return ""
    out = []
    for part in parts:
        kind = part.get("kind")
        if kind == "text" and part.get("text"):
            out.append(part["text"])
        elif kind == "tool" and part.get("toolName"):
            out.append(f"[tool {part['toolName']}] {str(part.get('input'))[:300]}")
            if part.get("output"):
                out.append(f"  -> {str(part['output'])[:400]}")
    return "\n".join(out)


def hits_with_context(limit: int = 30) -> list[dict]:
    found: list[dict] = []
    for db in sorted(glob.glob(DB_GLOB), key=os.path.getmtime, reverse=True):
        try:
            con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
            cur = con.cursor()
            rows = cur.execute(
                "SELECT m.thread_id, m.seq, m.role, m.parts_json, t.title "
                "FROM messages m JOIN threads t ON t.id = m.thread_id "
                "WHERE m.parts_json LIKE '%gater%' OR m.parts_json LIKE '%project gate%' "
                "OR m.parts_json LIKE '%dual sign%' OR m.parts_json LIKE '%dual-sign%' "
                "ORDER BY m.ts DESC LIMIT 120").fetchall()
            con.close()
        except sqlite3.Error:
            continue
        for thread_id, seq, role, parts_json, title in rows:
            text = clean_parts(parts_json)
            match = PATTERN.search(text)
            if not match:
                # The keyword may live in a tool arg. Keep a short record rather than dropping it.
                frag = str(parts_json)
                index = PATTERN.search(frag)
                if not index:
                    continue
                snippet = frag[max(0, index.start() - CONTEXT):index.start() + CONTEXT]
            else:
                snippet = text[max(0, match.start() - CONTEXT):match.start() + CONTEXT]
            found.append({"db": db, "thread_id": thread_id, "seq": seq, "role": role,
                          "title": title, "snippet": snippet})
            if len(found) >= limit:
                return found
    return found


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--thread", default="")
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    rows = hits_with_context()
    if args.thread:
        rows = [row for row in rows if row["thread_id"].startswith(args.thread)]

    report = {"schema": "popit.gater-threads/1", "hits": rows, "count": len(rows),
              "pattern": PATTERN.pattern}
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  hits: {len(rows)}")
    for row in rows:
        print(f"\n  --- {os.path.basename(os.path.dirname(row['db']))} | "
              f"{row['thread_id'][:18]} seq={row['seq']} {row['role']} | {str(row['title'])[:50]}")
        text = re.sub(r"\s+", " ", row["snippet"])
        print(f"      {text[:620]}")
    print(f"\n  digest: {report['digest']}")

    # Declared artifacts change, so the receipt is always written through the kit.
    if args.receipt:
        ledger = Ledger(OWN)
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/gater-threads.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="gater-threads", hits=len(rows), digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'gater-threads.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
