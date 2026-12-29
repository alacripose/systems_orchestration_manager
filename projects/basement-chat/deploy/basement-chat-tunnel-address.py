#!/usr/bin/python3
"""Publish and watch the Basement Chat quick-tunnel address (T-BUFFY-0035 Debian half, Marlowe 2026-12-27).

Two duties, run every 20 s by basement-chat-tunnel-address.timer:

1. Publish the live address.  The address only existed in a boxed `INF` line in
   /srv/basement-chat/data/tunnel.log.  Each run writes:
     - /srv/basement-chat/data/tunnel-url.json : record (url, seen_at, connector, readiness, unit state)
     - /srv/basement-chat/data/tunnel-url.txt  : bare URL, one line
     - /srv/basement-chat/web/tunnel-url.json  : the same record, served publicly by the harness on 8443
                                                 as a page asset (no session needed)
2. Watch the connector, publish-only.  systemd already restarts cloudflared on exit (`Restart=always`).
   A process that is alive but has 0 ready connections is not caught by that, so cloudflared's own
   metrics endpoint (127.0.0.1:20241/ready) is read and readyConnections == 0 for STALL_LIMIT
   consecutive checks is counted and recorded in /srv/basement-chat/data/tunnel-watchdog.json as
   `stall-observed-restart-withheld`.  It does NOT restart popit-basement-chat-tunnel.service: the
   restart leg was pulled on 2026-12-27 (Oriel) because a restart rotates the quick-tunnel address,
   which is the only way a reader off this box reaches the door.  Nothing is signalled or restarted.
"""
import json
import os
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone

DATA = "/srv/basement-chat/data"
LOG = os.path.join(DATA, "tunnel.log")
JSON_OUT = os.path.join(DATA, "tunnel-url.json")
TXT_OUT = os.path.join(DATA, "tunnel-url.txt")
WEB_OUT = "/srv/basement-chat/web/tunnel-url.json"
STATE_OUT = os.path.join(DATA, "tunnel-watchdog.json")
UNIT = "popit-basement-chat-tunnel.service"
READY_URL = "http://127.0.0.1:20241/ready"
STALL_LIMIT = 6  # 6 x 20 s = ~2 minutes unready with the process alive

import re

URL_RE = re.compile(r"https://[a-z0-9-]+\.trycloudflare\.com")


def unit_state():
    out = {"pid": None, "active_state": None, "n_restarts": None, "since": None}
    try:
        raw = subprocess.run(
            ["systemctl", "show", UNIT, "-p", "MainPID", "-p", "ActiveState",
             "-p", "NRestarts", "-p", "ExecMainStartTimestamp"],
            capture_output=True, text=True, timeout=10).stdout
        for line in raw.splitlines():
            if "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k == "MainPID":
                out["pid"] = int(v) if v.isdigit() else None
            elif k == "ActiveState":
                out["active_state"] = v or None
            elif k == "NRestarts":
                out["n_restarts"] = int(v) if v.isdigit() else None
            elif k == "ExecMainStartTimestamp":
                out["since"] = v or None
    except Exception as exc:  # noqa: BLE001 - the address is still worth writing
        out["error"] = str(exc)
    return out


def readiness():
    """cloudflared's own metrics endpoint: ready connections and connector id."""
    out = {"ready": None, "ready_connections": None, "connector_id": None}
    try:
        with urllib.request.urlopen(READY_URL, timeout=5) as resp:
            body = json.loads(resp.read().decode("utf-8", "replace"))
        out["ready"] = body.get("status") == 200
        out["ready_connections"] = body.get("readyConnections")
        out["connector_id"] = body.get("connectorId")
    except Exception as exc:  # noqa: BLE001
        out["error"] = str(exc)
    return out


CREATED_RE = re.compile(r"\bINF\b.*\|\s*(https://[a-z0-9-]+\.trycloudflare\.com)")


