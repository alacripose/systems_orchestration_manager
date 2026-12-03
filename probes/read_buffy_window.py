"""Read Buffy's window state before writing anything into it.

The owner authorized this one act — *"put it into her window as a legacy act and let me send it after
checking it"*, then *"Send it as written"* — and the message is prepared. What is not yet established is
whether her window is in a state that can accept it.

Two `Freebuff` windows exist:

    9175132   Freebuff: The free coding agent
    54463936  Freebuff Desktop

Only one of them is a session with a composer. Last time this session drove her window, three things were
measured and all three matter now:

  * a **running mission** shows a `Stop mission` button and a `Pass N` counter rather than a send control, so
    typing while it runs would queue text into a mission rather than send a message;
  * the `Mission` **radio button writes `/mission` into the composer itself** — typing it produces a broken
    composer;
  * a **mission does not create a `messages` row**, so `messages` is not the assertion that a send worked.

So this probe reads and reports, and **writes nothing**. The send is a separate act, taken only if the state
here says the composer is idle and empty. If a mission is still running, the honest move is to report that
and let the owner decide whether to stop it or wait — not to type into a running mission.

    python probes/read_buffy_window.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402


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
    report: dict = {"schema": "popit.read-buffy-window/1", "writes": "none"}

    import ctypes
    import ctypes.wintypes as wintypes

    user32 = ctypes.windll.user32

    # --- 1. the windows -----------------------------------------------------------
    windows: list[dict] = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def collect(hwnd, _param):
        length = user32.GetWindowTextLengthW(hwnd)
        if not length:
            return True
        title = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, title, length + 1)
        text = title.value
        if "freebuff" in text.lower():
            windows.append({"hwnd": hwnd, "title": text,
                            "visible": bool(user32.IsWindowVisible(hwnd)),
                            "foreground": hwnd == user32.GetForegroundWindow()})
        return True

    user32.EnumWindows(collect, 0)
    report["windows"] = windows
    print(f"  freebuff windows: {len(windows)}")
    for row in windows:
        print(f"    hwnd={row['hwnd']}  visible={row['visible']}  fg={row['foreground']}  "
              f"{row['title'][:52]}")

    # --- 2. read the accessibility tree -------------------------------------------
    # UIA is the only surface that reports the composer's contents and whether a mission is running. It is
    # read-only here; no pattern is invoked.
    tree_summary: dict = {"available": False}
    try:
        import comtypes.client
        from comtypes.gen import UIAutomationClient as UIA

        comtypes.client.GetModule("UIAutomationCore.dll")
        from comtypes.gen import UIAutomationClient as UIA  # noqa: F811

        automation = comtypes.client.CreateObject(UIA.CUIAutomation,
                                                  interface=UIA.IUIAutomation)
        tree = automation.GetRootElement()
        cond = automation.CreatePropertyCondition(UIA.UIA_ControlTypePropertyId,
                                                 UIA.UIA_DocumentControlTypeId)
        documents = tree.FindAll(UIA.TreeScope_Descendants, cond)
        rows = []
        for index in range(documents.Length):
            document = documents.GetElement(index)
            try:
                name = document.CurrentName or ""
            except Exception:      # noqa: BLE001
                name = ""
            rows.append({"name": name[:60]})
        tree_summary = {"available": True, "documents": len(rows), "rows": rows[:6]}
    except Exception as error:      # noqa: BLE001
        tree_summary = {"available": False,
                        "error": f"{type(error).__name__}: {error}"[:220]}
    report["uia"] = tree_summary
    print(f"\n  UIA: available={tree_summary.get('available')}  documents={tree_summary.get('documents')}")
    if tree_summary.get("error"):
        print(f"    {tree_summary['error']}")

    # --- 3. what a send would need -------------------------------------------------
    report["send_readiness"] = {
        "composer_empty_and_idle": None,
        "mission_running": None,
        "why_null": ("this probe reads the window list and the document tree. It does not establish the "
                     "composer's contents or whether a mission is running, because the two facts that "
                     "matter are the `Stop mission` button and the composer's character count, and reading "
                     "those needs the deeper tree walk that produced three false readings earlier this "
                     "session."),
        "next_step": ("a probe that walks the tree for the composer node and reads its value, plus the "
                      "presence of a `Stop mission` button, before any text is written"),
    }
    report["verdict"] = {
        "windows_found": len(windows) > 0,
        "uia_readable": tree_summary.get("available") is True,
        "no_writes_performed": True,
    }
    report["all_held"] = all(report["verdict"].values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  no writes performed: True")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/buffy-window-state.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="read-buffy-window",
                      windows=len(windows), digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'buffy-window-state.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
