import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

base = Path(sys.argv[1])
mode = sys.argv[2]
lane = base / "probes/T-RUAN-0117"
wt = base / "lives/ruan/t-ruan-0057-llvm-install"
gitdir = base / ".git/worktrees/t-ruan-0057-llvm-install"
git = ["git", "-c", "core.autocrlf=true", "--git-dir", str(gitdir), "--work-tree", str(wt)]
env = {"GIT_TERMINAL_PROMPT": "0", "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"}


def run(args, timeout=180):
    done = subprocess.run([*git, *args], capture_output=True, text=True, env=env, timeout=timeout)
    return {"exit": done.returncode, "args": args, "stdout": done.stdout, "stderr": done.stderr}


def rows(text):
    return [line for line in text.splitlines() if line.strip()]


if mode == "survey":
    tracked = run(["ls-files"])
    files = rows(tracked["stdout"])
    images = sorted(p for p in files if p.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".tga", ".tif", ".tiff", ".ico", ".svg", ".psd", ".dds", ".vtf")))
    swf = sorted(p for p in files if p.lower().endswith(".swf"))
    input_paths = sorted(p for p in files if p == "input" or p.startswith("input/") or "/input/" in p)
    game_exts = (".vpk", ".vpk3", ".vmat", ".vmdl", ".vtex", ".vdata", ".vpcf", ".vsnd", ".vsndevts", ".vmap", ".bsp", ".mdl", ".vtf", ".dds", ".tga", ".swf", ".lua", ".js", ".json", ".txt", ".png", ".jpg")
    top_counts = {}
    for p in files:
        top = p.split("/")[0] if "/" in p else p
        top_counts[top] = top_counts.get(top, 0) + 1
    refs = run(["for-each-ref", "--format=%(refname)|%(objectname)|%(objecttype)|%(subject)", "refs/heads", "refs/remotes/origin"])
    worktrees = run(["worktree", "list", "--porcelain"])
    log_all = run(["log", "--all", "--format=commit %H%nsubject %s%nparents %P", "--name-only", "--diff-filter=ACMRD"])
    commits = []
    current = None
    for line in log_all["stdout"].splitlines():
        if line.startswith("commit "):
            if current:
                commits.append(current)
            current = {"sha": line.split(" ", 1)[1], "subject": "", "parents": "", "files": []}
        elif line.startswith("subject ") and current is not None:
            current["subject"] = line[len("subject "):]
        elif line.startswith("parents ") and current is not None:
            current["parents"] = line[len("parents "):]
        elif line.strip() and current is not None:
            current["files"].append(line.strip())
    if current:
        commits.append(current)
    suspicious = []
    for c in commits:
        hits = [f for f in c["files"] if f.lower().endswith((".swf", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".tga", ".tif", ".tiff", ".ico", ".svg", ".psd", ".dds", ".vtf", ".vpk", ".vmdl", ".vmat", ".vtex", ".vdata", ".vpcf", ".vsnd", ".vsndevts", ".vmap", ".bsp", ".mdl")) or f.startswith("input/") or "/input/" in f or f == "input"]
        if hits:
            suspicious.append({"sha": c["sha"], "subject": c["subject"], "parents": c["parents"], "files": hits})
    out = {
        "ticket": "T-RUAN-0117",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "branch": run(["branch", "--show-current"])["stdout"].strip(),
        "head": run(["rev-parse", "HEAD"])["stdout"].strip(),
        "main": run(["rev-parse", "origin/main"])["stdout"].strip(),
        "tracked_count": len(files),
        "top_counts": dict(sorted(top_counts.items(), key=lambda item: (-item[1], item[0]))),
        "input_paths": input_paths,
        "swf_paths": swf,
        "image_paths": images,
        "refs": rows(refs["stdout"]),
        "worktrees": worktrees["stdout"],
        "suspicious_commits": suspicious,
        "suspicious_commit_count": len(suspicious),
        "all_commit_count": len(commits),
        "tracked_exit": tracked["exit"],
        "log_exit": log_all["exit"],
        "held": tracked["exit"] == 0 and refs["exit"] == 0 and worktrees["exit"] == 0 and log_all["exit"] == 0,
    }
    (lane / "evidence/survey-tree-history-t117.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
else:
    raise SystemExit("unknown mode: " + mode)