def read_address():
    """Last quick-tunnel URL in the log, and the time its creation line was written.

    url is the last URL anywhere in the log (ERR dest= lines repeat it, so it survives a
    quiet log).  seen_at is anchored to the cloudflared `INF | <url> |` creation line for
    that most recent creation, never to an ERR or other line that merely mentions the URL.
    """
    # url takes the last URL anywhere in the log so the address survives a quiet
    # log; seen_at is anchored to the `INF | <url> |` creation line for that same
    # url, never to an ERR or other line that merely mentions it.  On a quiet log
    # the last match is `ERR ... context canceled`, whose stamp is not a creation
    # time (Oriel's wart, fixed 2026-12-28T03:54Z; recorded in
    # logs/authority/2026-12-28-marlowe-seen-at-anchored-to-INF.jsonl).  Reading
    # only, in step with the watchdog note below: the timer publishes and counts;
    # restarting the connector stays a person's decision, not a 20 s timer's.
    url, created_at, created_url = None, None, None
    try:
        with open(LOG, "r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                m = URL_RE.search(line)
                if m:
                    url = m.group(0)
                c = CREATED_RE.search(line)
                if c:
                    created_url = c.group(1)
                    created_at = line.split(" ", 1)[0] if line[:1].isdigit() else None
    except FileNotFoundError:
        pass
    seen_at = created_at if created_url == url else None
    return url, seen_at


def atomic_write(path, text):
    tmp = path + ".tmp.%d" % os.getpid()
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(text)
    os.replace(tmp, path)


def load_state():
    try:
        with open(STATE_OUT, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:  # noqa: BLE001
        return {}


def main(argv):
    force = "--no-restart" in argv
    url, seen_at = read_address()
    u = unit_state()
    r = readiness()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    state = load_state()
    unready = int(state.get("unready_checks", 0))
    restarts = int(state.get("watchdog_restarts", 0))
    last_restart = state.get("last_restart_at")
    pid = u.get("pid")
    pid_changed = pid != state.get("pid")
    if pid_changed:
        unready = 0
    alive = u.get("active_state") == "active" and pid
    is_unready = bool(alive) and r.get("ready_connections") == 0
    act = None
    if is_unready and not force:
        unready += 1
        if unready >= STALL_LIMIT:
            # publish-only since 2026-12-27 19:30Z (Oriel): the restart leg is pulled.
            # A restart rotates the quick-tunnel address, and the address is the only
            # way a reader outside this box reaches the door.  The counter is kept so
            # the stall stays visible in tunnel-watchdog.json; the restart is a
            # person's decision, not a 20 s timer's.
            act = "stall-observed-restart-withheld"
    else:
        unready = 0

    doc = {
        "schema": "basement-chat.tunnel-url/1",
        "unit": UNIT,
        "url": url,
        "seen_at": seen_at,
        "checked_at": now,
        "connector_id": r.get("connector_id"),
        "ready": r.get("ready"),
        "ready_connections": r.get("ready_connections"),
        "pid": pid,
        "active_state": u.get("active_state"),
        "n_restarts": u.get("n_restarts"),
        "since": u.get("since"),
        "source": LOG,
        "note": "quick tunnel: address changes on every restart; rewritten every 20 s",
    }
    if act:
        doc["watchdog_action"] = act
    if url:
        atomic_write(JSON_OUT, json.dumps(doc, indent=2) + "\n")
        atomic_write(TXT_OUT, url + "\n")
        try:
            atomic_write(WEB_OUT, json.dumps(doc, indent=2) + "\n")
        except OSError as exc:
            doc["web_write_error"] = str(exc)
    else:
        doc["note"] = "no address found in tunnel.log yet"
        atomic_write(JSON_OUT, json.dumps(doc, indent=2) + "\n")

    atomic_write(STATE_OUT, json.dumps({
        "schema": "basement-chat.tunnel-watchdog/1",
        "checked_at": now,
        "pid": pid,
        "unready_checks": unready,
        "stall_limit": STALL_LIMIT,
        "watchdog_restarts": restarts,
        "last_restart_at": last_restart,
        "last_action": act,
        "last_ready_connections": r.get("ready_connections"),
    }, indent=2) + "\n")
    print(json.dumps(doc))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
