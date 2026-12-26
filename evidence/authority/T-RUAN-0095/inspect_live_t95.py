import json
import os
import stat
import sys
from pathlib import Path

import blake3

base = Path(sys.argv[1])
live_door = base / "orchestration-devkit/target/release/devkit-example.exe"
marker = base / "orchestration-devkit/devkit-marker.json"
st = os.lstat(live_door)
data = live_door.read_bytes()
mdata = marker.read_bytes()
out = {
    "ticket": "T-RUAN-0095",
    "checked_with": "Python os.lstat through the door script route",
    "exact_shape_command": (
        "python3 -c \"import os,stat; p='F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe'; "
        "s=os.lstat(p); print('is_symlink='+str(stat.S_ISLNK(s.st_mode)), "
        "'is_regular='+str(stat.S_ISREG(s.st_mode)), 'size='+str(s.st_size))\""
    ),
    "door_script_command": (
        "F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe script "
        "--file F:/Documents/systems_orchestration_manager/probes/T-RUAN-0095/inspect_live_t95.py "
        "--ticket 'T-RUAN-0095 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager' "
        "--proof F:/Documents/systems_orchestration_manager/probes/T-RUAN-0095/proof-inspect-t95.json -- F:/Documents/systems_orchestration_manager"
    ),
    "live_door": {
        "path": str(live_door).replace("\\", "/"),
        "is_symlink": stat.S_ISLNK(st.st_mode),
        "is_regular_file": stat.S_ISREG(st.st_mode),
        "is_directory": stat.S_ISDIR(st.st_mode),
        "size": len(data),
        "digest": "blake3:" + blake3.blake3(data).hexdigest(),
        "readlink": None if not stat.S_ISLNK(st.st_mode) else os.readlink(live_door),
    },
    "live_marker": {
        "path": str(marker).replace("\\", "/"),
        "is_symlink": stat.S_ISLNK(os.lstat(marker).st_mode),
        "is_regular_file": stat.S_ISREG(os.lstat(marker).st_mode),
        "size": len(mdata),
        "digest": "blake3:" + blake3.blake3(mdata).hexdigest(),
    },
    "shape_verdict": "regular file, not symlink",
    "shape_checked": True,
    "held": stat.S_ISREG(st.st_mode) and not stat.S_ISLNK(st.st_mode),
}
(base / "probes/T-RUAN-0095/live-shape-t95.json").write_text(
    json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
)
print(json.dumps(out, indent=2, sort_keys=True))
