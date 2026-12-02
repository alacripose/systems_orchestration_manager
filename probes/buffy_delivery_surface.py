"""Find how a mission prompt is actually delivered to a Freebuff desktop session.

The owner asked: *"tell her about it with a mission prompt on the desktop app"*. So the handoff does not
go into her folder and does not become a ticket — it goes into her **session**, as the mission prompt
she wakes up on.

That is a specific delivery surface and this probe measures it rather than guessing. There are three
plausible paths and only one of them is right:

  1. **write a row into her `desktop-v2.db`** — this session already learned that store's shape:
     `messages` has no `text` column, content lives in `parts_json`, and `ask_questions` output holds
     rendered questions and owner answers verbatim. Direct SQLite writes are a plausible mechanism and
     would be `work-outside-devkit` if done bare;
  2. **an API on the app** — her `harness/mcp.json` names `mcpServers`, and the app may expose a local
     port for task delivery. The family has `popit-call` on 127.0.0.1:8790 and a driver surface on
     127.0.0.1:8765; there may be a Freebuff route;
  3. **the driver's own launch scripts** — `civilian-restore/runlogs/driver/` carries
     `debian_freebuff_launch.sh`, `physical_debian_freebuff_launch.sh` and
     `freebuff_surface_remote.sh`, which is how her sessions have been started before. A launch script
     that takes a prompt is the sanctioned path.

This probes all three and reports what exists, with the app's own version and its live processes, so the
delivery is a measured act rather than an assumed one.

    python probes/buffy_delivery_surface.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sqlite3
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()

# The Freebuff desktop app on this side, and the store this session already reads.
HOME = pathlib.Path.home()
APP_DB = HOME / ".config" / "freebuff-desktop" / "projects"
APP_ROOTS = [
    HOME / "AppData" / "Local" / "freebuff-desktop",
    HOME / "AppData" / "Roaming" / "freebuff-desktop",
    pathlib.Path("C:/Program Files/freebuff-desktop"),
    pathlib.Path("C:/Program Files (x86)/freebuff-desktop"),
]
HARNESS = pathlib.Path("F:/Documents/family_sound_registers/harness")
DRIVER_SCRIPTS = pathlib.Path("F:/Documents/civilian-restore/runlogs/driver")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    findings: dict = {}

    # --- 1. the store -------------------------------------------------------------------
    projects: list[dict] = []
    if APP_DB.is_dir():
        for folder in sorted(APP_DB.iterdir()):
            db = folder / "desktop-v2.db"
            if not db.is_file():
                continue
            row: dict = {"project": folder.name, "db": db.as_posix()}
            try:
                con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
                tables = [name for (name,) in con.execute(
                    "select name from sqlite_master where type='table'").fetchall()]
                row["tables"] = tables
                if "threads" in tables:
                    row["threads"] = con.execute("select count(*) from threads").fetchone()[0]
                    cols = [c[1] for c in con.execute("pragma table_info(threads)").fetchall()]
                    row["thread_columns"] = cols
                if "messages" in tables:
                    row["messages"] = con.execute("select count(*) from messages").fetchone()[0]
                    cols = [c[1] for c in con.execute("pragma table_info(messages)").fetchall()]
                    row["message_columns"] = cols
                con.close()
            except sqlite3.Error as error:
                row["error"] = str(error)[:200]
            projects.append(row)
    findings["store"] = {"root": APP_DB.as_posix(), "exists": APP_DB.is_dir(),
                         "projects": projects}

    # --- 2. the app's own files and any local port --------------------------------------
    app: list[dict] = []
    for root in APP_ROOTS:
        if root.is_dir():
            files = [path.name for path in root.glob("*") if path.is_file()][:20]
            app.append({"root": root.as_posix(), "files": files})
    findings["app_roots"] = app

    listening: list[str] = []
    try:
        proc = subprocess.run(["netstat", "-an"], capture_output=True, text=True, timeout=120)
        for line in (proc.stdout or "").splitlines():
            if "LISTENING" in line and "127.0.0.1" in line:
                listening.append(line.strip())
    except (OSError, subprocess.SubprocessError) as error:
        findings["netstat_error"] = str(error)[:200]
    findings["loopback_listeners"] = listening[:40]

    # --- 3. her harness config and the driver's launch scripts ---------------------------
    harness: dict = {"path": HARNESS.as_posix(), "exists": HARNESS.is_dir()}
    mcp = HARNESS / "mcp.json"
    if mcp.is_file():
        try:
            harness["mcp"] = json.loads(mcp.read_text(encoding="utf-8"))
        except ValueError as error:
            harness["mcp_error"] = str(error)[:200]
    findings["harness"] = harness

    scripts: list[dict] = []
    if DRIVER_SCRIPTS.is_dir():
        for path in sorted(DRIVER_SCRIPTS.glob("*freebuff*")):
            text = path.read_text(encoding="utf-8", errors="replace")
            scripts.append({
                "name": path.name, "bytes": len(text.encode("utf-8")),
                # What a launcher takes: a prompt argument, an env var, a stdin pipe?
                "mentions_prompt": "prompt" in text.lower(),
                "mentions_mission": "mission" in text.lower(),
                "invokes": [line.strip()[:110] for line in text.splitlines()
                            if "freebuff" in line.lower() and not line.strip().startswith("#")][:6],
            })
    findings["driver_scripts"] = scripts

    report = {"schema": "popit.buffy-delivery-surface/1",
              "owner_instruction": ("tell her about it with a mission prompt on the desktop app"),
              "findings": findings,
              "verdict": {
                  "store_present": APP_DB.is_dir(),
                  "store_projects": len(projects),
                  "app_found": bool(app),
                  "harness_mcp_present": "mcp" in harness,
                  "driver_scripts": len(scripts),
                  "loopback_listeners": len(listening),
              }}
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  store: {APP_DB}  exists={APP_DB.is_dir()}  projects={len(projects)}")
    for row in projects:
        print(f"    {row['project']:34s} threads={row.get('threads')} "
              f"messages={row.get('messages')} {row.get('error', '')[:40]}")
        if row.get("thread_columns"):
            print(f"      thread columns: {row['thread_columns']}")
        if row.get("message_columns"):
            print(f"      message columns: {row['message_columns']}")
    print(f"\n  app roots: {[row['root'] for row in app] or 'none found'}")
    print(f"  loopback listeners: {len(listening)}")
    for line in listening[:14]:
        print(f"    {line[:110]}")
    print(f"\n  harness mcp: {json.dumps(harness.get('mcp', {}))[:200]}")
    print(f"  driver scripts: {len(scripts)}")
    for row in scripts:
        print(f"    {row['name']:42s} prompt={row['mentions_prompt']} "
              f"mission={row['mentions_mission']}")
    print(f"\n  digest: {report['digest']}")

    if args.receipt:
        ledger = Ledger(OWN)
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/buffy-delivery-surface.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="buffy-delivery-surface", **report["verdict"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'buffy-delivery-surface.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
