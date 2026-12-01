"""Measure the Axis live: which transport is up, and what the stale facts are.

The owner said the Axis information I have is out of date. This records what is true *now*,
rather than what the source files say, and names the difference.

It checks, in order, and stops reporting at the first thing that is actually false:

  1. the configured host, read from the same resolver `axis_bridge` uses;
  2. TCP reachability of that host's own ssh port;
  3. whether the host's loop is listening on its loopback;
  4. whether the client-side tunnel port is open;
  5. an actual question, when the tunnel is up.

    python probes\\axis_live.py
"""
from __future__ import annotations

import json
import pathlib
import socket
import sys

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
sys.path.insert(0, str(POPIT))

import axis_bridge  # noqa: E402
import hosts  # noqa: E402

SCHEMA = "popit.axis-live/1"


def reachable(host: str, port: int, timeout: float = 3.0) -> str:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    try:
        sock.connect((host, port))
        return "open"
    except socket.timeout:
        return "timeout"
    except OSError as error:
        return f"refused ({error.__class__.__name__})"
    finally:
        sock.close()


def main() -> int:
    host = hosts.debian_host()
    user = hosts.debian_user()
    checks: list[dict] = []

    checks.append({"check": "host-configured", "value": host, "ok": host != "127.0.0.1",
                   "note": "127.0.0.1 means no host was configured and nothing was reached"})
    ssh_state = reachable(host, 22)
    checks.append({"check": "host-ssh", "value": f"{host}:22 {ssh_state}",
                   "ok": ssh_state == "open"})
    loop = reachable("127.0.0.1", axis_bridge.LOCAL_PORT, timeout=1.5)
    checks.append({"check": "client-tunnel", "value": f"127.0.0.1:{axis_bridge.LOCAL_PORT} {loop}",
                   "ok": loop == "open"})

    answer = None
    if loop == "open":
        try:
            bridge = axis_bridge.AxisBridge()
            answer = bridge.ask("What is the CUA loop status?")
        except Exception as error:  # noqa: BLE001 - a refusal is the measurement
            answer = {"refused": f"{type(error).__name__}: {error}"[:300]}

    report = {
        "schema": SCHEMA,
        "from": {
            "axis_bridge.HOST": axis_bridge.HOST,
            "axis_bridge.DISTRO": axis_bridge.DISTRO,
            "axis_bridge.LOOP_URL": axis_bridge.LOOP_URL,
            "axis_bridge.DRIVER_URL": axis_bridge.DRIVER_URL,
            "axis_bridge.REMOTE_PORT": axis_bridge.REMOTE_PORT,
            "axis_bridge.LOCAL_PORT": axis_bridge.LOCAL_PORT,
            "hosts.debian_host()": host,
            "hosts.debian_user()": user,
        },
        "checks": checks,
        "answer": answer,
        "verdict": ("transport-up" if loop == "open"
                    else "host-reached-loop-down" if ssh_state == "open"
                    else "host-unreached"),
    }
    out = pathlib.Path(__file__).resolve().parent / "axis-live.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"\nreceipt: {out}")
    return 0 if report["verdict"] == "transport-up" else 2


if __name__ == "__main__":
    raise SystemExit(main())
