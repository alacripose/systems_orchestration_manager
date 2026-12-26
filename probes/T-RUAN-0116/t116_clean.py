import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

base = Path(sys.argv[1])
mode = sys.argv[2]
wt = base / "lives/ruan/t-ruan-0057-llvm-install"
gitdir = base / ".git/worktrees/t-ruan-0057-llvm-install"
git = ["git", "--git-dir", str(gitdir), "--work-tree", str(wt)]
paths = [
    "orchestration-devkit/src/act.rs",
    "orchestration-devkit/scope/programs.json",
    "tickets/T-RUAN-0116.md",
    "probes/T-RUAN-0116",
]

if mode == "unstage":
    reset = subprocess.run(
        [*git, "reset", "-q", "--no-refresh", "HEAD", "--", *paths],
        capture_output=True,
        text=True,
    )
    cached = subprocess.run(
        [*git, "diff", "--cached", "--name-only"],
        capture_output=True,
        text=True,
    )
    out = {
        "ticket": "T-RUAN-0116",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "reset_exit": reset.returncode,
        "reset_stderr": reset.stderr,
        "cached_after": [line for line in cached.stdout.splitlines() if line.strip()],
        "held": reset.returncode == 0 and not cached.stdout.strip(),
    }
    (base / "probes/T-RUAN-0116/evidence/unstage-t116.json").write_text(
        json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2, sort_keys=True))
else:
    raise SystemExit("unknown mode: " + mode)
