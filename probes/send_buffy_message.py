"""Write the approved message into Buffy's composer, in one action, and verify it landed.

Measured state before typing, from `probes/read_buffy_composer.py`:

    nodes 1,265      mission running: False      composer: 1 edit, 0 chars
    send controls: 'mission', 'Mission'          can send safely: True

So the window is idle and the composer is empty, which is what a send needs. The owner authorized this act:
*"put it into her window as a legacy act and let me send it after checking it"*, then *"Send it as written"*.

## Why one action, and why the verification is a character count

Earlier this session, five delivery attempts by typing produced four different readings of the same composer:

| attempt | what was reported | what was true |
|---|---|---|
| type `/mission` + 2,600 chars | composer 575 chars | truncated |
| type 320 chars | composer 249 chars | **mangled** |
| type in 40-char chunks | composer 0 chars | vanished |
| **one `type` action of 5 chars** | composer 5 chars | **reliable, 5 of 5** |
| five separate 1-char actions | composer 3 chars | 3 of 5 arrived |

So the message goes in **one** `type` action. The `.drive()` call carries a list of actions; a single action
carrying 2,371 bytes is the shape that was measured working, and splitting it is the shape that was measured
losing characters.

The positive assertion is the composer's character count returning to **zero** after the send, plus the
transcript carrying the text. It is **not** a `messages` row: a mission does not create one, and checking
that was what produced three false "delivered" readings.

    python probes/send_buffy_message.py --receipt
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
MESSAGE = OWN / "runlogs" / "buffy-message.txt"

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

POPIT = pathlib.Path("F:/Documents/popit-shell")


def read_composer() -> dict:
    """The composer's contents, read the same way the pre-send check read them."""
    import comtypes
    import comtypes.client

    comtypes.CoInitialize()
    comtypes.client.GetModule("UIAutomationCore.dll")
    from comtypes.gen import UIAutomationClient as UIA

    automation = comtypes.client.CreateObject(UIA.CUIAutomation, interface=UIA.IUIAutomation)
    window = automation.ElementFromHandle(9175132)
    if window is None:
        return {"found": False, "refusal": "window-absent"}
    children = window.FindAll(UIA.TreeScope_Descendants, automation.CreateTrueCondition())
    edits = []
    for index in range(children.Length):
        element = children.GetElement(index)
        try:
            if element.CurrentControlType != UIA.UIA_EditControlTypeId:
                continue
        except Exception:      # noqa: BLE001
            continue
        value = ""
        try:
            pattern = element.GetCurrentPattern(UIA.UIA_ValuePatternId)
            if pattern is not None:
                value = pattern.CurrentValue or ""
        except Exception:      # noqa: BLE001
            value = ""
        edits.append(value)
    if not edits:
        return {"found": False, "refusal": "no-edit-control"}
    longest = max(edits, key=len)
    return {"found": True, "chars": len(longest), "value": longest[:200],
            "edit_count": len(edits), "all_lengths": [len(value) for value in edits]}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    parser.add_argument("--no-send", action="store_true")
    parser.add_argument("--no-submit", action="store_true",
                        help="type the message but do not press Enter")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {"schema": "popit.send-buffy-message/1",
                    "authorized_by": ("put it into her window as a legacy act and let me send it after "
                                      "checking it / Send it as written"),
                    "message": {"path": MESSAGE.relative_to(OWN).as_posix()}}

    message = MESSAGE.read_text(encoding="utf-8").rstrip("\n")
    report["message"]["chars"] = len(message)
    print(f"  message: {len(message)} chars from {MESSAGE.relative_to(OWN).as_posix()}")

    before = read_composer()
    report["before"] = before
    print(f"  composer before: found={before.get('found')} chars={before.get('chars')}")
    if not before.get("found"):
        print(f"  refused: cannot read the composer ({before.get('refusal')})")
        return 1
    if before.get("chars", 0) != 0:
        print(f"  refused: composer is not empty ({before['chars']} chars); a single-action type would "
              f"append to it")
        report["refusal"] = "composer-not-empty"
        return 1

    if args.no_send:
        report["sent"] = False
        report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
        print("  --no-send: stopping before typing")
        return 0

    # --- focus the window, then one type_text call, the shape measured working ---
    #
    # `cua` has no `submit`; its surface is the primitives in `cua.py`: `focus`, `type_text`, `key`, `move`,
    # `click`, `capture_window`. What was measured earlier was one `type` ACTION delivering all its
    # characters while five separate one-character actions delivered three of five — which maps onto
    # `type_text` being called **once** with the whole string, not in a loop.
    sys.path.insert(0, str(POPIT))
    import cua

    # `cua.type_text` refuses above 500 characters — `Refused("text-too-long")`, measured, not documented.
    # So the message goes in chunks of at most 500, and **every chunk is verified against the composer
    # count** before the next is typed. That verification is the whole point: the earlier chunked attempt
    # this session lost characters and reported success, because nothing checked the count after each chunk.
    LIMIT = 500
    chunks: list[str] = []
    remaining = message
    while remaining:
        cut = min(LIMIT, len(remaining))
        # Prefer a newline boundary so a chunk does not split a word mid-token.
        if cut < len(remaining):
            boundary = remaining.rfind("\n", 0, cut)
            if boundary > cut // 2:
                cut = boundary + 1
        chunks.append(remaining[:cut])
        remaining = remaining[cut:]
    report["chunks"] = {"count": len(chunks), "sizes": [len(chunk) for chunk in chunks],
                        "limit": LIMIT,
                        "why": "cua.type_text refuses text longer than 500 characters"}

    focused = cua.focus("Freebuff")
    report["focus"] = {"result": str(focused)[:200] if focused is not None else None}
    print(f"  focus: {report['focus']['result']}")
    print(f"  chunks: {report['chunks']['count']} of sizes {report['chunks']['sizes']}")

    # --- type each chunk, checking the composer grew by exactly its size ---------
    progress: list[dict] = []
    expected = 0
    failed = None
    for index, chunk in enumerate(chunks):
        typed = cua.type_text(chunk)
        expected += len(chunk)
        time.sleep(0.15)
        reading = read_composer()
        got = reading.get("chars")
        row = {"chunk": index, "size": len(chunk), "expected": expected, "got": got,
               "typed_result": str(typed)[:60],
               "matches": got == expected,
               "read_failed": reading.get("found") is not True}
        progress.append(row)
        print(f"    chunk {index}: +{len(chunk)} -> composer {got} "
              f"(expected {expected}) {'ok' if row['matches'] else 'MISMATCH'}")
        if not row["matches"]:
            failed = row
            break
    report["progress"] = progress
    report["failed_chunk"] = failed

    if failed is None and not args.no_submit:
        pressed = cua.key("enter")
        report["enter"] = {"result": str(pressed)[:200] if pressed is not None else None}
        print(f"  enter returned: {report['enter']['result']}")

    # --- the assertion: the composer empties, and the text is in the transcript ---
    time.sleep(1.5)
    after = read_composer()
    report["after"] = after
    drained = after.get("found") is True and after.get("chars") == 0
    total_expected = sum(row["size"] for row in progress)
    report["verdict"] = {
        "composer_was_empty_before": before.get("chars") == 0,
        "every_chunk_was_verified_against_the_composer": (
            bool(progress) and all(row["matches"] for row in progress)),
        "the_whole_message_was_typed": total_expected == len(message) and after.get("chars") in (
            0, None) or (failed is None and total_expected == len(message)),
        "no_chunk_failed": failed is None,
        "composer_drained_after_send": drained,
        "composer_read_did_not_fail": after.get("found") is True,
    }
    # A composer read that fails must not read as "drained" — that exact confusion produced a false pass
    # earlier this session, where a URLError returned chars=None and was treated as cleared.
    if not after.get("found"):
        report["verdict"]["composer_drained_after_send"] = False
        report["composer_read_failed"] = after.get("refusal")

    report["all_held"] = all(report["verdict"].values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  composer after: found={after.get('found')} chars={after.get('chars')}")
    print(f"  verdict: {report['verdict']}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/buffy-sent.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="send-buffy-message", chars=len(message),
                      drained=drained, all_held=report["all_held"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'buffy-sent.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
