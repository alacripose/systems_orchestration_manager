"""Which accessibility actions do the desktop's controls actually expose?

The lane collects only elements whose `actions` include `invoke`, because that is what the driver's
`click` uses for background delivery. Reading the driver's own `tree_markdown` shows that this
excludes a whole class of control:

```
- [0] Button "Start" [id=StartButton actions=[toggle]]
- [1] Button "Search" [id=SearchButton actions=[toggle]]
```

A toggle button is not invokable, so every taskbar control and every checkbox has been invisible to
the body. This counts what is available on each window by action, so the filter can be widened to
match the machine instead of one guessed action name.

    python probes/action_census.py
"""
from __future__ import annotations

import collections
import json
import pathlib
import subprocess

OWN = pathlib.Path(__file__).resolve().parent
DRIVER = r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe"
SCHEMA = "popit.action-census/1"


def driver_tool(name: str, arguments: dict, timeout: int = 90) -> dict:
    done = subprocess.run([DRIVER, "call", name],
                          input=json.dumps(arguments).encode("utf-8"),
                          capture_output=True, timeout=timeout)
    text = (done.stdout or b"").decode("utf-8", errors="replace")
    try:
        outer = json.loads(text or "{}")
    except json.JSONDecodeError:
        return {"refused": "driver-shape"}
    if isinstance(outer, dict) and "structuredContent" in outer:
        return outer.get("structuredContent") or {}
    return outer


def main() -> int:
    rows = []
    totals: collections.Counter = collections.Counter()
    for window in driver_tool("list_windows", {}).get("windows") or []:
        if not window.get("is_on_screen"):
            continue
        pid, window_id = window.get("pid"), window.get("window_id")
        tree = driver_tool("get_window_state", {"pid": pid, "window_id": window_id,
                                                "max_elements": 250, "max_depth": 18})
        elements = tree.get("elements") or []
        counts: collections.Counter = collections.Counter()
        for node in elements:
            for action in node.get("actions") or []:
                counts[str(action)] += 1
                totals[str(action)] += 1
        actionable = sum(1 for node in elements if node.get("actions"))
        rows.append({
            "app": str(window.get("app_name") or "")[:24],
            "title": str(window.get("title") or "")[:30],
            "pid": pid, "elements": len(elements),
            "with_actions": actionable,
            "by_action": dict(sorted(counts.items())),
            # Only invoke is reachable through background delivery today.
            "invoke_only": counts.get("invoke", 0),
            "toggle_but_not_invoke": counts.get("toggle", 0) - counts.get("invoke", 0),
        })

    report = {"schema": SCHEMA, "rows": rows,
              "totals_by_action": dict(sorted(totals.items())),
              "windows": len(rows),
              "conclusion": (
                  f"the desktop uses {len(totals)} distinct accessible actions; the lane only "
                  f"collected `invoke`, so {totals.get('toggle', 0)} toggle controls were invisible "
                  f"even where they are the majority (taskbar, checkboxes)")}
    out = OWN / "action-census.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  {'app':24s} {'elem':>5} {'act':>4} {'invoke':>6} {'toggle':>6} actions")
    for row in rows:
        print(f"  {row['app'][:24]:24s} {row['elements']:>5} {row['with_actions']:>4} "
              f"{row['invoke_only']:>6} {row['by_action'].get('toggle', 0):>6} "
              f"{','.join(row['by_action'])[:34]}")
    print(f"\n  totals: {report['totals_by_action']}")
    print(f"  {report['conclusion']}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
