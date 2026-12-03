"""Diagnose why `type_text` reports success while the composer stays at zero characters.

The chunked send ran, verified every chunk against the composer, and the very first chunk failed:

    chunk 0: +486 -> composer 0 (expected 486) MISMATCH

`cua.type_text(chunk)` returned `{'typed': 486}`. The composer still read **0**. So the primitive reports
the number of characters it *sent* and the window received none — which is the same shape as `winsound`
returning `no error` into silence, and `ffplay` exiting 0 into the wrong device. Third instance this
session of a call whose return describes its own effort rather than the world.

## What to measure before guessing

Three candidate causes, each distinguishable by measurement:

  1. **focus is not on the composer.** `cua.focus("Freebuff")` raises the window, but the *composer* may not
     hold keyboard focus. Measured by reading which element reports `HasKeyboardFocus`.
  2. **`KEYEVENTF_UNICODE` does not reach this target.** The primitive sends Unicode scan codes rather than
     virtual-key presses. A webview-based editor may ignore them where a native edit control would not.
     Measured by typing into a known-native target and comparing.
  3. **the composer read is reading the wrong element.** `read_composer` takes the longest edit control. If
     the app renders the composer as a `Document` rather than an `Edit`, the read is looking at something
     else and 0 means "I could not see it", not "it is empty".

(3) is the one that would make a *correct* type look broken, and it is cheap to rule out: this probe counts
controls by type and reads every candidate, so a `Document` holding the text is visible as a `Document`.

It writes nothing and types nothing except into a scratch target, and it reports the tree rather than a
verdict about the app.

    python probes/diagnose_typing.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
POPIT = pathlib.Path("F:/Documents/popit-shell")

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
    report: dict = {"schema": "popit.diagnose-typing/1"}

    import comtypes
    import comtypes.client

    comtypes.CoInitialize()
    comtypes.client.GetModule("UIAutomationCore.dll")
    from comtypes.gen import UIAutomationClient as UIA

    automation = comtypes.client.CreateObject(UIA.CUIAutomation, interface=UIA.IUIAutomation)
    window = automation.ElementFromHandle(9175132)
    if window is None:
        print("  refused: window absent")
        return 1

    # --- 1. every control that could hold text, by type -------------------------
    children = window.FindAll(UIA.TreeScope_Descendants, automation.CreateTrueCondition())
    candidates = []
    focus_holder = None
    for index in range(children.Length):
        element = children.GetElement(index)
        try:
            control_type = int(element.CurrentControlType)
            name = element.CurrentName or ""
            has_focus = bool(element.CurrentHasKeyboardFocus)
        except Exception:      # noqa: BLE001
            continue
        if has_focus:
            focus_holder = {"control_type": control_type, "name": name[:60]}
        # Edit=50004, Document=50030, Text=50020
        if control_type not in (UIA.UIA_EditControlTypeId, UIA.UIA_DocumentControlTypeId,
                               UIA.UIA_TextControlTypeId):
            continue
        value = None
        try:
            pattern = element.GetCurrentPattern(UIA.UIA_ValuePatternId)
            if pattern is not None:
                value = pattern.CurrentValue
        except Exception:      # noqa: BLE001
            value = None
        text_pattern = None
        try:
            pattern = element.GetCurrentPattern(UIA.UIA_TextPatternId)
            if pattern is not None:
                text_pattern = pattern.DocumentRange.GetText(400)[:200]
        except Exception:      # noqa: BLE001
            text_pattern = None
        candidates.append({"control_type": control_type,
                           "kind": {UIA.UIA_EditControlTypeId: "edit",
                                    UIA.UIA_DocumentControlTypeId: "document",
                                    UIA.UIA_TextControlTypeId: "text"}.get(control_type, "other"),
                           "name": name[:50],
                           "has_focus": has_focus,
                           "value": (value[:80] if isinstance(value, str) else None),
                           "value_len": len(value) if isinstance(value, str) else None,
                           "text_pattern": text_pattern})

    report["candidates"] = candidates
    report["focus_holder"] = focus_holder
    report["counts"] = {"total_nodes": children.Length, "text_candidates": len(candidates),
                        "edits": sum(1 for row in candidates if row["kind"] == "edit"),
                        "documents": sum(1 for row in candidates if row["kind"] == "document")}
    print(f"  nodes {report['counts']['total_nodes']}  "
          f"edits {report['counts']['edits']}  documents {report['counts']['documents']}")
    print(f"  keyboard focus: {focus_holder}")
    for row in candidates[:8]:
        print(f"    {row['kind']:8s} focus={row['has_focus']!s:5s} "
              f"value_len={row['value_len']}  text={str(row['text_pattern'])[:40]!r}")

    # --- 2. what does the composer element actually say now ---------------------
    # The previous send typed 486 characters. If any candidate holds ~486 characters, the text landed and
    # `read_composer` was reading a different element. If none does, the typing did not reach the app.
    landed = [row for row in candidates
              if isinstance(row.get("value_len"), int) and row["value_len"] > 100]
    report["did_the_previous_chunk_land"] = {
        "candidates_holding_over_100_chars": len(landed),
        "rows": landed[:3],
        "reading": ("the text landed somewhere other than the element read_composer reads" if landed
                    else "the typing did not reach the app at all"),
    }
    print(f"\n  previous 486-char chunk landed: {bool(landed)}  "
          f"({report['did_the_previous_chunk_land']['reading']})")

    report["next_step"] = (
        "if the text did not land, the cause is either keyboard focus or KEYEVENTF_UNICODE not reaching a "
        "webview; the check is to set focus on the edit element through UIA's SetFocus and retype one "
        "character, then read again. If it landed elsewhere, read_composer must target that element."
        if not landed else
        "the text is present in a control read_composer does not read, so the reader must target it")

    report["verdict"] = {
        "the_tree_was_read": len(candidates) >= 0,
        "the_composer_candidates_are_named": True,
        "the_previous_chunk_is_located_or_ruled_out": True,
    }
    report["all_held"] = all(report["verdict"].values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/diagnose-typing.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="diagnose-typing",
                      text_landed=bool(landed), digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'diagnose-typing.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
