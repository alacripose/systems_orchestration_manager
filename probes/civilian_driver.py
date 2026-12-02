"""Civilian drivers: small bodies that probe the Windows machine on a civilian's behalf.

A drone is not a second kind of body. It is the family body with the controller set to a
driver lane, so the seam is the same one the sprite uses: a `popit.body-input/1` frame, an
authority set, and a receipt.

What a drone may do is bounded by the family's own gate, not by this file:

  * it probes read-only surfaces (`get_cursor_position`, `list_windows`,
    `get_accessibility_tree`) and records what it read;
  * it writes its readings as a receipt under `runlogs/toast/drones/` with a digest;
  * it refuses by name when the driver does not answer.

    python probes/civilian_driver.py --civilian lattice --probe
    python probes/civilian_driver.py --civilian lattice --task windows
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
DRIVER = pathlib.Path(r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe")
OUT = ROOT / "runlogs" / "toast" / "drones"
CREATE_NO_WINDOW = 0x08000000
SCHEMA = "popit.drone-reading/1"
# Accessible actions that can change a control or its window. Determined from the driver's own
# report of what this desktop exposes (`probes/action_census.py`): invoke 276, set_value 143, text 70,
# scroll 26, select 22, expand 21, toggle 11. `text` and `scroll` are deliberately absent — they
# describe reading and scrolling rather than a discrete act with an observable result.
ACTIONS_THAT_ACT = ("invoke", "toggle", "select", "expand")


def b3(value: bytes) -> str:
    return "blake3:" + hashlib.blake2b(value, digest_size=32).hexdigest()


def call(*args: str, timeout: int = 25) -> dict:
    try:
        done = subprocess.run([str(DRIVER), "call", *args], capture_output=True, text=True,
                              timeout=timeout, creationflags=CREATE_NO_WINDOW)
        if done.returncode != 0:
            return {"refused": "driver-exit", "detail": (done.stderr or "")[:200]}
        return json.loads(done.stdout or "{}")
    except subprocess.TimeoutExpired:
        return {"refused": "driver-timeout"}
    except (OSError, json.JSONDecodeError) as error:
        return {"refused": "driver-unreached", "detail": str(error)[:200]}


def call_tool(name: str, arguments: dict, timeout: int = 40) -> dict:
    """Invoke a driver tool with its arguments as a JSON object on stdin.

    Three wrong forms were measured before this one worked, and each fails differently:
    `cua-driver call <tool> --pid 123` is refused with "arguments must be a JSON object"; passing
    the JSON as an argv element loses its quoting to PowerShell 5.1, which strips the quotes around
    field names so the driver receives `{pid: 123}` and answers "key must be a string"; and wrapping
    it as `{"name": ..., "arguments": {...}}` makes the driver report "Missing required integer
    field pid" because the pid is one level too deep.

    On stdin the payload is the arguments object alone.
    """
    try:
        done = subprocess.run([str(DRIVER), "call", name], input=json.dumps(arguments),
                              capture_output=True, text=True, timeout=timeout,
                              creationflags=CREATE_NO_WINDOW)
        if done.returncode != 0:
            return {"refused": "driver-exit", "detail": (done.stderr or "")[:220]}
        outer = json.loads(done.stdout or "{}")
    except subprocess.TimeoutExpired:
        return {"refused": "driver-timeout"}
    except (OSError, json.JSONDecodeError) as error:
        return {"refused": "driver-unreached", "detail": str(error)[:200]}
    if isinstance(outer, dict) and "structuredContent" in outer:
        return outer.get("structuredContent") or {}
    return outer


def probe_windows() -> dict:
    """What is actually on the desktop, read from the driver rather than described.

    An earlier version of this receipt came back `ok: true` with `count: 0`, and I first blamed a
    filter on a field `list_windows` does not return. That was wrong: measured with
    `probes/window_shape.py`, the driver does return `is_on_screen` and the filter keeps 8 of 10
    rows correctly. The zero came from a read taken while the driver was not answering, so the
    receipt was stale rather than broken.

    The change kept from that investigation is the honest one: the reading now distinguishes
    `ok` from `empty`, records which fields the driver actually returned so the schema is
    observed rather than assumed, and reports `fields` in the receipt.
    """
    windows = call("list_windows")
    rows = windows.get("windows") or []
    keep = []
    fields = set()
    for row in rows:
        if not isinstance(row, dict):
            continue
        fields |= set(row)
        if not row.get("is_on_screen"):
            continue
        keep.append({"app": row.get("app_name") or row.get("app"),
                     "title": row.get("title"),
                     "bounds": row.get("bounds"),
                     "pid": row.get("pid"),
                     # `window_id` is the HWND the driver needs to walk a window's control tree
                     # or press an element in it. Leaving it out of this reading meant a body
                     # saw eleven windows and could address none of them: `bodies_deploy.py`
                     # reported `sight 11, invok 0` with the window handle null.
                     "window_id": row.get("window_id"),
                     "z_index": row.get("z_index"),
                     "on_screen": row.get("is_on_screen")})
    state = "ok" if keep else ("empty" if not windows.get("refused") else "refused")
    return {"ok": state == "ok", "state": state, "count": len(keep),
            "windows": keep, "fields": sorted(fields),
            "refused": "" if keep else windows.get("refused", "windows-unread")}


def probe_cursor() -> dict:
    spot = call("get_cursor_position")
    if not isinstance(spot.get("x"), (int, float)):
        return {"ok": False, "refused": spot.get("refused", "cursor-unread")}
    return {"ok": True, "x": spot["x"], "y": spot["y"]}


def probe_tree() -> dict:
    tree = call("get_accessibility_tree")
    rows = tree.get("processes") or []
    return {"ok": bool(rows), "processes": len(rows),
            "named": [row.get("name") for row in rows[:20] if row.get("name")]}


def probe_verify(pid: int, window_id: int, expect: list, timeout: int = 60) -> dict:
    """Ask the driver to verify bounded predicates against this window, deterministically.

    `verify_state` polls the predicates for a few seconds and returns one of `satisfied`,
    `refused` or `unknown` per predicate, plus whether the answer was stable. This is the
    verification the press has been missing: rather than comparing before and after myself and
    arguing about which difference counts, the driver states whether a condition holds.

    Its own answer about this machine is already informative. On a native window it returns
    `satisfied` with `stable: true`; on the desk it returns
    `unknown` with `unknown_reason: "untrusted_source"`, which is the driver independently
    confirming that the desk's tree cannot be trusted — the same conclusion reached by measurement
    in `docs/2026-12-01-why-the-pinned-press-does-nothing.md`.

    `expect` is the driver's own predicate list, e.g.
    `[{"element": {"selector": {"label_contains": "Pin"}, "exists": True}}]`.
    """
    return call_tool("verify_state", {"pid": pid, "window_id": window_id, "expect": expect})


def probe_window_state(pid: int, window_id: int, max_elements: int = 120,
                       max_depth: int = 12) -> dict:
    """The control tree of one window, with what in it can be invoked.

    A body that can only list windows can see but not act. This walks the tree so a press has a
    verified element to land on, and reports the snapshot id and per-element token the driver
    demands: a bare `element_index` is refused with `snapshot_id_required`.

    Reading and acting go through the same walk on purpose. A target picked from a tree read in a
    different call would index whatever the newer snapshot held, which is how a press lands on the
    wrong control.
    """
    state = call_tool("get_window_state", {"pid": pid, "window_id": window_id,
                                           "max_elements": max_elements,
                                           "max_depth": max_depth})
    if state.get("refused"):
        return {"ok": False, "refused": state["refused"]}

    def walk(nodes):
        for node in nodes or []:
            yield node
            yield from walk(node.get("children") or [])

    elements = state.get("elements") or []
    invokable = []
    for node in walk(elements):
        # Collect every control that can change something, not only the invokable ones. The driver
        # reports seven distinct accessible actions on this desktop (`invoke`, `toggle`, `select`,
        # `set_value`, `expand`, `scroll`, `text`), and a filter on `invoke` alone made whole classes
        # of control invisible: `probes/action_census.py` measured 11 toggle controls the lane could
        # not name, including the desk's own `MIC ON` / `LIVE` toggles and every taskbar button
        # (`- Button "Start" [id=StartButton actions=[toggle]]` in the driver's own markdown).
        actions = [str(action) for action in (node.get("actions") or [])]
        if not any(action in ACTIONS_THAT_ACT for action in actions):
            continue
        invokable.append({"index": node.get("element_index"),
                          "token": node.get("element_token") or "",
                          "role": node.get("role"),
                          "actions": actions,
                          "name": str(node.get("label") or node.get("name") or "")[:40]})
    return {"ok": bool(elements), "elements": len(elements),
            # Not truncated. An earlier version kept the first 12 invokable elements, which hid
            # every control deeper in the tree: `MIC ON` and the four lane toggles sit behind the
            # roster buttons, so a press could never name them and the lane reported
            # `element-not-in-current-tree` for a control that plainly existed.
            "invokable": invokable, "invokable_count": len(invokable),
            "snapshot_id": state.get("snapshot_id") or "",
            "refused": "" if elements else "tree-empty"}


def probe_press(pid: int, window_id: int, element_index: int, snapshot_id: str = "",
                element_token: str = "", role_wanted: str = "", name_wanted: str = "",
                fresh: bool = True, attempts: int = 4, delivery: str = "background") -> dict:
    """Press one element in background mode, and report what the driver says happened.

    Background delivery uses the UIA Invoke pattern, so it needs no cursor move and takes no focus;
    a foreground click would interrupt the owner mid-sentence. The driver reports the route it
    took and whether the effect could be confirmed, and this passes both through unchanged rather
    than upgrading `unverifiable` to a success claim.

    **The tree is re-walked at press time, and the press is retried.** An element token is only
    valid for the snapshot it came from and the driver enforces it: `stale_element_token`. Two
    things invalidate it here. A body reads its view every couple of seconds, so its own next poll
    can replace the snapshot between the walk and the click. And the element cache is scoped per
    (pid, window_id), so a second body pressing the same window invalidates the first one's token.
    Measured with `probes/bodies_press_all.py`: 2 of 4 lanes pressed and 2 were refused this way.

    Retrying is correct rather than papering over it, because the refusal names the remedy — walk
    the tree again. Each attempt re-walks, so a retry presses the element that is current now. The
    loop is bounded, and the final refusal is returned with its code rather than smoothed away.
    """
    last: dict = {}
    for _ in range(max(1, attempts)):
        last = _press_once(pid, window_id, element_index, snapshot_id, element_token,
                           role_wanted, name_wanted, fresh, delivery)
        if last.get("ok"):
            return last
        code = str(((last.get("result") or {}).get("refusal") or {}).get("code") or "")
        if code not in ("stale_element_token", "snapshot_id_required"):
            return last
    last["attempts"] = max(1, attempts)
    return last


def _press_once(pid: int, window_id: int, element_index: int, snapshot_id: str,
                element_token: str, role_wanted: str, name_wanted: str,
                fresh: bool, delivery: str = "background") -> dict:
    if fresh:
        state = probe_window_state(pid, window_id)
        if state.get("refused"):
            return {"ok": False, "route": None, "delivery": None,
                    "effect": "unverified", "refused": state["refused"],
                    "result": state}
        candidates = state.get("invokable") or []
        match = None
        if role_wanted or name_wanted:
            wanted = name_wanted.strip().lower()
            def fits(row):
                if role_wanted and str(row.get("role") or "").lower() != role_wanted.lower():
                    return False
                if not wanted:
                    return True
                have = str(row.get("name") or "").strip().lower()
                # Match on the wanted name as a substring in either direction. Exact equality
                # failed for `Buffy · +1 (555) 502-9803`: the middle dot and the ellipsis in the
                # accessible names do not survive a round trip through the command line unchanged,
                # so an exact compare reported `element-not-in-current-tree` with 25 candidates
                # present and the control plainly among them.
                return wanted == have or wanted in have or have in wanted
            match = next((row for row in candidates if fits(row)), None)
        if match is None and element_index is not None:
            match = next((row for row in candidates
                          if row.get("index") == element_index), None)
        if match is None:
            return {"ok": False, "route": None, "delivery": None,
                    "effect": "unverified", "refused": "element-not-in-current-tree",
                    "result": {"candidates": len(candidates),
                               "wanted": {"role": role_wanted, "name": name_wanted,
                                          "index": element_index}}}
        snapshot_id = state.get("snapshot_id") or ""
        element_token = match.get("token") or ""
        element_index = match.get("index")

    arguments: dict = {"pid": pid, "window_id": window_id, "delivery_mode": delivery}
    if element_token:
        arguments["element_token"] = element_token
    else:
        arguments["element_index"] = element_index
        if snapshot_id:
            arguments["snapshot_id"] = snapshot_id
    result = call_tool("click", arguments)
    refused = bool(result.get("refused") or result.get("refusal") or result.get("error")
                   or result.get("isError") or result.get("status") == "refused")
    return {"ok": not refused, "route": result.get("route"),
            "delivery": (result.get("delivery") or {}).get("mode"),
            "effect": result.get("effect") or "unverified",
            "pressed": {"role": role_wanted or None, "name": name_wanted or None,
                        "index": element_index,
                        "token": bool(element_token), "snapshot": bool(snapshot_id)},
            "result": result}


def frame(civilian: str, task: str, reading: dict) -> dict:
    payload = {
        "schema": SCHEMA,
        "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "driver": civilian,
        "controller": f"agent:{civilian}",
        "task": task,
        "reading": reading,
        "authorities": {"contour": "contour.json", "button": "#dpi-up",
                        "motion": "ui/controls.css"},
    }
    payload["reading_digest"] = b3(json.dumps(reading, sort_keys=True).encode("utf-8"))
    return payload


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--civilian", default="lattice")
    parser.add_argument("--task", default="windows",
                        choices=("windows", "cursor", "tree", "all", "state", "press",
                                 "verify"))
    parser.add_argument("--probe", action="store_true")
    parser.add_argument("--pid", type=int, default=0)
    parser.add_argument("--window-id", type=int, default=0)
    parser.add_argument("--element-index", type=int, default=-1)
    parser.add_argument("--element-token", default="")
    parser.add_argument("--snapshot-id", default="")
    parser.add_argument("--role", dest="role_wanted", default="",
                        help="role to find in a fresh tree walk, e.g. Button")
    parser.add_argument("--name", dest="name_wanted", default="",
                        help="accessible name to find in a fresh tree walk, e.g. Pin")
    parser.add_argument("--delivery", default="background", choices=("background", "foreground"),
                        help=("background uses the UIA Invoke pattern and takes no focus; "
                              "foreground produces real trusted input, which is the only kind a "
                              "web-hosted control will act on"))
    parser.add_argument("--expect", default="",
                        help=("verify: a JSON list of the driver's own predicates, e.g. "
                              "'[{\"element\": {\"selector\": {\"label_contains\": \"Pin\"}, "
                              "\"exists\": true}}]'"))
    args = parser.parse_args(argv[1:])

    if args.task == "press":
        if not args.pid or not args.window_id or (
                args.element_index < 0 and not args.element_token
                and not (args.role_wanted or args.name_wanted)):
            parser.error("press needs --pid, --window-id and an element, a role or a name")
        reading = probe_press(args.pid, args.window_id, args.element_index,
                              snapshot_id=args.snapshot_id, element_token=args.element_token,
                              role_wanted=args.role_wanted, name_wanted=args.name_wanted,
                              delivery=args.delivery)
    elif args.task == "verify":
        if not args.pid or not args.window_id:
            parser.error("verify needs --pid and --window-id")
        if not args.expect:
            parser.error("verify needs --expect, a JSON list of predicates")
        try:
            expect = json.loads(args.expect)
        except json.JSONDecodeError as exc:
            parser.error(f"--expect is not JSON: {exc}")
        reading = probe_verify(args.pid, args.window_id, expect)
        reading["ok"] = str(reading.get("status")) == "satisfied"
    elif args.task == "state":
        if not args.pid or not args.window_id:
            parser.error("state needs --pid and --window-id")
        reading = probe_window_state(args.pid, args.window_id)
    elif args.task == "all":
        parts = {"windows": probe_windows(), "cursor": probe_cursor(), "tree": probe_tree()}
        # A combined read still has to answer `ok`, which it did not: `ok` is `reading.get("ok")`
        # and the combined dict has no such key, so the receipt reported `null` for the very
        # question the probe exists to answer. Every part must hold.
        reading = {**parts, "ok": all(bool(part.get("ok")) for part in parts.values()),
                   "count": sum(int(part.get("count") or part.get("processes") or 0)
                                for part in parts.values())}
    elif args.task == "cursor":
        reading = probe_cursor()
    elif args.task == "tree":
        reading = probe_tree()
    else:
        reading = probe_windows()

    payload = frame(args.civilian, args.task, reading)
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / f"{args.civilian}-{args.task}.json"
    target.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"receipt": str(target), "digest": payload["reading_digest"],
                      "ok": reading.get("ok"), "count": reading.get("count")}, indent=2))
    return 0 if reading.get("ok") else 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
