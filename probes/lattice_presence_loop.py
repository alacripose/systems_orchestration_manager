"""Keep Lattice's presence live by sweeping the dual-signed probe.

Presence expires after 30 seconds (presence_vector.TTL_SECONDS). This loop probes every 15
seconds, which is half the ttl, so visibility never lapses while the loop runs and lapses
within 30 seconds of it stopping. That is the whole contract: presence is earned per probe,
not set once.

    pythonw.exe probes/lattice_presence_loop.py
    stop by deleting this process, or by writing runlogs/presence/stop
"""
from __future__ import annotations

import pathlib
import sys
import time

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import cua_gateway  # noqa: E402
import presence_vector  # noqa: E402

import lattice_presence  # noqa: E402

PORT = 8791
INTERVAL = 15.0
STOP = ROOT / "runlogs" / "presence" / "stop"


def main() -> int:
    while not STOP.exists():
        try:
            result = cua_gateway.probe(PORT, [(str(private), str(public))
                                              for private, public in lattice_presence.pairs()])
            # The probe alone changes nothing. Presence is the recorded decision, so the
            # result must be written through the family module on every round.
            presence_vector.record(result)
        except OSError as error:
            presence_vector.withdraw("desk-unreached: " + str(error)[:120])
        time.sleep(INTERVAL)
    presence_vector.withdraw("operator")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
