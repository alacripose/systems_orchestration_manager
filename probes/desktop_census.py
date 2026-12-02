"""Census the desktop: which windows have controls, which are native, and what that leaves.

Every attempt to find a responsive control has been one window at a time, and each attempt failed for
a reason that was about the window rather than the control. This asks the question once, for the whole
desktop, and records the answer:

  * every on-screen window with its app, size, control count and invokable count;
  * whether its host is a native widget surface or a web view;
  * whether the driver's verifier answers `satisfied` (trusted tree) or `unknown` (untrusted);
  * and therefore which windows could hold a control an accessibility invoke can drive.

That last column is the one that decides whether the body can ever act on this machine, and it is a
fact about the desktop rather than about my probes.

    python probes/desktop_census.py
"""
from __future__ import annotations

import json
import pathlib
import subprocess

OWN = pathlib.Path(__file__).resolve().parent
SCHEMA = "popit.desktop-census/1"
DRIVER = r"C:/Users/ala/AppData/Local/Programs/Cua/cua-driver/bin/cua-driver.exe"
WEB_HOSTS = ("msedge", "chrome", "chromium", "firefox", "brave", "vivaldi", "electron",
             "freebuff", "discord", "slack", "code")


def driver_tool(name: str, arguments: dict, timeout: int = 60) -> dict:
    # `text=True` decodes with the locale codec (cp1252 here), and the driver's element labels carry
    # characters it cannot represent: the census died mid-run with `UnicodeDecodeError: 0x9d`. So the
    # bytes are decoded explicitly as UTF-8, which is what the driver emits.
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
    for window in driver_tool("list_windows", {}).get("windows") or []:
        bounds = window.get("bounds") or {}
        app = str(window.get("app_name") or "")
        pid, window_id = window.get("pid"), window.get("window_id")
        tree = driver_tool("get_window_state", {"pid": pid, "window_id": window_id,
                                                "max_elements": 200, "max_depth": 16})
        elements = tree.get("elements") or []
        invokable = [node for node in elements
                     if "invoke" in (node.get("actions") or [])]
        # Trust has to be asked of an ELEMENT, not of the window. `{"window": {"exists": true}}` is
        # satisfied for every window on this desktop, so it reported the desk as trusted — the
        # opposite of what an element predicate says about it (`unknown / untrusted_source`). The
        # question that decides whether a press can land is whether the element tree is trusted.
        first_label = ""
        for node in elements:
            label = str(node.get("label") or node.get("name") or "").strip()
            if label:
                first_label = label[:20]
                break
        verify = driver_tool("verify_state",
                             {"pid": pid, "window_id": window_id,
                              "expect": [{"element": {"selector":
                                                      {"label_contains": first_label},
                                                      "exists": True}}]}) \
            if first_label else {"status": "no-elements"}
        trusted = str(verify.get("status")) == "satisfied"
        verify_reasons = sorted({str(entry.get("unknown_reason"))
                                 for entry in verify.get("predicates") or []
                                 if entry.get("unknown_reason")})
        web = any(host in app.lower() for host in WEB_HOSTS)
        rows.append({
            "app": app[:26], "title": str(window.get("title") or "")[:36],
            "pid": pid, "on_screen": window.get("is_on_screen"),
            "width": bounds.get("width"), "height": bounds.get("height"),
            "elements": len(elements), "invokable": len(invokable),
            "web_host": web, "trusted": trusted,
            "verify_reasons": verify_reasons,
            # A window can hold a control the invoke can drive only if its tree is trusted and it
            # actually has invokable elements.
            "can_act": bool(trusted and invokable and not web),
        })

    actable = [row for row in rows if row["can_act"]]
    report = {"schema": SCHEMA, "windows": len(rows), "rows": rows,
              "with_invokable": len([row for row in rows if row["invokable"]]),
              "trusted": len([row for row in rows if row["trusted"]]),
              "can_act": len(actable),
              "actable_hosts": sorted({row["app"] for row in actable}),
              "conclusion": (
                  f"{len(actable)} window(s) on this desktop hold a control an accessibility "
                  f"invoke can drive: {', '.join(sorted({row['app'] for row in actable})) or 'none'}"
                  if actable else
                  "no window on this desktop holds a trusted tree with invokable controls, so an "
                  "accessibility press has nowhere on this machine to land")}
    out = OWN / "desktop-census.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  {'app':26s} {'elem':>5} {'invok':>6} {'web':>5} {'trusted':>8} can_act")
    for row in rows:
        print(f"  {row['app'][:26]:26s} {row['elements']:>5} {row['invokable']:>6} "
              f"{str(row['web_host']):>5} {str(row['trusted']):>8} {row['can_act']}")
    print(f"\n  windows={report['windows']} with_invokable={report['with_invokable']} "
          f"trusted={report['trusted']} can_act={report['can_act']}")
    print(f"  {report['conclusion']}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
