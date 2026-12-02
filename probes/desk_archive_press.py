"""Press a desk control whose effect lands in the family's own record, not in a UI field.

Every web-hosted control so far reports `pressed: true` and shows no state change, through both the
accessibility route and the `global_input` route. That leaves two readings and they are different:

  * the desk is inert to every input route; or
  * the input works and these particular controls do not expose their result in `selected`.

A UI field cannot tell those apart. The family's own record can. The desk writes what happens to it
into `runlogs/toast/archive.jsonl`, and a call button writes a row into `runlogs/toast/calls.json`.
So this presses a roster call control through the `global_input` route and reads the archive before
and after:

  * a new archive row naming the act means the click reached the page and ran its handler;
  * no new row means the press did not reach the page.

That is evidence from the product's own ledger rather than from a widget field.

    python probes/desk_archive_press.py --name "BUFFY"
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
DRIVER = r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe"
SCHEMA = "popit.desk-archive-press/1"
ARCHIVE = ROOT / "runlogs" / "toast" / "archive.jsonl"


def driver_tool(name: str, arguments: dict, timeout: int = 60) -> dict:
    done = subprocess.run([DRIVER, "call", name], input=json.dumps(arguments),
                          capture_output=True, text=True, timeout=timeout)
    try:
        outer = json.loads(done.stdout or "{}")
    except json.JSONDecodeError:
        return {"refused": "driver-shape"}
    if isinstance(outer, dict) and "structuredContent" in outer:
        return outer.get("structuredContent") or {}
    return outer


def archive_tail(count: int = 6) -> list[dict]:
    if not ARCHIVE.is_file():
        return []
    rows = []
    for line in ARCHIVE.read_text(encoding="utf-8", errors="replace").splitlines()[-count:]:
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return rows


def press(name: str, pid: int, window_id: int, delivery: str) -> dict:
    done = subprocess.run(
        [sys.executable, str(OWN / "civilian_driver.py"), "--civilian", "lattice",
         "--task", "press", "--pid", str(pid), "--window-id", str(window_id),
         "--role", "Button", "--name", name, "--delivery", delivery],
        capture_output=True, text=True, timeout=120, cwd=str(OWN))
    try:
        summary = json.loads(done.stdout or "{}")
    except json.JSONDecodeError:
        return {"ok": False}
    receipt = pathlib.Path(str(summary.get("receipt") or ""))
    if not receipt.is_file():
        return {"ok": False}
    return json.loads(receipt.read_text(encoding="utf-8")).get("reading") or {}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", default="BUFFY")
    parser.add_argument("--delivery", default="foreground",
                        choices=("background", "foreground"),
                        help=("background is the UIA Invoke pattern; foreground sends real "
                              "trusted input, which is the only kind a web control may act on"))
    parser.add_argument("--settle", type=float, default=2.2)
    args = parser.parse_args(argv[1:])

    payload = driver_tool("list_windows", {})
    desk = next((row for row in payload.get("windows") or []
                 if "popit" in str(row.get("title") or "").lower()), None)
    if desk is None:
        print(json.dumps({"schema": SCHEMA, "refused": "desk-window-not-found"}, indent=2))
        return 2
    pid, window_id = desk.get("pid"), desk.get("window_id")

    before = archive_tail(8)
    before_ids = {str(row.get("id")) for row in before}
    original = driver_tool("get_cursor_position", {})

    pressed = press(args.name, pid, window_id, args.delivery)
    time.sleep(args.settle)
    after = archive_tail(8)
    new_rows = [row for row in after if str(row.get("id")) not in before_ids]

    if original.get("x") is not None:
        driver_tool("move_cursor", {"x": original["x"], "y": original["y"]})

    report = {
        "schema": SCHEMA, "control": args.name, "delivery": args.delivery,
        "window": {"pid": pid, "window_id": window_id},
        "press": {"ok": pressed.get("ok"), "route": pressed.get("route"),
                  "effect": pressed.get("effect")},
        "archive_rows_before": len(before), "new_archive_rows": len(new_rows),
        "new_rows": [{"id": row.get("id"), "kind": row.get("kind"),
                      "text": str(row.get("text") or "")[:80]} for row in new_rows],
        "reached_the_page": bool(new_rows),
        "conclusion": (
            "the press reached the page: the desk wrote a new archive row for it" if new_rows else
            "the press wrote no archive row, so it did not reach the page's handler"),
    }
    out = OWN / "desk-archive-press.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  control {args.name} via {args.delivery}: "
          f"pressed={report['press']['ok']} route={report['press']['route']}")
    print(f"  archive rows before {len(before)}, new {len(new_rows)}")
    for row in report["new_rows"]:
        print(f"    {row['id']} | {row['kind']} | {row['text']}")
    print(f"\n  reached_the_page={report['reached_the_page']}")
    print(f"  {report['conclusion']}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
