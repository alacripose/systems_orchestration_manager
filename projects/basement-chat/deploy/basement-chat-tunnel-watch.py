#!/usr/bin/python3
"""Health-check the Basement Chat quick-tunnel address every minute (T-SABLE-0074).

Reads the live hostname from cloudflared's metrics /quicktunnel endpoint on 127.0.0.1:20241.
Falls back to /srv/basement-chat/data/tunnel-url.txt when metrics do not answer.
Checks the public address over HTTPS GET / and cloudflared /ready on the same metrics port.
Writes tunnel-url.txt when the metrics endpoint names a new address.
Appends one JSON row to tunnel-watch.jsonl only when the address changes, a check fails, or a
previous failure recovers. Writes the latest state to tunnel-watch.json.
This script does not restart anything. systemd restarts cloudflared on exit, and a restart would
rotate the quick-tunnel address.
"""
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

DATA = os.environ.get("BASEMENT_TUNNEL_WATCH_DATA", "/srv/basement-chat/data")
URL_TXT = os.path.join(DATA, "tunnel-url.txt")
JSON_OUT = os.path.join(DATA, "tunnel-watch.json")
HISTORY_OUT = os.path.join(DATA, "tunnel-watch.jsonl")
UNIT = "popit-basement-chat-tunnel.service"
METRICS = "http://127.0.0.1:20241"
QUICK_URL = METRICS + "/quicktunnel"
READY_URL = METRICS + "/ready"
HOST_RE = re.compile(r"^[a-z0-9-]+\.trycloudflare\.com$")
HTTP_TIMEOUT = 15


def atomic_write(path, text):
    tmp = path + ".tmp.%d" % os.getpid()
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(text)
    os.replace(tmp, path)


def append_row(path, row):
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, sort_keys=True) + "\n")
        fh.flush()
        os.fsync(fh.fileno())


def read_file_url():
    try:
        with open(URL_TXT, "r", encoding="utf-8") as fh:
            text = fh.read().strip().splitlines()[0].strip()
        return text if text.startswith("https://") else None
    except Exception:
        return None


def read_metrics_url():
    try:
        with urllib.request.urlopen(QUICK_URL, timeout=5) as resp:
            body = json.loads(resp.read().decode("utf-8", "replace"))
        host = str(body.get("hostname") or "")
        if HOST_RE.match(host):
            return "https://" + host
    except Exception:
        return None
    return None


def readiness():
    out = {"ready": None, "ready_connections": None, "connector_id": None, "error": None}
    try:
        with urllib.request.urlopen(READY_URL, timeout=5) as resp:
            body = json.loads(resp.read().decode("utf-8", "replace"))
        out["ready"] = body.get("status") == 200
        out["ready_connections"] = body.get("readyConnections")
        out["connector_id"] = body.get("connectorId")
    except Exception as exc:
        out["error"] = str(exc)[:200]
    return out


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
            key, value = line.split("=", 1)
            if key == "MainPID":
                out["pid"] = int(value) if value.isdigit() else None
            elif key == "ActiveState":
                out["active_state"] = value or None
            elif key == "NRestarts":
                out["n_restarts"] = int(value) if value.isdigit() else None
            elif key == "ExecMainStartTimestamp":
                out["since"] = value or None
    except Exception as exc:
        out["error"] = str(exc)[:200]
    return out


def check_public(url):
    started = time.monotonic()
    out = {"ok": False, "status": None, "error": None, "millis": None}
    if not url:
        out["error"] = "no-url"
        return out
    request = urllib.request.Request(
        url.rstrip("/") + "/",
        headers={"User-Agent": "basement-chat-tunnel-watch/1", "Cache-Control": "no-store"},
    )
    try:
        with urllib.request.urlopen(request, timeout=HTTP_TIMEOUT) as resp:
            out["status"] = resp.status
            resp.read(128)
            out["ok"] = resp.status == 200
            if not out["ok"]:
                out["error"] = "http-%s" % resp.status
    except urllib.error.HTTPError as exc:
        out["status"] = exc.code
        out["error"] = "http-%s" % exc.code
    except Exception as exc:
        out["error"] = ("%s: %s" % (type(exc).__name__, exc))[:200]
    out["millis"] = int((time.monotonic() - started) * 1000)
    return out


def load_state():
    try:
        with open(JSON_OUT, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return {}


def main(argv):
    verbose = "--verbose" in argv
    url_arg = None
    for index, word in enumerate(argv):
        if word == "--url" and index + 1 < len(argv):
            url_arg = argv[index + 1]
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    file_url = read_file_url()
    metrics_url = read_metrics_url() if not url_arg else None
    url = url_arg or metrics_url or file_url
    if url and url != file_url:
        try:
            os.makedirs(DATA, exist_ok=True)
            atomic_write(URL_TXT, url + "\n")
        except OSError as exc:
            if verbose:
                print(json.dumps({"error": "url-write-failed", "detail": str(exc)}))
    health = check_public(url)
    ready = readiness()
    unit = unit_state()
    state = load_state()
    previous_url = state.get("url")
    previous_ok = state.get("ok")
    event = None
    if url != previous_url:
        event = "changed"
    elif not health["ok"]:
        event = "failed"
    elif previous_ok is False:
        event = "recovered"
    row = {
        "schema": "basement-chat.tunnel-watch/1",
        "at": now,
        "event": event,
        "url": url,
        "previous_url": previous_url,
        "ok": bool(url and health["ok"]),
        "http_status": health["status"],
        "http_millis": health["millis"],
        "error": health["error"],
        "ready": ready["ready"],
        "ready_connections": ready["ready_connections"],
        "connector_id": ready["connector_id"],
        "pid": unit["pid"],
        "active_state": unit["active_state"],
        "n_restarts": unit["n_restarts"],
        "since": unit["since"],
        "url_source": "argument" if url_arg else ("metrics" if metrics_url else "file"),
        "source": METRICS + "/quicktunnel",
    }
    try:
        os.makedirs(DATA, exist_ok=True)
        if event:
            append_row(HISTORY_OUT, row)
        new_state = {
            "schema": "basement-chat.tunnel-watch-state/1",
            "checked_at": now,
            "url": url,
            "ok": row["ok"],
            "event": event,
            "last_row_at": now if event else state.get("last_row_at"),
            "http_status": health["status"],
            "error": health["error"],
            "ready": ready["ready"],
            "ready_connections": ready["ready_connections"],
            "pid": unit["pid"],
            "active_state": unit["active_state"],
            "n_restarts": unit["n_restarts"],
        }
        atomic_write(JSON_OUT, json.dumps(new_state, indent=2, sort_keys=True) + "\n")
    except OSError as exc:
        print(json.dumps({"error": "write-failed", "detail": str(exc)}))
        return 1
    if event:
        print(json.dumps(row, sort_keys=True))
    elif verbose:
        print(json.dumps({"at": now, "event": "ok", "url": url, "ok": row["ok"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
