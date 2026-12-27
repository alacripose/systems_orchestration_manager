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


def run(args, timeout=120):
    done = subprocess.run([*git, *args], capture_output=True, text=True, env=env, timeout=timeout)
    return {"exit": done.returncode, "stdout": done.stdout, "stderr": done.stderr}


if mode == "more":
    hist = json.loads((lane / "evidence/history-game-images-t117.json").read_text(encoding="utf-8"))
    game = [c["sha"] for c in hist["game_commits"]]
    prs = json.loads((lane / "evidence/open-prs-t117.json").read_text(encoding="utf-8"))
    pr_list = json.loads(prs["stdout"]) if prs.get("stdout") else []
    pr_rows = []
    for pr in pr_list:
        oid = pr["headRefOid"]
        exists = run(["cat-file", "-e", oid + "^{commit}"])["exit"] == 0
        affected = None
        if exists:
            affected = any(run(["merge-base", "--is-ancestor", sha, oid])["exit"] == 0 for sha in game)
        pr_rows.append({
            "number": pr["number"],
            "headRefName": pr["headRefName"],
            "headRefOid": oid,
            "local_object": exists,
            "carries_game_commit": affected,
        })
    grep = run(["grep", "-n", "-i", "-e", "landing page writer", "-e", "landing-page-writer", "-e", "landing_page_writer", "HEAD", "--", "."])
    tracked_swf = [p for p in run(["ls-files"])["stdout"].splitlines() if p.startswith("projects/swf-cell-runtime/") and (p.endswith((".yml", ".yaml", ".sh", ".cmd", ".ps1", ".md")) or "/.github/" in p or "workflow" in p.lower() or "landing" in p.lower())]
    workflows = [p for p in run(["ls-files"])["stdout"].splitlines() if ".github/workflows/" in p or p.endswith(".yml") or p.endswith(".yaml")]
    out = {
        "ticket": "T-RUAN-0117",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "prs": pr_rows,
        "pr_count": len(pr_rows),
        "pr_affected_known": len([r for r in pr_rows if r["carries_game_commit"] is True]),
        "pr_unaffected_known": len([r for r in pr_rows if r["carries_game_commit"] is False]),
        "pr_unknown_not_local": [r["number"] for r in pr_rows if r["carries_game_commit"] is None],
        "landing_grep_lines": grep["stdout"].splitlines()[:80],
        "landing_grep_exit": grep["exit"],
        "swf_project_text_files": tracked_swf[:120],
        "workflow_paths": workflows[:120],
        "held": True,
    }
    (lane / "evidence/check-more-t117.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
else:
    raise SystemExit("unknown mode: " + mode)
