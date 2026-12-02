"""Check Buffy's Freebuff session evidence for the dropped project gater.

The owner's correction, verbatim: *"You did not check buffy's freebuff session history or the family
tools. You've been silently slowing down by avoiding autonomous family work with the devkit and cua
civilians. Check the freebuff evidence in the civilian restore repository using the devkit."*

Both halves are right and both are repaired here.

**Why the session DB matters for this question.** Freebuff Desktop stores every turn in a per-project
SQLite database, and tool calls — including `ask_questions` with the owner's rendered answers — are
saved as `parts_json` on each message. A gate that "was dropped when my PC restarted" was almost
certainly *specified in a conversation*, so the specification is still in the database even if the
code is gone. Searching source for a `gater` file could never have found it; the owner's instruction
to dual-sign calls into family projects would be a decision, and decisions live here.

The trap the skill names: `messages` has **no `text` column** — content is only in `parts_json`.
A `LIKE` on a `text` column returns nothing and looks like "no evidence".

Two readers, both read-only:

  1. **the session store** at `~/.config/freebuff-desktop/projects/*/desktop-v2.db`, opened
     `mode=ro` so a live app is never disturbed;
  2. **the family's own evidence** in `civilian-restore`, read through the kit's ticketed carrier —
     because the owner named that repository as the place the freebuff evidence lives.

    python probes/buffy_evidence.py
    python probes/buffy_evidence.py --ticket <ticket> --receipt
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import pathlib
import sqlite3
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit import pin  # noqa: E402

SHELL = pathlib.Path(pin.SOURCE).parents[1]
if SHELL.is_dir() and str(SHELL) not in sys.path:
    sys.path.insert(0, str(SHELL))

from devkit.debian import Debian  # noqa: E402
from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()

# The words this question is actually about. Searched as substrings over parts_json.
KEYWORDS = ("gater", "geyter", "dual sign", "dual-sign", "dual signature", "sign your call",
            "signing into family", "project gate", "cua project")
DB_GLOB = os.path.expanduser("~/.config/freebuff-desktop/projects/*/desktop-v2.db")


def session_dbs() -> list[dict]:
    """Every Freebuff session DB, newest first, with the project path it belongs to."""
    found: list[dict] = []
    for path in sorted(glob.glob(DB_GLOB), key=os.path.getmtime, reverse=True):
        entry = {"path": path, "mtime": os.path.getmtime(path)}
        project_json = os.path.join(os.path.dirname(path), "project.json")
        if os.path.exists(project_json):
            try:
                entry["project_path"] = json.load(open(project_json, encoding="utf-8")).get(
                    "projectPath", "")
            except (OSError, ValueError):
                entry["project_path"] = ""
        try:
            con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
            cur = con.cursor()
            entry["messages"] = cur.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
            last = cur.execute("SELECT MAX(ts) FROM messages").fetchone()[0]
            entry["last_ts"] = last
            con.close()
        except sqlite3.Error as error:
            entry["error"] = f"{type(error).__name__}: {error}"[:160]
        found.append(entry)
    return found


def search_sessions(keywords: tuple[str, ...]) -> dict:
    """Find threads whose parts_json mentions any keyword. Returns thread ids and hit counts."""
    per_db: list[dict] = []
    for path in sorted(glob.glob(DB_GLOB), key=os.path.getmtime, reverse=True):
        try:
            con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
            cur = con.cursor()
            hits: dict[str, dict] = {}
            for keyword in keywords:
                rows = cur.execute(
                    "SELECT t.id, t.title, COUNT(*) AS hits, MAX(m.ts) AS last_ts "
                    "FROM messages m JOIN threads t ON t.id = m.thread_id "
                    "WHERE m.parts_json LIKE ? GROUP BY t.id ORDER BY hits DESC LIMIT 6",
                    (f"%{keyword}%",)).fetchall()
                for thread_id, title, count, last_ts in rows:
                    bucket = hits.setdefault(thread_id, {"thread_id": thread_id, "title": title,
                                                         "hits": 0, "last_ts": last_ts,
                                                         "keywords": []})
                    bucket["hits"] += count
                    bucket["keywords"].append(keyword)
            con.close()
        except sqlite3.Error as error:
            per_db.append({"db": path, "error": f"{type(error).__name__}: {error}"[:160]})
            continue
        if hits:
            per_db.append({"db": path, "project_path": _project_path(path),
                           "threads": sorted(hits.values(), key=lambda row: -row["hits"])[:6]})
    return {"searched": len(glob.glob(DB_GLOB)), "results": per_db}


def _project_path(db: str) -> str:
    project_json = os.path.join(os.path.dirname(db), "project.json")
    if os.path.exists(project_json):
        try:
            return json.load(open(project_json, encoding="utf-8")).get("projectPath", "")
        except (OSError, ValueError):
            return ""
    return ""


def recover_answers(keywords: tuple[str, ...], limit: int = 40) -> list[dict]:
    """Every completed `ask_questions` output in a thread that mentions a keyword.

    This is the part the skill calls the killer feature, and it is the part that matters here: if the
    owner was ever *asked* about dual-signing calls into family projects, the question and his answer
    are verbatim in this column, whatever happened to the code.
    """
    recovered: list[dict] = []
    seen: set[tuple[str, int]] = set()
    for path in sorted(glob.glob(DB_GLOB), key=os.path.getmtime, reverse=True):
        try:
            con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
            cur = con.cursor()
            rows = cur.execute(
                "SELECT m.thread_id, m.seq, m.role, m.parts_json, t.title "
                "FROM messages m JOIN threads t ON t.id = m.thread_id "
                "WHERE m.parts_json LIKE '%ask_questions%' ORDER BY m.ts DESC LIMIT 400").fetchall()
            con.close()
        except sqlite3.Error:
            continue
        for thread_id, seq, role, parts_json, title in rows:
            if (thread_id, seq) in seen:
                continue
            try:
                parts = json.loads(parts_json or "[]")
            except ValueError:
                continue
            blob = (parts_json or "").lower()
            if not any(keyword.lower() in blob for keyword in keywords):
                continue
            for part in parts:
                if part.get("kind") != "tool" or part.get("toolName") != "ask_questions":
                    continue
                output = part.get("output")
                if not output:
                    continue
                seen.add((thread_id, seq))
                recovered.append({"thread": thread_id, "seq": seq, "title": title,
                                  "db": path, "answers": str(output)[:3000]})
                if len(recovered) >= limit:
                    return recovered
    return recovered


def family_evidence(debian: Debian, ticket: str) -> dict:
    """The freebuff evidence the owner named, inside civilian-restore, read through the carrier."""
    listing = debian.run(
        "find /srv /home/alacrity -maxdepth 4 -iname '*freebuff*' "
        "-not -path '*/node_modules/*' 2>/dev/null | head -30", ticket=ticket)
    greps = debian.run(
        "grep -rli 'freebuff' /srv/civilian-restore /srv/popit-shell 2>/dev/null "
        "--include='*.md' --include='*.json' --include='*.py' | head -25", ticket=ticket)
    return {"paths": [line for line in (listing.get("stdout") or "").splitlines() if line.strip()],
            "mentions": [line for line in (greps.get("stdout") or "").splitlines() if line.strip()],
            "state": listing.get("state")}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ticket", default="")
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    report: dict = {"schema": "popit.buffy-evidence/1",
                    "keywords": list(KEYWORDS),
                    "databases": session_dbs(),
                    "search": search_sessions(KEYWORDS),
                    "answers": recover_answers(KEYWORDS)}

    ledger = Ledger(OWN)
    if args.ticket:
        report["family_evidence"] = family_evidence(Debian(ledger), args.ticket)

    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    # The Windows console is cp1252 and these answers carry arrows and non-Latin script. Writing UTF-8
    # straight to the wrapped stdout raised UnicodeEncodeError and killed the probe *after* it had done
    # all the work and before it wrote its receipt, which is the worst possible place to fail.
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    print(f"  session databases: {len(report['databases'])}")
    for entry in report["databases"][:6]:
        print(f"    {entry.get('messages', '?')} msgs | {entry.get('project_path', '')[:70]}")
    print(f"\n  searched: {report['search']['searched']} db(s)")
    for block in report["search"]["results"]:
        if block.get("error"):
            print(f"    ERROR {block['db']}: {block['error']}")
            continue
        print(f"    {block['db']}")
        print(f"      project: {block.get('project_path', '')}")
        for thread in block["threads"]:
            print(f"      thread {thread['thread_id'][:20]} hits={thread['hits']} "
                  f"kw={thread['keywords']} | {str(thread['title'])[:60]}")

    print(f"\n  recovered ask_questions answers: {len(report['answers'])}")
    for entry in report["answers"][:6]:
        print(f"    [{entry['seq']}] {str(entry['title'])[:60]}")
        print(f"      {entry['answers'][:400]}")
    print(f"\n  digest: {report['digest']}")

    if args.receipt:
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/buffy-evidence.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="buffy-evidence", databases=len(report["databases"]),
                      answers=len(report["answers"]),
                      threads=sum(len(b.get("threads") or []) for b in report["search"]["results"]))
        print(f"  receipt: {PROJECT / 'reports' / 'buffy-evidence.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
