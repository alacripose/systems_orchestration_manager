import json
import os
import stat
import sys
from pathlib import Path

import blake3

base = Path(sys.argv[1])
release = base / "orchestration-devkit/target/release"
live = release / "devkit-example.exe"
paths = {
    "live_door": live,
    "previous": Path(str(live) + ".previous"),
    "pending": Path(str(live) + ".pending"),
    "prepared_rollback": Path(str(live) + ".rollback-d96e3afe"),
    "rollback_link": Path(str(live) + ".rollback-link"),
}
rows = {}
for name, path in paths.items():
    try:
        st = os.lstat(path)
    except FileNotFoundError:
        rows[name] = {"path": str(path).replace("\\", "/"), "exists": False}
        continue
    data = path.read_bytes() if stat.S_ISREG(st.st_mode) else b""
    rows[name] = {
        "path": str(path).replace("\\", "/"),
        "exists": True,
        "is_symlink": stat.S_ISLNK(st.st_mode),
        "is_regular_file": stat.S_ISREG(st.st_mode),
        "size": st.st_size,
        "digest": ("blake3:" + blake3.blake3(data).hexdigest()) if stat.S_ISREG(st.st_mode) else None,
    }
out = {
    "ticket": "T-RUAN-0095",
    "checked_with": "Python os.lstat through the door script route",
    "items": rows,
    "stale_previous_present": rows["previous"].get("exists", False),
    "pending_present": rows["pending"].get("exists", False),
    "prepared_rollback_present": rows["prepared_rollback"].get("exists", False),
    "live_shape_regular_file": rows["live_door"].get("is_regular_file", False),
    "held": rows["live_door"].get("is_regular_file", False) and not rows["live_door"].get("is_symlink", True),
}
(base / "probes/T-RUAN-0095/backups-shape-t95.json").write_text(
    json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
)
print(json.dumps(out, indent=2, sort_keys=True))
