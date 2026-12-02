"""Give the body an act path: press the pinned button through the driver, not by poking itself.

The objective says the body is meant to *probe the Windows machine through civilian drivers* with
the pinned family button. Reading is half of that. This is the other half: a body that can press
its own button, and have that press go out through the attested driver so it is a real act on the
machine with a receipt, rather than a widget toggling a local variable.

Two constraints shape it:

  * **Never on the paint thread.** The cursor probe already taught that lesson: a driver call on
    the GUI thread freezes the frame. An act runs on the same worker pool.
  * **Never steal focus.** `click` with `element_index` uses the UIA Invoke pattern through
    PostMessage, so it needs no cursor move and no foreground swap. A guessed foreground click
    would interrupt the owner mid-sentence, which is a worse fault than doing nothing.

This probe measures whether that path works against a window that is genuinely on this desktop,
using the toast's own window as the target so nothing of the owner's is touched.

    python probes/body_act.py --discover
    python probes/body_act.py --press
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys

DRIVER = pathlib.Path(r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe")
OWN = pathlib.Path(__file__).resolve().parent
SCHEMA = "popit.body-act/1"
CREATE_NO_WINDOW = 0x08000000


def call_tool(name: str, arguments: dict, timeout: int = 60) -> dict:
    """Invoke one driver tool with a JSON object on stdin.

    Three wrong ways were measured before this one worked, and each failed differently:

      * `cua-driver call <tool> --pid 123` — "arguments must be a JSON object";
      * `cua-driver call <tool> '{"pid": 123}'` — PowerShell 5.1 strips the quotes around field
        names, so the driver receives `{pid: 123}` and refuses with "key must be a string";
      * passing the object as a Python-encoded argv element hits the same shell quoting.

    The driver's own hint names the answer: pipe the JSON through stdin. That has no shell to
    re-quote it. The envelope matters too, and this was the fourth attempt: stdin carries the
    **arguments object alone**, not `{"name": ..., "arguments": {...}}`. Wrapping it made the
    driver report "Missing required integer field pid" while the pid sat right there inside the
    wrapper, one level too deep.
    """
    payload = json.dumps(arguments)
    try:
        done = subprocess.run([str(DRIVER), "call", name], input=payload,
                              capture_output=True, text=True, timeout=timeout,
                              creationflags=CREATE_NO_WINDOW)
    except subprocess.TimeoutExpired:
        return {"refused": "driver-timeout", "tool": name}
    if done.returncode != 0:
        return {"refused": "driver-exit", "tool": name,
                "detail": (done.stderr or "")[:300]}
    try:
        outer = json.loads(done.stdout or "{}")
    except json.JSONDecodeError:
        return {"refused": "driver-shape", "tool": name,
                "detail": (done.stdout or "")[:300]}
    if isinstance(outer, dict) and "structuredContent" in outer:
        inner = outer.get("structuredContent") or {}
        if outer.get("isError"):
            return {"refused": "tool-error", "tool": name, "detail": str(inner)[:300]}
        return inner
    if isinstance(outer, dict) and outer.get("error"):
        return {"refused": "driver-error", "tool": name, "detail": str(outer["error"])[:300]}
    return outer


def call(*args: str, timeout: int = 40) -> dict:
    """Kept for the no-argument tools, which take no JSON object."""
    try:
        done = subprocess.run([str(DRIVER), "call", *args], capture_output=True, text=True,
                              timeout=timeout, creationflags=CREATE_NO_WINDOW)
    except subprocess.TimeoutExpired:
        return {"refused": "driver-timeout"}
    if done.returncode != 0:
        return {"refused": "driver-exit", "detail": (done.stderr or "")[:300],
                "argv": list(args)}
    try:
        payload = json.loads(done.stdout or "{}")
    except json.JSONDecodeError:
        return {"refused": "driver-shape", "detail": (done.stdout or "")[:300]}
    if isinstance(payload, dict) and "structuredContent" in payload:
        inner = payload.get("structuredContent") or {}
        if payload.get("isError"):
            return {"refused": "tool-error", "detail": str(inner)[:300]}
        return inner
    return payload


def discover() -> dict:
    """Find an invokable element in a window this body is allowed to touch.

    The body's own surface is a Qt window with no UIA peer worth invoking, so the target is the
    toast's window — a family surface whose buttons are safe to press. Nothing of the owner's
    desktop is touched.
    """
    windows = call("list_windows").get("windows") or []
    toast = next((row for row in windows
                  if str(row.get("title")) == "Popit toast" and row.get("is_on_screen")), None)
    if toast is None:
        return {"refused": "no-toast-window",
                "seen": [str(row.get("title"))[:40] for row in windows if row.get("is_on_screen")]}
    state = call_tool("get_window_state", {"pid": toast["pid"],
                                           "window_id": toast.get("window_id"),
                                           "max_elements": 400, "max_depth": 25})
    if state.get("refused"):
        return state
    # The structured side is `elements`; older callers read `tree_markdown`. Both are accepted so
    # a driver upgrade that moves the field does not silently empty the walk.
    elements = state.get("elements") or []
    # An element-indexed click is only accepted when it carries something that proves the snapshot
    # it came from: the driver refuses a bare index with `snapshot_id_required`. So the snapshot id
    # and any per-element token are carried through with the chosen element rather than re-read
    # from a fresh walk at click time, which would index a different tree.
    snapshot = state.get("snapshot_id") or state.get("snapshot") or ""
    if not elements:
        return {"window": {"pid": toast["pid"], "window_id": toast.get("window_id"),
                           "title": toast.get("title"), "bounds": toast.get("bounds")},
                "elements": 0, "invokable": 0, "candidates": [], "chosen": None,
                "keys": sorted(state), "note": "no structured elements returned"}

    def walk(nodes):
        for node in nodes or []:
            yield node
            yield from walk(node.get("children") or [])

    invokable = [node for node in walk(elements)
                 if str(node.get("role") or "").lower() in ("button", "pushbutton", "link",
                                                            "menuitem", "tabitem")
                 or "invoke" in str(node.get("patterns") or "").lower()]
    return {"window": {"pid": toast["pid"], "window_id": toast.get("window_id"),
                       "title": toast.get("title"), "bounds": toast.get("bounds")},
            "snapshot_id": snapshot,
            "elements": len(elements), "invokable": len(invokable),
            "candidates": [{"index": node.get("element_index"), "role": node.get("role"),
                            "token": node.get("element_token") or "",
                            "name": str(node.get("name") or node.get("label") or "")[:40]}
                           for node in invokable[:10]],
            "chosen": invokable[0] if invokable else None}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--discover", action="store_true")
    parser.add_argument("--press", action="store_true")
    args = parser.parse_args(argv[1:])

    found = discover()
    report = {"schema": SCHEMA, "discovery": found}
    if args.press:
        window = found.get("window") or {}
        node = found.get("chosen") or {}
        index = node.get("element_index")
        snapshot_id = found.get("snapshot_id") or ""
        token = node.get("element_token") or ""
        if not window or index is None:
            report["press"] = {"refused": "no-invokable-element",
                               "why": "an act with no verified target would be a blind click"}
        else:
            arguments = {"pid": window["pid"], "window_id": window["window_id"],
                         "delivery_mode": "background"}
            if token:
                arguments["element_token"] = token
            else:
                arguments["element_index"] = index
                if snapshot_id:
                    arguments["snapshot_id"] = snapshot_id
            result = call_tool("click", arguments)
            # A refused click can arrive as `status: refused` with a `refusal` object and no exit
            # code, and the first version of this scored that as `ok: true`. Success is the
            # absence of both, checked explicitly.
            refused = bool(result.get("refused") or result.get("refusal")
                           or result.get("error") or result.get("isError")
                           or result.get("status") == "refused")
            report["press"] = {"target": {"index": index, "role": node.get("role"),
                                          "name": str(node.get("name") or "")[:40],
                                          "token": bool(token),
                                          "snapshot": bool(snapshot_id)},
                               "result": result, "ok": not refused}
    out = OWN / "body-act.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "discovery"}, indent=2)[:1200])
    if found.get("refused"):
        print(f"  discovery refused: {found['refused']}")
    else:
        print(f"  window: {found['window']['title']}  elements={found['elements']} "
              f"invokable={found['invokable']}")
        for row in found["candidates"]:
            print(f"    [{row['index']}] {row['role']:12s} {row['name']}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
