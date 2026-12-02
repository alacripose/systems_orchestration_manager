"""Send the handoff to Buffy through the desk's own driver, the way this office already does it.

The owner's correction: *"send the actual prompt to the freebuff window like your systems orchestration
manager folder kit already does"*.

`probes/prompt_buffy.py` already does exactly this and has done it before:

    cua.Fleet.submit([{focus}, {type}..., {key ENTER}])   ->  a task id
    cua.Fleet.wait(task_id)                               ->  the receipt
    freebuff.composer.read over 127.0.0.1:5207/mcp        ->  the composer, to verify

`type` posts `WM_CHAR` to the focused window. The composer is read back afterwards, so the submission
is verified rather than assumed — and the check is that the composer went to **zero characters**, which
means the text was taken, not that it was typed.

## What I did wrong, and what this fixes

I wrote `threads.auto_run_prompt` into her SQLite directly instead. That put the text in the store, which
is real, but it is **not the same act**: a mission prompt in a column is a prompt for the next
auto-run, not a line typed into her session now. The owner asked for the window. The window is what this
does.

The SQLite delivery is not undone — the text is in her thread's `auto_run_prompt` either way, and the
backup is beside the database — but the **window** is the delivery, and this is the second half of it.

## What is sent

`projects/family_radio/tickets/BUFFY-MISSION-PROMPT.md`, chunked on line and word boundaries so no
`WM_CHAR` batch exceeds the driver's 480-character margin.

    python probes/send_buffy_prompt.py --dry-run
    python probes/send_buffy_prompt.py
    python probes/send_buffy_prompt.py --no-submit     type it, leave it in the composer
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
sys.path.insert(0, str(POPIT))
if str(OWN) not in sys.path:
    sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
PROMPT_PATH = PROJECT / "tickets" / "BUFFY-MISSION-PROMPT.md"
WINDOW = "Freebuff: The free coding agent"
MCP = "http://127.0.0.1:5207/mcp"
MAX_ACTION_TEXT = 480


def read_composer() -> dict:
    """Read the composer through the desk's MCP surface, as the agent that asked."""
    if str(POPIT) not in sys.path:
        sys.path.insert(0, str(POPIT))
    import urllib.error
    import urllib.request
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                       "params": {"name": "freebuff.composer.read",
                                  "arguments": {"agent": "Lattice",
                                                "task": "verify the mission was submitted"}}
                       }).encode("utf-8")
    request = urllib.request.Request(MCP, data=body,
                                     headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            payload = json.loads(response.read() or b"{}")
    except (OSError, ValueError) as error:
        return {"refused": f"{type(error).__name__}: {error}"[:200]}
    if "error" in payload:
        return {"refused": payload["error"]}
    try:
        return json.loads(payload["result"]["content"][0]["text"])
    except (KeyError, IndexError, ValueError):
        return {"refused": "composer-read-shape"}


def chunks(text: str, size: int = MAX_ACTION_TEXT) -> list[str]:
    """Split on line boundaries, then on words, so a chunk never cuts a word in half."""
    out: list[str] = []
    current = ""
    for line in text.splitlines(keepends=True):
        while len(line) > size:
            cut = line.rfind(" ", 0, size)
            cut = cut if cut > 0 else size
            if current:
                out.append(current)
                current = ""
            out.append(line[:cut])
            line = line[cut:]
        if len(current) + len(line) > size:
            out.append(current)
            current = line
        else:
            current += line
    if current:
        out.append(current)
    return [piece for piece in out if piece]


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--no-submit", action="store_true")
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)

    if not PROMPT_PATH.is_file():
        print(f"  refused: {PROMPT_PATH} is absent; run probes/buffy_mission_prompt.py first")
        return 1
    text = PROMPT_PATH.read_text(encoding="utf-8")

    before = read_composer()
    report: dict = {
        "schema": "popit.send-buffy-prompt/1",
        "owner_instruction": ("send the actual prompt to the freebuff window like your systems "
                              "orchestration manager folder kit already does"),
        "mechanism": "cua.Fleet.submit via F:/Documents/popit-shell (type posts WM_CHAR)",
        "prompt": {"path": PROMPT_PATH.as_posix(), "chars": len(text)},
        "window": WINDOW,
        "before": {"chars": before.get("chars"), "refused": before.get("refused"),
                   "prefix": (before.get("text") or "")[:80]},
    }

    pieces = chunks(text)
    report["chunks"] = {"count": len(pieces), "lengths": [len(piece) for piece in pieces],
                        "max": MAX_ACTION_TEXT}

    print(f"  prompt: {len(text)} chars in {len(pieces)} chunk(s) "
          f"(max {max(len(p) for p in pieces)})")
    print(f"  composer before: {before.get('chars')} chars  {before.get('refused', '')}")

    if args.dry_run:
        report["dry_run"] = True
        report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
        print(f"\n  dry run: nothing typed")
        print(f"  digest: {report['digest']}")
        return 0

    try:
        import cua
    except ImportError as error:
        print(f"  refused: {error} — the popit-shell cua module is not importable")
        report["refused"] = f"{type(error).__name__}: {error}"[:300]
        report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
        return 1

    fleet = cua.Fleet(drivers=4)
    actions: list[dict] = [{"action": "focus"}, {"action": "wait", "ms": 400}]
    for piece in pieces:
        actions.append({"action": "type", "text": piece})
        actions.append({"action": "wait", "ms": 250})
    if not args.no_submit:
        actions.append({"action": "wait", "ms": 500})
        actions.append({"action": "key", "key": "ENTER"})
        actions.append({"action": "wait", "ms": 1200})

    task = fleet.submit(actions, key="lattice-buffy-handoff")
    report["task"] = task.get("id")
    receipt = fleet.wait(task["id"], timeout=60)
    report["fleet_receipt"] = {"status": receipt.get("status"),
                               "refusal": receipt.get("refusal"),
                               "results": receipt.get("results")}
    print(f"  task {report['task']}  status={receipt.get('status')} "
          f"refusal={receipt.get('refusal')}")

    # The composer is the verification: zero characters means the text was taken, not merely typed.
    #
    # **A failed read is not a cleared composer.** The first run reported `composer_cleared: True`
    # because the read raised `URLError` (the desk surface on 5207 is down) and returned
    # `chars: None`, and the check was `chars in (0, None)`. A `None` from a refused connection is
    # the absence of a measurement, not a measurement of zero — the same false pass this session has
    # had to retract three times. The three states are therefore separated.
    time.sleep(2)
    after = read_composer()
    read_failed = "refused" in after or after.get("chars") is None
    report["after"] = {"chars": after.get("chars"), "refused": after.get("refused"),
                       "read_failed": read_failed,
                       "prefix": (after.get("text") or "")[:120]}
    composer_cleared = (not read_failed) and after.get("chars") == 0
    report["submitted"] = composer_cleared and not args.no_submit
    report["verdict"] = {
        "fleet_done": receipt.get("status") == "done",
        "composer_cleared": composer_cleared,
        "composer_read_failed": read_failed,
        "chars_typed": len(text),
        "submitted": report["submitted"],
        "why": (
            "the composer read back as zero characters after ENTER, so the window took the text and "
            "submitted it" if report["submitted"] else
            "the composer could not be read, so submission is UNVERIFIED — the keystrokes were "
            "carried by the driver (fleet status done) but nothing read them back"
            if read_failed else
            f"composer still holds {after.get('chars')} chars, or no ENTER was sent"),
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  composer after:  {after.get('chars')} chars  {after.get('refused', '')}")
    print(f"\n  fleet done:       {report['verdict']['fleet_done']}")
    print(f"  composer cleared: {report['verdict']['composer_cleared']}")
    print(f"  submitted:        {report['submitted']}")
    print(f"  {report['verdict']['why']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/send-buffy-prompt.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="send-buffy-prompt",
                      submitted=report["submitted"],
                      chars=len(text), digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'send-buffy-prompt.json'}")
    return 0 if report["verdict"]["fleet_done"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
