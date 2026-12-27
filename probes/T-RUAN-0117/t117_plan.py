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
    return {"exit": done.returncode, "stdout": done.stdout, "stderr": done.stderr}


if mode == "plan":
    hist = json.loads((lane / "evidence/history-game-images-t117.json").read_text(encoding="utf-8"))
    game = [c["sha"] for c in hist["game_commits"]]
    refs = run(["for-each-ref", "--format=%(refname)|%(objectname)|%(objecttype)|%(subject)", "refs/heads", "refs/remotes/origin"])
    ref_lines = [line for line in refs["stdout"].splitlines() if line.strip()]
    affected_refs = {}
    for sha in game:
        listed = run(["for-each-ref", "--contains", sha, "--format=%(refname)|%(objectname)|%(objecttype)|%(subject)", "refs/heads", "refs/remotes/origin"])
        for line in listed["stdout"].splitlines():
            if line.strip():
                name = line.split("|", 1)[0]
                affected_refs[name] = line
    worktrees_text = run(["worktree", "list", "--porcelain"])["stdout"]
    worktrees = []
    current = {}
    for line in worktrees_text.splitlines():
        if line.startswith("worktree "):
            if current:
                worktrees.append(current)
            current = {"worktree": line[len("worktree "):]}
        elif line.startswith("HEAD "):
            current["head"] = line[len("HEAD "):]
        elif line.startswith("branch "):
            current["branch"] = line[len("branch "):]
        elif line == "prunable" or line.startswith("prunable "):
            current["prunable"] = True
    if current:
        worktrees.append(current)
    for item in worktrees:
        head = item.get("head", "")
        item["carries_game_commit"] = bool(head) and any(run(["merge-base", "--is-ancestor", sha, head])["exit"] == 0 for sha in game)
    all_paths = run(["ls-files"])["stdout"].splitlines()
    project_dirs = sorted({p.split("/")[1] for p in all_paths if p.startswith("projects/") and len(p.split("/")) > 2})
    landing_paths = [line for line in all_paths if any(word in line.lower() for word in ("landing", "landing-page", "page-writer", "writer")) and not line.startswith(("logs/", "runlogs/", "tickets/", "probes/"))]
    landing_grep = run(["grep", "-l", "-i", "-e", "landing page writer", "-e", "landing-page-writer", "HEAD", "--", ".", ":!logs", ":!runlogs", ":!tickets", ":!probes"])["stdout"].splitlines()
    out = {
        "ticket": "T-RUAN-0117",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "game_commits": [{"sha": c["sha"], "parents": c["parents"], "author": c["author"], "date": c["date"], "subject": c["subject"], "game_file_count": c["game_file_count"], "image_file_count": c["image_file_count"], "on_main": c["on_main"]} for c in hist["game_commits"]],
        "game_commit_count": len(hist["game_commits"]),
        "image_history_commit_count": hist["image_history_commit_count"],
        "ref_count": len(ref_lines),
        "affected_ref_count": len(affected_refs),
        "affected_refs_sample": sorted(affected_refs.keys())[:120],
        "affected_remote_ref_count": len([r for r in affected_refs if r.startswith("refs/remotes/origin/")]),
        "affected_local_ref_count": len([r for r in affected_refs if r.startswith("refs/heads/")]),
        "worktree_count": len(worktrees),
        "affected_worktrees": [item for item in worktrees if item.get("carries_game_commit")],
        "project_dirs": project_dirs,
        "landing_paths": landing_paths[:120],
        "landing_path_count": len(landing_paths),
        "landing_grep": landing_grep[:60],
        "held": True,
    }
    (lane / "evidence/plan-local-t117.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
else:
    raise SystemExit("unknown mode: " + mode)
