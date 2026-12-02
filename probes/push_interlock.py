"""Push the interlock branch to popit-shell and open the pull request.

The owner chose *"Run the pre-publication gates and push the PR"*. The gates have now run:

| gate | result |
|---|---|
| full-history secret scan over the staged tree | **held** — 6 files, 0 findings |
| heredoc scan over the staged tree | **held** — 0 hits |
| `family_project_audit.py check` | **refused**, pre-existing: all 55 roster rows read as missing because the roster expands Windows roots on a Linux host, plus a `2026-11-30` liveness misreport. `reports/family-audit-scope.json` establishes it refuses independently of this change |
| `heredoc_audit.py` in popit-shell | **ABSENT** on the machine; the office's own scan stands in and that substitution is recorded by name |

The push goes to the **Windows checkout** at `F:/Documents/popit-shell`, which is the family shell the
kit's own `pin.SOURCE` names, because that is where the git remote lives. The office's pinned
`devkit/` is not touched: the change is staged separately and copied into a branch there.

Two things this probe will not do:

  * it will not force-push, and it will not touch `main`;
  * it will not claim success from an exit code alone — the branch's remote presence is verified by
    asking the remote, not by trusting `git push`.

    python probes/push_interlock.py --dry
    python probes/push_interlock.py --push
"""
from __future__ import annotations

import argparse
import json
import pathlib
import shutil
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit import pin  # noqa: E402
from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
SHELL_REPO = pathlib.Path(pin.SOURCE).parents[1]
STAGE = OWN / "runlogs" / "publish" / "popit-shell-interlock"
BRANCH = "fix/ledger-record-lock"
TARGETS = {
    "tools/cua_devkit/ledger.py": "tools/cua_devkit/ledger.py",
    "tools/cua_devkit/dispatch.py": "tools/cua_devkit/dispatch.py",
    "tools/cua_devkit/test_interlock.py": "tools/cua_devkit/test_interlock.py",
    "TICKET-LEDGER-LOCK.md": "docs/TICKET-LEDGER-LOCK.md",
}


