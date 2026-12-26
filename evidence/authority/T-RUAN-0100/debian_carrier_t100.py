import json
import platform
import sys
from pathlib import Path

import blake3

base = Path(sys.argv[1])
lane = base / "probes/T-RUAN-0100"
os_release = Path("/etc/os-release").read_bytes()
info = {}
for line in os_release.decode("utf-8").splitlines():
    if "=" in line:
        key, value = line.split("=", 1)
        info[key] = value.strip('"')
out = {
    "ticket": "T-RUAN-0100",
    "carrier": "door script through WSL Debian python3",
    "pretty_name": info.get("PRETTY_NAME"),
    "id": info.get("ID"),
    "version_id": info.get("VERSION_ID"),
    "python_version": platform.python_version(),
    "kernel_release": platform.release(),
    "machine": platform.machine(),
    "os_release_bytes": len(os_release),
    "os_release_digest": "blake3:" + blake3.blake3(os_release).hexdigest(),
    "held": True,
}
(lane / "debian-carrier-receipt-t100.json").write_text(
    json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
)
print(json.dumps(out, indent=2, sort_keys=True))
