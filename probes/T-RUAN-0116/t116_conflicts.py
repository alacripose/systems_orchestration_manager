import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

base = Path(sys.argv[1])
mode = sys.argv[2]
lane = base / "probes/T-RUAN-0116"
gitdir = base / ".git/worktrees/t-ruan-0057-llvm-install"
wt = base / "lives/ruan/t-ruan-0057-llvm-install"
old_head = "c6e5656fd79befa076091781bc930e20dbbe7bc9"
git = ["git", "-c", "core.autocrlf=true", "--git-dir", str(gitdir), "--work-tree", str(wt)]
env = {"GIT_TERMINAL_PROMPT": "0", "GIT_COMMITTER_NAME": "Ruan", "GIT_COMMITTER_EMAIL": "ruan@family", "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"}


def run(args, timeout=120):
    return subprocess.run([*git, *args], capture_output=True, text=True, env=env, timeout=timeout)


if mode == "replay":
    listing = run(["rev-list", "--reverse", "origin/main.." + old_head])
    commits = listing.stdout.split()
    if listing.returncode != 0 or not commits:
        raise SystemExit("rev-list failed: " + listing.stderr[:300])
    parent = run(["rev-parse", "origin/main"]).stdout.strip()
    rows = []
    merge_rows = []
    for commit in commits:
        subject = run(["log", "-1", "--format=%s", commit]).stdout.strip()
        base_parent = commit + "^"
        done = run(["merge-tree", "--write-tree", "-X", "ours", "--merge-base=" + base_parent, parent, commit])
        detect = run(["merge-tree", "--write-tree", "--merge-base=" + base_parent, parent, commit])
        lines = done.stdout.splitlines()
        tree = lines[0].strip() if lines else ""
        combined = detect.stdout + "\n" + detect.stderr
        conflicts = []
        for line in combined.splitlines():
            if "CONFLICT" in line:
                text = line.strip()
                if "Merge conflict in " in text:
                    conflicts.append(text.split("Merge conflict in ", 1)[1].strip())
                elif "CONFLICT (" in text:
                    conflicts.append(text)
        if conflicts:
            clean = []
            for item in conflicts:
                if item not in clean:
                    clean.append(item)
            merge_rows.append({"commit": commit[:7], "subject": subject, "conflicts": clean, "merge_exit": done.returncode})
        if not tree or len(tree) != 40:
            merge_rows.append({"commit": commit[:7], "subject": subject, "error": combined[:500], "merge_exit": done.returncode})
            break
        parent = tree
    out = {
        "ticket": "T-RUAN-0116",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "method": "git merge-tree --write-tree replay of the 76 old commits onto origin/main; conflicts measured without -X ours, next parent taken from -X ours",
        "old_head": old_head,
        "commit_count": len(commits),
        "conflict_commits": merge_rows,
        "held": True,
    }
    (lane / "evidence/conflicts-rebase-t116.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
else:
    raise SystemExit("unknown mode: " + mode)
