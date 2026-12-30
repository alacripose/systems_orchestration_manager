import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import blake3

base = Path(sys.argv[1])
mode = sys.argv[2]
lane = base / "probes/T-RUAN-0117"
wt = base / "lives/ruan/t-ruan-0057-llvm-install"
BRANCH = "ruan/t-ruan-0057-llvm-install"
ORIGIN = "origin/ruan/t-ruan-0057-llvm-install"
env = {
    "GIT_TERMINAL_PROMPT": "0",
    "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
}

FIXTURES = {
    "evidence/fixtures/example.vpk": b"synthetic fixture vpk, not game content\n",
    "evidence/fixtures/example.dll": b"synthetic fixture dll, not game content\n",
}


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def digest(data):
    return "blake3:" + blake3.blake3(data).hexdigest()


def run(args, timeout=600):
    done = subprocess.run(args, cwd=str(wt), capture_output=True, text=True, env=env, timeout=timeout)
    return {"exit": done.returncode, "stdout": done.stdout, "stderr": done.stderr}


def run_git(args, timeout=600):
    git = [
        "git",
        "-c",
        "core.autocrlf=false",
        "--git-dir",
        str(base / ".git/worktrees/t-ruan-0057-llvm-install"),
        "--work-tree",
        str(wt),
    ]
    return run([*git, *args], timeout=timeout)


