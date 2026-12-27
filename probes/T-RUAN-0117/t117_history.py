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
GAME_EXTS = (".vpk", ".vpk3", ".vmdl", ".vmat", ".vtex", ".vdata", ".vpcf", ".vsnd", ".vsndevts", ".vmap", ".bsp", ".mdl", ".vtf", ".dds", ".tga", ".swf", ".fla", ".uasset", ".umap", ".pak", ".ucas")
IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".tif", ".tiff", ".ico", ".svg", ".psd")


def run(args, timeout=120):
    done = subprocess.run([*git, *args], capture_output=True, text=True, env=env, timeout=timeout)
    return {"exit": done.returncode, "stdout": done.stdout, "stderr": done.stderr}


def is_game(path):
    low = path.lower()
    return path == "input" or path.startswith("input/") or "/input/" in path or low.endswith(GAME_EXTS)


if mode == "history":
    survey = json.loads((lane / "evidence/survey-tree-history-t117.json").read_text(encoding="utf-8"))
    images = survey["image_paths"]
    authors = []
    for path in images:
        if is_game(path):
            continue
        one = run(["log", "-1", "--format=%an%x09%ae%x09%aI%x09%H%x09%s", "--", path])
        parts = one["stdout"].strip().split("\t")
        authors.append({
            "path": path,
            "maker": parts[0] if len(parts) > 0 else "",
            "email": parts[1] if len(parts) > 1 else "",
            "date": parts[2] if len(parts) > 2 else "",
            "commit": parts[3] if len(parts) > 3 else "",
            "subject": parts[4] if len(parts) > 4 else "",
            "exit": one["exit"],
        })
    game_commits = []
    image_commit_count = 0
    for c in survey["suspicious_commits"]:
        files = c["files"]
        game_files = [f for f in files if is_game(f)]
        image_files = [f for f in files if f.lower().endswith(IMAGE_EXTS)]
        if image_files:
            image_commit_count += 1
        if not game_files:
            continue
        on_main = run(["merge-base", "--is-ancestor", c["sha"], "origin/main"])["exit"] == 0
        refs = run(["for-each-ref", "--contains", c["sha"], "--format=%(refname)", "refs/heads", "refs/remotes/origin"])
        meta = run(["show", "-s", "--format=%an%x09%ae%x09%aI%x09%s", c["sha"]])
        parts = meta["stdout"].strip().split("\t")
        game_commits.append({
            "sha": c["sha"],
            "parents": c["parents"],
            "author": parts[0] if len(parts) > 0 else "",
            "email": parts[1] if len(parts) > 1 else "",
            "date": parts[2] if len(parts) > 2 else "",
            "subject": parts[3] if len(parts) > 3 else c["subject"],
            "game_file_count": len(game_files),
            "game_files_sample": game_files[:6],
            "image_file_count": len(image_files),
            "on_main": on_main,
            "containing_refs": [line for line in refs["stdout"].splitlines() if line.strip()],
        })
    out = {
        "ticket": "T-RUAN-0117",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "image_allowlist_candidates": authors,
        "image_allowlist_candidate_count": len(authors),
        "image_history_commit_count": image_commit_count,
        "game_commits": game_commits,
        "game_commit_count": len(game_commits),
        "game_commits_on_main": [c["sha"] for c in game_commits if c["on_main"]],
        "refs": run(["for-each-ref", "--format=%(refname)|%(objectname)|%(objecttype)|%(subject)", "refs/heads", "refs/remotes/origin"])["stdout"].splitlines(),
        "held": all(a["exit"] == 0 for a in authors) and len(game_commits) == len([c for c in survey["suspicious_commits"] if any(is_game(f) for f in c["files"])]),
    }
    (lane / "evidence/history-game-images-t117.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
else:
    raise SystemExit("unknown mode: " + mode)
