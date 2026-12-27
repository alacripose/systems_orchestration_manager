import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import blake3

base = Path(sys.argv[1])
mode = sys.argv[2]
lane = base / "probes/T-RUAN-0116"
wt = base / "lives/ruan/t-ruan-0057-llvm-install"
gitdir = base / ".git/worktrees/t-ruan-0057-llvm-install"
git = ["git", "-c", "core.autocrlf=true", "--git-dir", str(gitdir), "--work-tree", str(wt)]
env = {"GIT_TERMINAL_PROMPT": "0", "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"}


def run(args):
    return subprocess.run([*git, *args], capture_output=True, text=True, env=env, timeout=120)


def digest(data):
    return "blake3:" + blake3.blake3(data).hexdigest()


if mode == "prepare":
    steps = []
    for args in [
        ["reset", "-q", "HEAD", "--", "."],
        ["checkout", "HEAD", "--", "probes/T-RUAN-0116", "orchestration-devkit/evidence/patterns.txt", "orchestration-devkit/README.md"],
        ["clean", "-fd", "--", "probes/T-RUAN-0116"],
    ]:
        done = run(args)
        steps.append({"args": args, "exit": done.returncode, "stderr": done.stderr[:300]})
    copies = []
    # Ticket and gate-stage ticket from the lane final ticket.
    ticket_bytes = (lane / "final-rebase-ticket-t116.md").read_bytes()
    targets = [
        wt / "probes/T-RUAN-0116/T-RUAN-0116.md",
        wt / "probes/T-RUAN-0116/gate-stage/T-RUAN-0116.md",
    ]
    for target in targets:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(ticket_bytes)
        copies.append(str(target.relative_to(wt)).replace("\\", "/"))
    wanted_names = [
        "t116_rebase.py",
        "t116_rebase_patch.py",
        "t116_fix_main.py",
        "t116_fix_flag.py",
        "t116_fix_buildrow.py",
        "t116_take_main.py",
        "t116_conflicts.py",
        "t116_rebase_publish.py",
        "t116_stage_prepare.py",
        "rebase-section-t116.md",
    ]
    wanted_names += [
        "auditpol-measure-t116.json",
        "auditpol-read-elevated-t116.json",
        "auditpol-read-elevated-raw-t116.txt",
        "auditpol-read-rebase-t116.json",
        "auditpol-read2-rebase-t116.json",
        "auditpol-read3-rebase-t116.json",
        "auditpol-read-star-rebase-t116.json",
        "auditpol-read-csv-rebase-t116.json",
        "build-family-rebase-t116.json",
        "build-family-rebase2-t116.json",
        "build-family-rebase3-t116.json",
        "build-family-rebase4-t116.json",
        "build-family-rebase5-t116.json",
        "build-family-rebase6-t116.json",
        "drift-emit-after-build2-rebase-t116.json",
        "drift-emit-before-build3-rebase-t116.json",
        "take-main-rebase-t116.json",
        "patch-rebase-t116.json",
        "fix-verbs-count-rebase-t116.json",
        "fix-flag-auditpol-rebase-t116.json",
        "fix-build-row-rebase-t116.json",
        "conflicts-rebase-t116.json",
        "conflicts-replay-door-t116.json",
        "publish-rebase-t116.json",
        "publish-rebase-door-t116.json",
        "gate-rebase-raw-t116.json",
        "refusal-log-t116.json",
        "checkin-marlowe-rebase-t116.json",
        "checkin-oriel-rebase-t116.json",
        "checkin-marlowe2-rebase-t116.json",
        "checkin-oriel2-rebase-t116.json",
        "refusals/auditpol-set3-rebase-t116.json",
        "refusals/auditpol-clear2-rebase-t116.json",
        "refusals/auditpol-set-rebase-t116.json",
        "head-row-t116.json",
    ]
    for name in wanted_names:
        source = lane / "evidence" / name
        if not source.exists():
            source = lane / name
        if not source.exists():
            continue
        if source.suffix.lower() in (".txt", ".log", ".err"):
            continue
        relative = source.relative_to(lane)
        destination = wt / "probes/T-RUAN-0116" / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(source.read_bytes())
        copies.append(str(destination.relative_to(wt)).replace("\\", "/"))
    status = run(["status", "--porcelain=v1", "-uall"]).stdout
    out = {
        "ticket": "T-RUAN-0116",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "steps": steps,
        "copies": copies,
        "status": status,
        "held": all(step["exit"] == 0 for step in steps),
    }
    (lane / "evidence/stage-prepare-t116.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
else:
    raise SystemExit("unknown mode: " + mode)
