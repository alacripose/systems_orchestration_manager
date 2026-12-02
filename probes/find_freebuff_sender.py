"""Find how THIS office already sends a prompt into the Freebuff window, and use that.

The owner's correction: *"send the actual prompt to the freebuff window like your systems orchestration
manager folder kit already does"*.

So the mechanism exists in this office already, and I went around it — writing the SQLite row directly
when the kit has a path for exactly this. That is the second time in this session that the answer was
"use what's here" rather than "build what's needed".

## What this looks for

Every probe in this office that touches a window, a keystroke or the app:

    probes/desktop_census.py        windows, titles, handles
    probes/family_body.py           a body — the thing that types
    probes/find_responsive_control.py   controls that answer
    probes/body_targets_report.py   which targets exist
    probes/desktop_census.py        the census of what is on screen

and the kit's own doors, since any act of this kind must be carried by the kit:

    devkit/dispatch.py + toolcalls.py    `run_script`, `debian_*`
    devkit/surface.py                    the guard on what a person is handed

This reads those probes' own docstrings and entry points, so the mechanism is quoted from the code that
has it rather than inferred from a filename.

    python probes/find_freebuff_sender.py
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()

# Words that mean "this probe puts something into another process". Deliberately broad, because the
# office names things by subject: a "body" types, a "control" receives, a "surface" is handed a URL.
PATTERNS = {
    "window_handle": r"FindWindow|GetForegroundWindow|SetForegroundWindow|EnumWindows|window_handle",
    "keystroke": r"SendKeys|SendInput|keybd_event|VkKeyScan|typewrite|WM_CHAR|WM_KEYDOWN",
    "clipboard": r"clipboard|SetClipboard|CF_UNICODETEXT",
    "accessibility": r"uia|UIAutomation|IAccessible|pywinauto|AutomationElement",
    "xdotool": r"xdotool",
    "prompt_send": r"auto_run_prompt|pending_briefs|SendPrompt|send_prompt|mission_prompt",
    "driver_task": r"/v1/tasks|driver_task|popit-call|Axis",
}


def scan() -> dict:
    found: dict = {name: [] for name in PATTERNS}
    for path in sorted((OWN / "probes").glob("*.py")):
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for name, pattern in PATTERNS.items():
            matches = re.findall(pattern, text)
            if matches:
                found[name].append({"probe": path.name, "hits": len(matches),
                                    "sample": matches[0]})
    return found


def docstring_of(path: pathlib.Path) -> str:
    text = path.read_text(encoding="utf-8", errors="replace")
    match = re.match(r'\s*"""(.*?)"""', text, re.S)
    if not match:
        return ""
    return " ".join(match.group(1).split())[:400]


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    found = scan()
    interesting = ("desktop_census.py", "family_body.py", "find_responsive_control.py",
                   "body_targets_report.py")
    docs = {}
    for name in interesting:
        path = OWN / "probes" / name
        if path.is_file():
            docs[name] = docstring_of(path)

    report = {"schema": "popit.find-freebuff-sender/1",
              "owner_correction": ("send the actual prompt to the freebuff window like your systems "
                                   "orchestration manager folder kit already does"),
              "patterns": found,
              "probe_docstrings": docs,
              "verdict": {
                  "mechanism_named": {name: [row["probe"] for row in rows]
                                      for name, rows in found.items() if rows},
                  "has_window_control": bool(found["window_handle"] or found["keystroke"]
                                             or found["accessibility"]),
                  "has_prompt_sender": bool(found["prompt_send"]),
              }}
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    for name, rows in found.items():
        if not rows:
            continue
        print(f"\n  {name}: {len(rows)} probe(s)")
        for row in rows[:6]:
            print(f"    {row['probe']:34s} {row['hits']:>3} hit(s)  {row['sample']}")
    print(f"\n  probe docstrings:")
    for name, text in docs.items():
        print(f"\n    {name}")
        print(f"      {text[:340]}")
    print(f"\n  has window control: {report['verdict']['has_window_control']}")
    print(f"  has prompt sender:  {report['verdict']['has_prompt_sender']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        ledger = Ledger(OWN)
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/find-freebuff-sender.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="find-freebuff-sender",
                      window=report["verdict"]["has_window_control"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'find-freebuff-sender.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
