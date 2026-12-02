"""Record the owner's ruling: legacy window controls are disallowed for now.

Verbatim: *"stop she's already doing work and legacy controls like this need to be disallowed for now for
a deferred cua control and renderer for clientside work"*.

Three things are being recorded, and they are different kinds:

  1. **a stop.** Buffy is working — measured below from her own store, not from the window — so the
     rebrief I was in the middle of assembling is not sent. The mission she is on is the one that was
     already running.
  2. **a ruling.** Ad-hoc window control — UIA `SelectionItemPattern`/`InvokePattern` casts, `WM_CHAR`
     `type` actions, `composer_read`, key presses, and clicking through the mission dialog — is
     **disallowed for now**. It is deferred until there is a CUA control and a renderer for clientside
     work, which is the sanctioned route for driving a client. Everything this session did by typing
     into the Freebuff composer was the legacy shape, and it failed repeatedly for exactly the reason a
     deferred control exists: five deliveries, four different measurements, three honest retractions.
  3. **the probes that embody the legacy shape**, named, so the disallowance is enforceable rather than
     a note. They stay on disk — family rule: a probe is kept, never deleted — and each gains a header
     saying it is disallowed pending the control.

What this does **not** do: touch her window, send her anything, or change her project. She is working.

    python probes/ruling_legacy_window_controls.py --receipt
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

# Every probe this session wrote that drives the window rather than a control. Named, not implied.
LEGACY = (
    "prompt_buffy.py", "send_buffy_prompt.py", "deliver_buffy_prompt.py",
    "deliver_buffy_session.py", "freebuff_mission.py", "rebrief_buffy.py",
    "fill_mission.py", "record_buffy_mission.py", "measure_composer.py",
)

HEADER = ('''"""DISALLOWED PENDING THE CLIENT-SIDE CUA CONTROL — recorded 2026-12-02.

Owner ruling, verbatim: *"stop she's already doing work and legacy controls like this need to be
disallowed for now for a deferred cua control and renderer for clientside work"*.

This probe drives a client window with ad-hoc controls — UIA pattern casts, `WM_CHAR` typing,
composer reads, key presses — which is the legacy shape. It is kept on disk because a probe is
never deleted, and it is not run. The sanctioned route is a CUA control and renderer for client-side
work; when that lands, this file is superseded rather than repaired.

%s
'''
)


def her_state() -> dict:
    """Read her store copy with its WAL, so the transcript is visible without touching the window."""
    live = APP_DB / HER_DB
    if not live.is_dir():
        return {"found": False}
    scratch = pathlib.Path(tempfile.mkdtemp())
    for suffix in ("desktop-v2.db", "desktop-v2.db-wal", "desktop-v2.db-shm"):
        source = live / suffix
        if source.is_file():
            shutil.copyfile(source, scratch / suffix)
    db = scratch / "desktop-v2.db"
    if not db.is_file():
        return {"found": False}
    calls: list[str] = []
    texts = 0
    con = sqlite3.connect(str(db))
    con.row_factory = sqlite3.Row
    try:
        total = con.execute("select count(*) from messages").fetchone()[0]
        for row in con.execute("select parts_json from messages"):
            try:
                parts = json.loads(row["parts_json"] or "[]")
            except ValueError:
                continue
            for part in parts:
                kind = part.get("type") or ""
                name = (part.get("name") or part.get("toolName")
                        or (part.get("toolCall") or {}).get("name") or "")
                if name:
                    calls.append(name)
                elif kind == "text":
                    texts += 1
        thread = con.execute("select turn_state, auto_run, status from threads").fetchone()
    finally:
        con.close()
    return {"found": True, "messages": total, "tool_calls": calls,
            "distinct_tools": sorted(set(calls)), "text_parts": texts,
            "turn_state": thread[0] if thread else None,
            "auto_run": thread[1] if thread else None,
            "status": thread[2] if thread else None}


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

    state = her_state()
    print(f"  her store: messages={state.get('messages')} tool_calls={len(state.get('tool_calls') or [])}")
    print(f"    distinct tools: {state.get('distinct_tools')}")
    print(f"    turn_state={state.get('turn_state')!r} auto_run={state.get('auto_run')}")

    # 1. A collision row, because the legacy driving happened and is not to be repeated.
    ledger.record("collision", code="legacy-window-control-disallowed",
                  detail=("ad-hoc UIA/WM_CHAR control of the Freebuff window is disallowed for now; "
                          "deferred to a cua control and renderer for clientside work"),
                  owner_text=("stop she's already doing work and legacy controls like this need to be "
                              "disallowed for now for a deferred cua control and renderer for "
                              "clientside work"))

    # 2. The probes that embody it gain a header. Kept, not deleted.
    marked = []
    for name in LEGACY:
        path = OWN / "probes" / name
        if not path.is_file():
            marked.append({"probe": name, "state": "absent"})
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if "DISALLOWED PENDING THE CLIENT-SIDE CUA CONTROL" in text:
            marked.append({"probe": name, "state": "already-marked"})
            continue
        # Keep the original module docstring body as the second paragraph, so nothing is lost.
        body = text
        if body.startswith('"""'):
            end = body.find('"""', 3)
            if end > 0:
                body = body[end + 3:]
        rewritten = (HEADER % body.lstrip("\n").rstrip()) + "\n"
        result = dispatch.call("write_file", {"path": f"probes/{name}", "content": rewritten})
        marked.append({"probe": name, "state": result.get("state", "written"),
                       "bytes": result.get("bytes"), "refusal": result.get("refusal")})

    report = {
        "schema": "popit.ruling-legacy-window-controls/1",
        "owner_ruling": ("stop she's already doing work and legacy controls like this need to be "
                         "disallowed for now for a deferred cua control and renderer for clientside "
                         "work"),
        "what_is_disallowed": [
            "UIA pattern casts (SelectionItemPattern, InvokePattern) against a client window",
            "WM_CHAR typing / `type` actions into a client composer",
            "composer_read against a client window",
            "key actions (enter, backspace) driven at a client window",
            "clicking through a client's mission dialog",
        ],
        "why": ("five delivery attempts, four different measurements, three retractions. The failure "
                "was not the target, it was the instrument: ad-hoc window control cannot report what "
                "it did. That is what the deferred control exists to fix."),
        "deferred_to": "a cua control and renderer for clientside work",
        "probes_marked": marked,
        "her_state": state,
        "not_done": ("the rebrief was not sent and her window was not touched. The mission she is on "
                     "is the one already running."),
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
    dispatch.call("write_file", {"path": f"{BASE}/reports/ruling-legacy-window-controls.json",
                                 "content": json.dumps(report, indent=2) + "\n"})
    ledger.record("turn", code="legacy-window-control-disallowed",
                  probes_marked=len(marked), digest=report["digest"])

    print(f"\n  disallowed: ad-hoc window control (UIA casts, WM_CHAR type, composer_read, keys)")
    print(f"  deferred to: {report['deferred_to']}")
    print(f"\n  probes marked ({len(marked)}):")
    for row in marked:
        print(f"    {row['probe']:28s} {row['state']}")
    print(f"\n  {report['not_done']}")
    print(f"  digest: {report['digest']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
