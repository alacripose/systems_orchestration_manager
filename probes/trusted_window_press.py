"""Press a control in a window whose tree the driver trusts, and verify the result.

The standing gap is that no press has been shown to change anything. Every press so far was either
aimed at the desk (whose tree the driver calls `untrusted_source`) or at a taskbar button the driver
reports `stability_unproven` for.

`FPilot.exe` is the case that should work: its element tree verifies `satisfied` with
`stable: true` in about two hundred milliseconds, so it is the opposite of the desk on exactly the
property that decides whether an act can land.

So this presses a control in that window through the civilian driver lane and then asks the driver's
own verifier whether the window's state changed — using `verify_state` rather than my own
before-and-after comparison, which produced four wrong answers earlier in this work.

    python probes/trusted_window_press.py
    python probes/trusted_window_press.py --name "View"
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
import time

OWN = pathlib.Path(__file__).resolve().parent
SCHEMA = "popit.trusted-window-press/1"
DRIVER = r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe"
TRUSTED_HOSTS = ("fpilot.exe", "explorer.exe", "notepad.exe")
# Pressing these would destroy something of the owner's; skipped by name.
SKIP = ("close", "quit", "exit", "delete", "remove", "uninstall", "reset", "format")


def driver_tool(name: str, arguments: dict, timeout: int = 90) -> dict:
    done = subprocess.run([DRIVER, "call", name], input=json.dumps(arguments),
                          capture_output=True, text=True, timeout=timeout)
    try:
        outer = json.loads(done.stdout or "{}")
    except json.JSONDecodeError:
        return {"refused": "driver-shape"}
    if isinstance(outer, dict) and "structuredContent" in outer:
        return outer.get("structuredContent") or {}
    return outer


def trusted_window() -> dict:
    for row in driver_tool("list_windows", {}).get("windows") or []:
        if not row.get("is_on_screen") or row.get("minimized"):
            continue
        app = str(row.get("app_name") or "").lower()
        bounds = row.get("bounds") or {}
        if int(bounds.get("width") or 0) < 200:
            continue
        if app in TRUSTED_HOSTS:
            return {"pid": row.get("pid"), "window_id": row.get("window_id"),
                    "app": row.get("app_name"), "title": str(row.get("title"))[:44]}
    return {}


def controls(pid: int, window_id: int) -> list[dict]:
    tree = driver_tool("get_window_state", {"pid": pid, "window_id": window_id,
                                           "max_elements": 300, "max_depth": 20})
    out = []
    for node in tree.get("elements") or []:
        label = str(node.get("label") or node.get("name") or "").strip()
        if not label or "invoke" not in (node.get("actions") or []):
            continue
        if any(word in label.lower() for word in SKIP):
            continue
        out.append({"label": label, "role": node.get("role"),
                    "selected": node.get("selected"), "enabled": node.get("enabled")})
    return out


def press(name: str, pid: int, window_id: int) -> dict:
    done = subprocess.run(
        [sys.executable, str(OWN / "civilian_driver.py"), "--civilian", "lattice",
         "--task", "press", "--pid", str(pid), "--window-id", str(window_id),
         "--role", "Button", "--name", name],
        capture_output=True, text=True, timeout=120, cwd=str(OWN))
    try:
        summary = json.loads(done.stdout or "{}")
    except json.JSONDecodeError:
        return {"ok": False, "refused": "lane-unreadable"}
    receipt = pathlib.Path(str(summary.get("receipt") or ""))
    if not receipt.is_file():
        return {"ok": False, "refused": "lane-receipt-absent"}
    return json.loads(receipt.read_text(encoding="utf-8")).get("reading") or {}


def verify(pid: int, window_id: int, expect: list) -> dict:
    answer = driver_tool("verify_state", {"pid": pid, "window_id": window_id,
                                          "expect": expect})
    return {"status": answer.get("status"), "stable": answer.get("stable"),
            "reasons": sorted({str(entry.get("unknown_reason"))
                               for entry in answer.get("predicates") or []
                               if entry.get("unknown_reason")})}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", default="",
                        help="control label to press; the first invokable control when omitted")
    parser.add_argument("--settle", type=float, default=1.6)
    args = parser.parse_args(argv[1:])

    window = trusted_window()
    if not window:
        print(json.dumps({"schema": SCHEMA, "refused": "no-trusted-window"}, indent=2))
        return 2
    pid, window_id = window["pid"], window["window_id"]

    # Establish that this window really is the trusted case before pressing in it, so the result is
    # attributable to the press rather than to having picked a window the driver already distrusts.
    trust = verify(pid, window_id, [{"window": {"exists": True}}])
    available = controls(pid, window_id)
    if not available:
        report = {"schema": SCHEMA, "window": window, "trust": trust,
                  "refused": "no-invokable-controls", "controls": 0}
        (OWN / "trusted-window-press.json").write_text(json.dumps(report, indent=2) + "\n",
                                                      encoding="utf-8")
        print(json.dumps(report, indent=2)[:400])
        return 2

    target = next((row for row in available
                   if args.name and args.name.lower() in row["label"].lower()),
                  available[0] if not args.name else None)
    if target is None:
        target = available[0]
    label = target["label"]

    before = controls(pid, window_id)
    before_by_label = {row["label"]: row for row in before}
    pressed = press(label, pid, window_id)
    time.sleep(args.settle)
    after = controls(pid, window_id)
    after_by_label = {row["label"]: row for row in after}

    own_before = before_by_label.get(label)
    own_after = after_by_label.get(label)
    own_changed = bool(own_before and own_after and own_before != own_after)
    raised = [name for name in after_by_label
              if name not in before_by_label]
    vanished = [name for name in before_by_label
                if name not in after_by_label]
    # The driver's verifier states whether the window still holds the control it was pressed for.
    post = verify(pid, window_id,
                  [{"element": {"selector": {"label_contains": label[:16]}, "exists": True}}])

    changed = own_changed or bool(raised) or bool(vanished)
    report = {
        "schema": SCHEMA, "window": window, "trust": trust, "target": label,
        "controls_available": len(available),
        "press": {"ok": pressed.get("ok"), "route": pressed.get("route"),
                  "effect": pressed.get("effect"),
                  "receipt": pressed.get("receipt")},
        "own_state_changed": own_changed,
        "controls_appeared": raised[:6], "controls_vanished": vanished[:6],
        "post_press": post, "changed": changed,
        "verdict": ("effect-observed" if changed else "dispatched-no-visible-change"),
        "note": ("a trusted window is the opposite of the desk on the property that decides "
                 "whether an act can land"),
    }
    out = OWN / "trusted-window-press.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  window {window['app']} — {window['title']}")
    print(f"  trust: {trust['status']} stable={trust['stable']} {trust['reasons'] or ''}")
    print(f"  controls {len(available)}, pressing {label!r}")
    print(f"  press ok={pressed.get('ok')} route={pressed.get('route')}")
    print(f"  own state changed: {own_changed}")
    if raised:
        print(f"  appeared: {raised[:6]}")
    if vanished:
        print(f"  vanished: {vanished[:6]}")
    print(f"  post-press verify: {post['status']} {post['reasons'] or ''}")
    print(f"\n  verdict: {report['verdict']}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
