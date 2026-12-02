"""Drive the Freebuff mission composer the way a person does: click the mission mode, fill it, send it.

Six attempts to deliver the handoff by typing have failed, and the owner named why:

    *"the way you're probing it is dogshit, the mission button adds the mission command"*

Measured, that is exactly right. Reading the accessibility tree shows the composer is not a plain text
field with a `/mission` prefix I should type:

    radio button   'Mission'                  <- the mode selector
    button         'Mission configuration'    <- the brief editor for it
    text           '/mission'                 <- what the mode writes into the composer itself
    edit           'Message Freebuff'  placeholder 'What should this mission achieve?'
    button         'Edit prompt'  ... 'Jump to prompt: What do you think of the music in this folder?'

So `/mission` is **produced by selecting the Mission mode**, not typed. My earlier runs typed it, which is
why the composer held `/mission  ` with nothing else and why the text after it arrived mangled: the mode
prefix and my text were competing for the same buffer.

## What this does instead

  1. **clear** the composer (backspaces via the driver — measured to work);
  2. **select the `Mission` radio button** by `SelectionItemPattern` (its rect is unreadable, so a click
     by coordinates is impossible; the pattern is the correct route for a radio);
  3. **read back** to confirm `/mission` appeared on its own — that is the signal the mode is on;
  4. **type the brief in ONE action** (measured: one-action fidelity `True`, per-character `False`);
  5. **read back** the composer, then **press `enter`** and read again;
  6. **verify in the store**: a new `messages` row in her thread.

Every step is read back before the next, and the report says which step failed rather than claiming a
send.

    python probes/freebuff_mission.py --dry
    python probes/freebuff_mission.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sqlite3
import sys
import time

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
sys.path.insert(0, str(POPIT))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
APP_DB = pathlib.Path.home() / ".config" / "freebuff-desktop" / "projects"
HER = "family_sound_registers"
THREAD_MARKER = "fe261f97"

BRIEF = ("Read F:/Documents/systems_orchestration_manager/projects/family_radio/docs/"
         "BUFFY-HANDOFF.md - the family radio renderer handoff. It says what is the office's and what "
         "is yours, and asks three questions only you can answer: is the library entry number stable "
         "across catalogue edits, will the library ever carry acoustic fields, and does match ever "
         "become non-null.")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry", action="store_true")
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    import cua
    from cua import UIA
    import comtypes.gen.UIAutomationClient as uiac

    app = cua._uia()
    module = UIA["module"]
    fleet = cua.Fleet(drivers=2)
    report: dict = {"schema": "popit.freebuff-mission/1", "brief_chars": len(BRIEF)}

    def read_composer() -> dict:
        task = fleet.submit([{"action": "composer_read", "window": "Freebuff"}], "cua-chat")
        result = fleet.wait(task["id"], timeout=60)
        for row in (result.get("results") or []):
            reading = row.get("reading") or {}
            if reading:
                return {"chars": reading.get("chars"), "text": reading.get("text") or "",
                        "submitted": reading.get("submitted"), "focus": reading.get("focus")}
        return {"refused": result.get("refusal") or "no reading"}

    def messages_count() -> int:
        for folder in sorted(APP_DB.iterdir()) if APP_DB.is_dir() else []:
            if HER in folder.name:
                db = folder / "desktop-v2.db"
                if db.is_file():
                    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
                    try:
                        return con.execute("select count(*) from messages").fetchone()[0]
                    finally:
                        con.close()
        return -1

    def elements():
        cua.focus("Freebuff")
        window = cua.find_window("Freebuff")
        root = app.ElementFromHandle(window["hwnd"])
        return root.FindAll(module.TreeScope_Descendants, app.CreateTrueCondition())

    def find(name: str, control_type: str = "") -> int:
        found = elements()
        for index in range(found.Length):
            try:
                element = found.GetElement(index)
                if (element.CurrentName or "") != name:
                    continue
                if control_type and (element.CurrentLocalizedControlType or "") != control_type:
                    continue
                return index
            except Exception:       # noqa: BLE001 - a stale element is not a finding
                continue
        return -1

    before_messages = messages_count()
    report["messages_before"] = before_messages
    print(f"  messages before: {before_messages}")

    # 1. clear the composer.
    for _ in range(2):
        task = fleet.submit([{"action": "focus"}] + [{"action": "key", "key": "backspace"}
                                                     for _ in range(30)], key="mission-clear")
        fleet.wait(task["id"], timeout=60)
    cleared = read_composer()
    report["cleared"] = cleared
    print(f"  cleared composer: chars={cleared.get('chars')} text={cleared.get('text', '')[:30]!r}")

    # 2. select the Mission radio button by pattern — its rect is unreadable, so a click cannot work.
    radio = find("Mission", "radio button")
    report["mission_radio_index"] = radio
    selected = False
    if radio >= 0:
        found = elements()
        element = found.GetElement(radio)
        try:
            pattern = element.GetCurrentPattern(10010)      # UIA_SelectionItemPatternId
            pattern.QueryInterface(uiac.IUIAutomationSelectionItemPattern).Select()
            selected = True
        except Exception as error:      # noqa: BLE001
            report["select_error"] = f"{type(error).__name__}: {error}"[:200]
    report["mission_selected"] = selected
    print(f"  Mission radio at {radio}, selected: {selected}")

    time.sleep(0.8)
    after_select = read_composer()
    report["after_select"] = after_select
    mode_ready = (after_select.get("text") or "").strip().startswith("/mission")
    print(f"  after select: chars={after_select.get('chars')} "
          f"text={after_select.get('text', '')[:60]!r}  mode_ready={mode_ready}")

    if args.dry:
        report["dry_run"] = True
        report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
        print("\n  dry run: nothing typed or sent")
        return 0

    # 3. type the brief in ONE action — measured: one-action fidelity True, per-character False.
    task = fleet.submit([{"action": "focus"}, {"action": "type", "text": BRIEF},
                         {"action": "wait", "ms": 900}], key="mission-brief")
    fleet.wait(task["id"], timeout=180)
    typed = read_composer()
    report["typed"] = typed
    fidelity = BRIEF[:60] in (typed.get("text") or "")
    report["brief_fidelity"] = fidelity
    print(f"  typed: chars={typed.get('chars')} fidelity={fidelity}")

    # 4. send.
    task = fleet.submit([{"action": "focus"}, {"action": "key", "key": "enter"},
                         {"action": "wait", "ms": 1200}], key="mission-send")
    sent = fleet.wait(task["id"], timeout=180)
    report["send"] = {"status": sent.get("status"), "refusal": sent.get("refusal")}
    time.sleep(3)

    after_messages = messages_count()
    post = read_composer()
    report["messages_after"] = after_messages
    report["post"] = post

    delivered = after_messages > before_messages
    report["verdict"] = {
        "composer_cleared": (cleared.get("chars") in (0, None)),
        "mission_mode_selected": selected,
        "brief_arrived_intact": fidelity,
        "send_carried": sent.get("status") == "done",
        "message_row_created": delivered,
        "messages": f"{before_messages} -> {after_messages}",
        "composer_after_send": post.get("chars"),
        "why": ("a new message row exists in her thread, so the mission brief reached her session"
                if delivered else
                "no message row was created, so the brief did not reach her session"),
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  send: {report['send']}")
    print(f"  composer after send: chars={post.get('chars')} text={post.get('text', '')[:40]!r}")
    print(f"  messages: {before_messages} -> {after_messages}")
    print(f"  delivered: {delivered}")
    print(f"  {report['verdict']['why']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        ledger = Ledger(OWN)
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/freebuff-mission.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="freebuff-mission", delivered=delivered,
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'freebuff-mission.json'}")
    return 0 if delivered else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