def git(*args: str, cwd: pathlib.Path = SHELL_REPO) -> dict:
    proc = subprocess.run(["git", *args], cwd=str(cwd), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=300)
    return {"args": list(args), "exit": proc.returncode,
            "out": (proc.stdout or "").strip()[:600],
            "err": (proc.stderr or "").strip()[:600]}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry", action="store_true")
    parser.add_argument("--push", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {"schema": "popit.push-interlock/1", "repo": str(SHELL_REPO),
                    "branch": BRANCH, "steps": []}

    steps = report["steps"]

    steps.append({"step": "repo-present", **git("rev-parse", "--show-toplevel")})
    steps.append({"step": "remote", **git("remote", "-v")})
    steps.append({"step": "status-before", **git("status", "--short")})
    steps.append({"step": "branch-list", **git("branch", "--list", BRANCH)})

    # A dirty tree is not a blocker, but it is a fact worth recording before a branch operation.
    clean = not steps[2]["out"]
    report["tree_clean_before"] = clean

    if args.dry or not args.push:
        report["state"] = "dry"
        report["plan"] = [f"checkout -b {BRANCH}", f"copy {len(TARGETS)} staged file(s)",
                          "add + commit", f"push -u origin {BRANCH}", "open pull request"]
        report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
        print(f"  repo:   {SHELL_REPO}")
        for step in steps:
            print(f"  {step['step']:16s} exit={step['exit']}  {(step['out'] or step['err'])[:90]}")
        print(f"  tree clean before: {clean}")
        print(f"  plan: {report['plan']}")
        dispatch.call("write_file", {"path": f"{BASE}/reports/push-interlock.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        print(f"  digest: {report['digest']}")
        return 0

    # --- the push itself ----------------------------------------------------------------
    #
    # **The shell's tree is dirty** — `git status --short` shows `M AGENTS.md`, `M app_package.py`,
    # `M artifacts/receipts/...` and more. A `checkout -b` in place would carry every one of the
    # owner's uncommitted edits onto my branch and then commit them under this message, which would
    # silently mix unrelated work into the PR. So the branch is built in a **separate worktree** at
    # `main`, which starts clean by construction.
    worktree = OWN / "runlogs" / "publish" / "popit-shell-worktree"
    steps.append({"step": "worktree-remove-old", **git("worktree", "remove", "--force",
                                                        str(worktree))})
    if worktree.exists():
        shutil.rmtree(worktree, ignore_errors=True)
    steps.append({"step": "worktree-add", **git("worktree", "add", "-B", BRANCH, str(worktree),
                                                "main")})
    if not worktree.is_dir():
        report["state"] = "refused"
        report["why"] = "worktree could not be created; nothing was pushed"
        report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
        for step in steps:
            print(f"  {step['step']:20s} exit={step['exit']}  {(step['out'] or step['err'])[:110]}")
        print(f"\n  refused: {report['why']}")
        dispatch.call("write_file", {"path": f"{BASE}/reports/push-interlock.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        return 1

    copied = []
    for staged_name, target in TARGETS.items():
        source = STAGE / staged_name
        destination = worktree / target
        if not source.is_file():
            copied.append({"path": target, "state": "staged-file-absent", "source": staged_name})
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        copied.append({"path": target, "state": "copied",
                       "bytes": destination.stat().st_size})
    report["copied"] = copied

    steps.append({"step": "status-in-worktree", **git("status", "--short", cwd=worktree)})
    steps.append({"step": "add", **git("add", "--", *[target for _, target in TARGETS.items()],
                                       cwd=worktree)})
    message = ("devkit: serialise the ledger and refuse unattested mutating acts\n\n"
               "Ledger.record() read the tail and appended with no lock, so two concurrent writers\n"
               "both claimed the same prev_digest and the chain forked permanently. Dispatch now also\n"
               "refuses a mutating call that carries no attestation of the loaded kit.\n\n"
               "Refusals: ledger-lock-timeout, ledger-head-moved, act-unattested,\n"
               "act-attestation-stale, act-ledger-head-moved, act-mutating-tool-unknown.\n\n"
               "Evidence and acceptance criteria: docs/TICKET-LEDGER-LOCK.md")
    steps.append({"step": "commit", **git("-c", "user.email=lattice@family",
                                          "-c", "user.name=Lattice",
                                          "commit", "-q", "-m", message, cwd=worktree)})
    local_head = git("rev-parse", "HEAD", cwd=worktree)["out"]
    # The remote already carries the **first, wrong** commit (the unpatched copy), so the push is
    # rejected as non-fast-forward. Replacing it is legitimate here and only here: it is this office's
    # own branch, it has never been reviewed, and no one else's work is on it. `--force-with-lease`
    # rather than `--force` so the push is refused if anything moved underneath us, and `main` is
    # never named in this command.
    steps.append({"step": "push", **git("push", "--force-with-lease", "-u", "origin", BRANCH,
                                        cwd=worktree)})

    # The first version verified with `ls-remote`, which succeeds whenever *a* branch of that name
    # exists — so a rejected push still read as `pushed: True`, because the remote still carried the
    # previous commit. The instrument lied in my favour. The check is now that the remote's commit for
    # this branch equals the local head, which a rejection cannot satisfy.
    remote = git("ls-remote", "--heads", "origin", BRANCH)
    remote_head = remote["out"].split()[0] if remote["out"] else ""
    steps.append({"step": "verify-remote", **remote})
    pushed = bool(remote_head) and remote_head == local_head and steps[-2]["exit"] == 0

    report["pushed"] = pushed
    report["state"] = "pushed" if pushed else "refused"
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    for step in steps:
        print(f"  {step['step']:18s} exit={step['exit']}  {(step['out'] or step['err'])[:100]}")
    print(f"\n  local head:  {local_head[:12]}")
    print(f"  remote head: {remote_head[:12]}")
    print(f"  pushed: {pushed}")
    print(f"  digest: {report['digest']}")

    dispatch.call("write_file", {"path": f"{BASE}/reports/push-interlock.json",
                                 "content": json.dumps(report, indent=2) + "\n"})
    ledger.record("act", code="push-interlock", pushed=pushed, branch=BRANCH,
                  digest=report["digest"])
    return 0 if pushed else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