if mode == "reset":
    admin = base / ".git/worktrees/t-ruan-0057-llvm-install"
    lock = admin / "index.lock"
    removed_lock = False
    if lock.exists():
        lock.unlink()
        removed_lock = True
    removed_locked = False
    locked = admin / "locked"
    if locked.exists() and locked.read_text(encoding="utf-8").strip() == "initializing":
        locked.unlink()
        removed_locked = True
    reset = run_git(["reset", "--hard", ORIGIN], timeout=900)
    status = run_git(["status", "--porcelain"], timeout=120)
    head = run_git(["rev-parse", "HEAD"], timeout=60)["stdout"].strip()
    branch = run_git(["rev-parse", "--abbrev-ref", "HEAD"], timeout=60)["stdout"].strip()
    tracked = run_git(["ls-files"], timeout=120)["stdout"].splitlines()
    out = {
        "ticket": "T-RUAN-0117",
        "time_utc": now(),
        "removed_index_lock": removed_lock,
        "removed_initializing_lock": removed_locked,
        "branch": branch,
        "head": head,
        "reset": reset,
        "status_lines": status["stdout"].splitlines(),
        "tracked_files": len(tracked),
        "held": reset["exit"] == 0 and branch == BRANCH and head.startswith("97ff0936"),
    }
    (lane / "evidence/reset-t117.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "fixeol":
    checkout = run_git(["checkout-index", "-a", "-f"], timeout=900)
    status = run_git(["status", "--porcelain"], timeout=120)
    head = run_git(["rev-parse", "HEAD"], timeout=60)["stdout"].strip()
    tracked = run_git(["ls-files"], timeout=120)["stdout"].splitlines()
    out = {
        "ticket": "T-RUAN-0117",
        "time_utc": now(),
        "head": head,
        "checkout_index": checkout,
        "status_lines": status["stdout"].splitlines(),
        "tracked_files": len(tracked),
        "held": checkout["exit"] == 0 and not status["stdout"].strip(),
    }
    (lane / "evidence/fixeol-t117.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "fixgate":
    gate = wt / "tools/asset_gate.sh"
    before = gate.read_bytes()
    after = before.replace(b"\r\n", b"\n")
    gate.write_bytes(after)
    blob = run_git(["show", "HEAD:tools/asset_gate.sh"], timeout=60)["stdout"].encode("utf-8")
    status = run_git(["status", "--porcelain", "tools/asset_gate.sh"], timeout=60)
    out = {
        "ticket": "T-RUAN-0117",
        "time_utc": now(),
        "before_bytes": len(before),
        "after_bytes": len(after),
        "after_digest": digest(after),
        "matches_head_blob": after == blob,
        "status_lines": status["stdout"].splitlines(),
        "held": after == blob and not status["stdout"].strip(),
    }
    (lane / "evidence/fixgate-t117.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "fixtures":
    rows = []
    for rel, data in FIXTURES.items():
        target = wt / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        back = target.read_bytes()
        rows.append({
            "path": rel,
            "bytes": len(back),
            "digest": digest(back),
            "match": back == data,
            "synthetic": True,
        })
    out = {
        "ticket": "T-RUAN-0117",
        "time_utc": now(),
        "rows": rows,
        "held": all(row["match"] for row in rows),
    }
    (lane / "evidence/fixture-files-t117.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "proof":
    cases = [
        ("good-vpk-fixture", "evidence/fixtures/example.vpk", 0),
        ("good-dll-fixture", "evidence/fixtures/example.dll", 0),
        ("refused-swf", "projects/swf-cell-runtime/input/swf1.swf", 1),
        ("refused-input", "projects/swf-cell-runtime/input/BTD5Dfree/Bloons TD 5 Deluxe/META-INF/AIR/application.xml", 1),
        ("refused-extraction-image", "projects/swf-cell-runtime/input/BTD5Dfree/Bloons TD 5 Deluxe/More Awesomeness/Wallpapers/Tech Tree Wallpaper/Tech Tree Wallpaper 1920x1080.jpg", 1),
    ]
    rows = []
    for name, rel, expected in cases:
        tracked = run_git(["ls-files", "--error-unmatch", rel], timeout=60)
        staged = run_git(["ls-files", "-s", rel], timeout=60)
        gate = run(["bash", "tools/asset_gate.sh", rel], timeout=120)
        rows.append({
            "name": name,
            "path": rel,
            "tracked_exit": tracked["exit"],
            "tracked": tracked["exit"] == 0,
            "blob": staged["stdout"].strip(),
            "expected_exit": expected,
            "exit": gate["exit"],
            "stdout": gate["stdout"],
            "stderr": gate["stderr"],
        })
    fixture_status = run_git(["status", "--porcelain", "evidence/fixtures"], timeout=60)
    allow_names = {"good-vpk-fixture", "good-dll-fixture"}
    out = {
        "ticket": "T-RUAN-0117",
        "time_utc": now(),
        "head": run_git(["rev-parse", "HEAD"], timeout=60)["stdout"].strip(),
        "rows": rows,
        "fixture_status_lines": fixture_status["stdout"].splitlines(),
        "held": all(
            row["exit"] == row["expected_exit"] and (row["tracked"] if row["name"] in allow_names else True)
            for row in rows
        ) and not fixture_status["stdout"].strip(),
    }
    (lane / "evidence/gate-proof-fixtures-t117.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
elif mode == "publish":
    ticket = (lane / "final-ticket-t117.md").read_bytes()
    targets = [
        base / "tickets/T-RUAN-0117.md",
        wt / "tickets/T-RUAN-0117.md",
        wt / "probes/T-RUAN-0117/T-RUAN-0117.md",
        wt / "probes/T-RUAN-0117/gate-stage/T-RUAN-0117.md",
    ]
    rows = []
    for target in targets:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(ticket)
        back = target.read_bytes()
        rows.append({
            "path": str(target.relative_to(base)).replace("\\", "/"),
            "bytes": len(back),
            "digest": digest(back),
            "match": back == ticket,
        })
    ticket_digest = {
        "ticket": "T-RUAN-0117",
        "time_utc": now(),
        "path": "tickets/T-RUAN-0117.md",
        "bytes": len(ticket),
        "digest": digest(ticket),
        "held": all(row["match"] for row in rows),
    }
    (lane / "evidence/ticket-digest-t117.json").write_text(json.dumps(ticket_digest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    copies = [
        ("t117_turn2.py", lane / "t117_turn2.py"),
        ("final-ticket-t117.md", lane / "final-ticket-t117.md"),
        ("evidence/reset-t117.json", lane / "evidence/reset-t117.json"),
        ("evidence/fixture-files-t117.json", lane / "evidence/fixture-files-t117.json"),
        ("evidence/commit-fixtures-t117.json", lane / "evidence/commit-fixtures-t117.json"),
        ("evidence/gate-proof-fixtures-t117.json", lane / "evidence/gate-proof-fixtures-t117.json"),
        ("evidence/gate-prose-t117.json", lane / "evidence/gate-prose-t117.json"),
        ("evidence/commons-row-t117.json", lane / "evidence/commons-row-t117.json"),
        ("evidence/ticket-digest-t117.json", lane / "evidence/ticket-digest-t117.json"),
    ]
    copied = []
    for rel, source in copies:
        if not source.exists():
            continue
        target = wt / "probes/T-RUAN-0117" / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        data = source.read_bytes()
        target.write_bytes(data)
        copied.append({
            "path": "probes/T-RUAN-0117/" + rel,
            "bytes": len(data),
            "digest": digest(data),
            "match": target.read_bytes() == data,
        })
    out = {
        "ticket": "T-RUAN-0117",
        "time_utc": now(),
        "rows": rows,
        "ticket_digest": ticket_digest,
        "copied": copied,
        "held": all(row["match"] for row in rows) and all(row["match"] for row in copied),
    }
    (lane / "evidence/publish-t117.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))
else:
    raise SystemExit("unknown mode: " + mode)
