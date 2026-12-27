import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

base = Path(sys.argv[1])
mode = sys.argv[2]
lane = base / "probes/T-RUAN-0116"
wt = base / "lives/ruan/t-ruan-0057-llvm-install"
gitdir = base / ".git/worktrees/t-ruan-0057-llvm-install"
git = ["git", "-c", "core.autocrlf=true", "--git-dir", str(gitdir), "--work-tree", str(wt)]


def run(args, timeout=240):
    env = {"GIT_TERMINAL_PROMPT": "0", "GIT_COMMITTER_NAME": "Ruan", "GIT_COMMITTER_EMAIL": "ruan@family", "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"}
    done = subprocess.run(
        [*git, *args],
        capture_output=True,
        text=True,
        env=env,
        timeout=timeout,
    )
    return {
        "args": args,
        "exit": done.returncode,
        "stdout": done.stdout,
        "stderr": done.stderr,
    }


def status_block():
    return {
        "head": run(["rev-parse", "HEAD"]),
        "main": run(["rev-parse", "origin/main"]),
        "branch": run(["branch", "--show-current"]),
        "status": run(["status", "--porcelain=v1", "--untracked-files=no"]),
        "rebase_in_progress": (gitdir / "rebase-merge").exists() or (gitdir / "rebase-apply").exists(),
    }


if mode == "prep":
    fetched = run(["fetch", "origin", "main"], timeout=240)
    files = [
        "orchestration-devkit/src/act.rs",
        "orchestration-devkit/src/gate.rs",
        "orchestration-devkit/src/main.rs",
        "orchestration-devkit/scope/programs.json",
        "orchestration-devkit/Cargo.toml",
        "orchestration-devkit/build-family.cmd",
        "orchestration-devkit/devkit-marker.json",
        "lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/src/act.rs",
        "lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/scope/programs.json",
    ]
    saved = []
    for rel in files:
        done = run(["show", "origin/main:" + rel])
        name = "main-" + rel.replace("/", "_").replace(":", "_") + ".txt"
        target = lane / "evidence" / name
        target.write_text(done["stdout"], encoding="utf-8")
        saved.append({
            "path": rel,
            "exit": done["exit"],
            "bytes": len(done["stdout"].encode("utf-8")),
            "lane_file": "probes/T-RUAN-0116/evidence/" + name,
            "stderr": done["stderr"][:300],
        })
    out = {
        "ticket": "T-RUAN-0116",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "fetched": fetched,
        "saved": saved,
        "status": status_block(),
        "held": fetched["exit"] == 0,
    }
    (lane / "evidence" / "rebase-prep-t116.json").write_text(
        json.dumps(out, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2))
elif mode == "status":
    out = {
        "ticket": "T-RUAN-0116",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "status": status_block(),
        "held": True,
    }
    (lane / "evidence" / "rebase-status-t116.json").write_text(
        json.dumps(out, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2))
elif mode == "fetch_auth":
    import base64
    token = sys.argv[3]
    auth = base64.b64encode(("x-access-token:" + token).encode("utf-8")).decode("ascii")
    done = subprocess.run(
        [*git, "-c", "http.extraHeader=Authorization: Basic " + auth, "fetch", "origin", "main"],
        capture_output=True,
        text=True,
        env={"GIT_TERMINAL_PROMPT": "0", "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"},
        timeout=240,
    )
    out = {
        "ticket": "T-RUAN-0116",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "fetch": {"exit": done.returncode, "stdout": done.stdout, "stderr": done.stderr},
        "status": status_block(),
        "held": done.returncode == 0,
    }
    (lane / "evidence" / "rebase-fetch-auth-t116.json").write_text(
        json.dumps(out, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2))
elif mode == "abort":
    done = run(["rebase", "--abort"], timeout=120)
    out = {
        "ticket": "T-RUAN-0116",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "abort": done,
        "status": status_block(),
        "held": done["exit"] == 0,
    }
    (lane / "evidence" / "rebase-abort-t116.json").write_text(
        json.dumps(out, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2))
elif mode == "inspect":
    cmds = {
        "head": ["rev-parse", "HEAD"],
        "origin_main": ["rev-parse", "origin/main"],
        "merge_base": ["merge-base", "HEAD", "origin/main"],
        "branch_only": ["log", "--oneline", "origin/main..HEAD"],
        "main_only": ["log", "--oneline", "HEAD..origin/main"],
        "graph": ["log", "--graph", "--oneline", "--decorate", "-n", "30", "HEAD", "origin/main"],
        "pr_commits": ["log", "--oneline", "--reverse", "43ea9e343e05e995de1b79fa953b56d1f2519382..HEAD"],
    }
    out = {"ticket": "T-RUAN-0116", "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "commands": {}}
    for key, args in cmds.items():
        out["commands"][key] = run(args, timeout=120)
    (lane / "evidence" / "rebase-inspect-t116.json").write_text(
        json.dumps(out, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2))
elif mode == "summary":
    cmds = {
        "head": ["rev-parse", "HEAD"],
        "origin_main": ["rev-parse", "origin/main"],
        "log": ["log", "--oneline", "origin/main..HEAD"],
        "name_status": ["diff", "--name-status", "origin/main..HEAD"],
        "stat": ["diff", "--stat", "origin/main..HEAD"],
        "act_diff": ["diff", "origin/main..HEAD", "--", "orchestration-devkit/src/act.rs"],
        "programs_diff": ["diff", "origin/main..HEAD", "--", "orchestration-devkit/scope/programs.json"],
    }
    out = {"ticket": "T-RUAN-0116", "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "commands": {}}
    for key, args in cmds.items():
        out["commands"][key] = run(args, timeout=120)
    (lane / "evidence" / "rebase-summary-t116.json").write_text(
        json.dumps(out, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2))
elif mode == "rebase_ours":
    started = run(["rebase", "-X", "ours", "origin/main"], timeout=600)
    conflicts = run(["diff", "--name-only", "--diff-filter=U"])
    out = {
        "ticket": "T-RUAN-0116",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "rebase": started,
        "conflicts": conflicts["stdout"].splitlines(),
        "status": status_block(),
        "held": started["exit"] == 0,
    }
    (lane / "evidence" / "rebase-ours-t116.json").write_text(
        json.dumps(out, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2))
elif mode == "rebase":
    saved = []
    for rel in [
        "orchestration-devkit/src/act.rs",
        "orchestration-devkit/src/gate.rs",
        "orchestration-devkit/src/main.rs",
        "orchestration-devkit/scope/programs.json",
        "orchestration-devkit/Cargo.toml",
        "orchestration-devkit/build-family.cmd",
    ]:
        done = run(["show", "origin/main:" + rel])
        name = "main196-" + rel.replace("/", "_") + ".txt"
        target = lane / "evidence" / name
        target.write_text(done["stdout"], encoding="utf-8")
        saved.append({"path": rel, "exit": done["exit"], "bytes": len(done["stdout"].encode("utf-8")), "lane_file": "probes/T-RUAN-0116/evidence/" + name})
    started = run(["rebase", "origin/main"], timeout=300)
    conflicts = run(["diff", "--name-only", "--diff-filter=U"])
    out = {
        "ticket": "T-RUAN-0116",
        "time_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "saved_main": saved,
        "rebase": started,
        "conflicts": conflicts["stdout"].splitlines(),
        "status": status_block(),
        "held": started["exit"] == 0,
    }
    (lane / "evidence" / "rebase-start-t116.json").write_text(
        json.dumps(out, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(out, indent=2))
else:
    raise SystemExit("unknown mode: " + mode)
