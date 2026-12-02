"""Show which window each body aims at, and whether a press there could work.

A body that targets a window whose controls cannot respond is a body that acts into a void. The
desk was ranked first, and it is the one surface where a press is measurably inert — the toast is a
QWebEngineView, so its buttons are HTML and Chromium discards injected events as untrusted.

This prints, per lane, the window the body chose, whether that host is a web view, and how many
invokable controls it holds. A lane aimed at a web host is reported as such rather than left to be
inferred.

    python probes/body_targets_report.py
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
FRAMES = ROOT / "runlogs" / "toast" / "bodies"
OWN = pathlib.Path(__file__).resolve().parent
LANES = ("lattice", "buffy", "qwen", "alacrity")
WEB_HOSTS = ("msedge", "chrome", "chromium", "firefox", "brave", "opera", "vivaldi",
             "electron", "freebuff", "discord", "slack", "code")


def main() -> int:
    rows = []
    for name in LANES:
        path = FRAMES / f"{name}.input.json"
        if not path.is_file():
            rows.append({"civilian": name, "state": "no-frame"})
            continue
        frame = json.loads(path.read_text(encoding="utf-8"))
        sight = frame.get("sight") or {}
        window = sight.get("window") or {}
        app = str(sight.get("front_app") or "").lower()
        rows.append({
            "civilian": name,
            "app": app,
            "title": str(sight.get("front") or "")[:40],
            "web_host": any(host in app for host in WEB_HOSTS),
            "elements": sight.get("elements"),
            "invokable": len(sight.get("invokable") or []),
            "window_id": window.get("window_id"),
            "state": "framed" if window.get("window_id") else "no-window",
        })
    aimed_at_web = [row["civilian"] for row in rows if row.get("web_host")]
    report = {"schema": "popit.body-targets-report/1", "rows": rows,
              "aimed_at_web_host": aimed_at_web,
              "all_aimed_at_native": not aimed_at_web,
              "note": ("a press into a web host is delivered and discarded; native controls "
                       "respond")}
    out = OWN / "body-targets-report.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  {'civilian':10s} {'app':22s} {'web':5s} {'elem':>5} {'invok':>5} title")
    for row in rows:
        print(f"  {row['civilian']:10s} {str(row.get('app'))[:22]:22s} "
              f"{str(row.get('web_host')):5s} {str(row.get('elements')):>5} "
              f"{str(row.get('invokable')):>5} {str(row.get('title'))[:32]}")
    print(f"\n  aimed at a web host: {aimed_at_web or 'none'}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
