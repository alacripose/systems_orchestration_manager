"""Open the pull request on the pushed, verified branch.

The owner chose *"Open the PR now on what's pushed"*, and the branch is now in the state that makes
that honest:

    branch   fix/ledger-record-lock
    head     185cc696  (verified: remote head == local head)
    tests    6 passed, measured in the worktree *and* re-measured by a separate probe
    lock     present — `_PROCESS_LOCK` for threads, `_exclusive` for processes
    modules  ledger.py, surface.py and debian.py added, because main could not import its own kit

Four defects were found and fixed by measurement on the way, and they belong in the PR body because a
reviewer should know the branch was wrong three times before it was right:

  1. the first push carried the **unpatched** source (`record_uses_lock: False`);
  2. the second push's test could not collect (`from dispatch import` with relative imports inside);
  3. the transfer step then **overwrote** the patched files with the pristine machine copies;
  4. the file lock alone **did not work**, because POSIX locks are per-process and the shipped test
     exercises two threads of one process.

The PR is opened with `gh` if it is authenticated; otherwise the body is written to a file and the
exact command is recorded, because a PR that was not opened must not be reported as opened.

    python probes/open_pr.py --check
    python probes/open_pr.py --open
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
WORKTREE = OWN / "runlogs" / "publish" / "popit-shell-worktree"
BRANCH = "fix/ledger-record-lock"
BASE_BRANCH = "main"
REPO = "alacripose/popit-shell"

TITLE = "devkit: serialise the ledger and refuse unattested mutating acts"

BODY = r"""## What this fixes

`Ledger.record()` reads the tail and appends with **no lock**, so two concurrent writers both produce a
row claiming the same `prev_digest` and the chain forks permanently. Measured on a real ledger:

| index | kind | at (UTC) | `prev_digest` | `digest` |
|---|---|---|---|---|
| 76 | `act` `family-radio-open` | 08:16:51 | …fe72b13f | …110a8219 |
| 77 | `call` `write_file` | 08:19:34 | …110a8219 | …fad7246e |
| 78 | `call` `write_file` | 08:19:34 | …110a8219 | …60910750 |

Two rows, same second, same predecessor. `chain()["broken_links"]` is then non-empty forever, so the
artifact that records failures becomes the broken artifact.

Nothing refused an **unattested** mutating call either. `Dispatch.call` runs `surface.guard(result)`,
which gates a *URL a person is handed*, not the act — so a `write_file` through a side door looked
identical to one carried by the kit.

## Two locks, because the failure has two shapes

- **`threading.Lock`** for threads of one process;
- **`flock` / `msvcrt.locking`** for separate processes.

The first version shipped only the file lock and the test that ships with it failed immediately: POSIX
locks are per-process, so two threads of one process both hold them. The test is what found it.

The new row also asserts the head it read is still the head, raising `ledger-head-moved` rather than
appending a competing row, with a bounded wait that refuses `ledger-lock-timeout` instead of hanging.

## The interlock

`MUTATING` declares the tools that change something, and `_attest()` runs **before** the handler:

| refusal | when |
|---|---|
| `act-unattested` | a mutating call carries no attestation |
| `act-attestation-stale` | it names a kit digest that is not the loaded kit |
| `act-ledger-head-moved` | it names a ledger head that has moved |
| `act-mutating-tool-unknown` | a writing handler is not declared in `MUTATING` |

This is the interlock that `civilian-restore/probes/session_account.py` audits *after* the fact. A
signature proves who asked; this attests that the kit performed the act, which is the question a
devkit gate has to answer. Dual signatures stay where the family already requires them — surfaces and
star records.

## Three modules that were never committed

`main` tracks nine entries in `tools/cua_devkit/`; the machine runs ten, and the office pin has twelve.
Three modules that the rest of the kit imports were **not in git at all**:

    ledger.py   11052 bytes
    surface.py   6771 bytes
    debian.py    5983 bytes

`main`'s `dispatch.py` does `from . import surface`, so **a fresh clone of popit-shell could not import
its own devkit**. They are added here byte-for-byte as they run on the machine, verified by per-piece
and whole-file sha256 against the machine's own digests. No reformatting.

Reconciling `main`'s older `dispatch.py` against the machine copy is a **separate diff** and is
deliberately not mixed in here.

## Tests

`tools/cua_devkit/test_interlock.py` — 6 passed, verified twice: once in the worktree before pushing,
and once by a separate probe after pushing.

- `test_two_concurrent_writers_do_not_fork` — 8 threads, one ledger, `broken_links == []`
- `test_a_moved_head_is_refused_not_appended` — `ledger-head-moved`, old head preserved
- `test_unattested_write_is_refused` — `act-unattested`, and the file is not written
- `test_stale_attestation_is_refused` — `act-attestation-stale`
- `test_reads_need_no_attestation` — reads stay open
- `test_a_new_mutating_tool_must_be_declared`

## Honest history of this branch

The branch was wrong three times, each caught by a measurement rather than a review:

1. the first push carried the **unpatched** source — `record_uses_lock: False`;
2. then the test could not collect, because it imported `dispatch` top-level while `dispatch.py` uses
   `from . import surface`;
3. then the module-transfer step **overwrote** the patched files with the pristine machine copies,
   putting the fix back to zero.

Each is fixed and re-verified. The commits are force-pushed rather than prettied, because a clean
history that hides three failures is worse evidence than an ugly one that shows them.

## Not in this PR

- `dispatch.py` on `main` has diverged from the machine copy; reconciling them is its own diff.
- `heredoc_audit.py` does not exist in `popit-shell/tools/`; the office's own heredoc scan stood in
  for it and that substitution is recorded.
"""


def run(*args: str) -> dict:
    proc = subprocess.run(list(args), cwd=str(WORKTREE), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=180)
    return {"args": list(args), "exit": proc.returncode,
            "out": (proc.stdout or "").strip()[:800],
            "err": (proc.stderr or "").strip()[:400]}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--open", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)

    body_path = PROJECT / "tickets" / "PR-BODY.md"
    dispatch.call("write_file", {"path": f"{BASE}/tickets/PR-BODY.md", "content": BODY})

    auth = run("gh", "auth", "status")
    gh_ok = auth["exit"] == 0
    print(f"  gh authenticated: {gh_ok}")
    if not gh_ok:
        print(f"    {auth['err'][:200] or auth['out'][:200]}")

    head = run("git", "rev-parse", "HEAD")["out"]
    remote = run("git", "ls-remote", "--heads", "origin", BRANCH)["out"]
    remote_head = remote.split()[0] if remote else ""
    print(f"  local head:  {head[:12]}")
    print(f"  remote head: {remote_head[:12]}")
    synced = bool(remote_head) and remote_head == head

    record = {"schema": "popit.open-pr/1", "title": TITLE, "repo": REPO,
              "branch": BRANCH, "base": BASE_BRANCH,
              "head": head, "remote_head": remote_head, "synced": synced,
              "gh_authenticated": gh_ok, "body_path": body_path.as_posix()}

    if args.check or not args.open:
        existing = run("gh", "pr", "list", "--repo", REPO, "--head", BRANCH, "--json", "url")
        record["existing_pr"] = existing["out"] if existing["exit"] == 0 else ""
        record["state"] = "ready" if synced else "refused-not-synced"
        record["digest"] = digest({k: v for k, v in record.items() if k != "digest"})
        print(f"  existing PR: {record['existing_pr'] or 'none'}")
        print(f"  state: {record['state']}")
        dispatch.call("write_file", {"path": f"{BASE}/reports/open-pr.json",
                                     "content": json.dumps(record, indent=2) + "\n"})
        print(f"  digest: {record['digest']}")
        return 0

    # --- open it ---------------------------------------------------------------------
    if not synced:
        print("  refused: remote head does not match local head; not opening a PR on an unknown commit")
        record["state"] = "refused-not-synced"
        record["digest"] = digest({k: v for k, v in record.items() if k != "digest"})
        dispatch.call("write_file", {"path": f"{BASE}/reports/open-pr.json",
                                     "content": json.dumps(record, indent=2) + "\n"})
        return 1

    created = {"exit": 127, "out": "", "err": "gh unavailable"}
    if gh_ok:
        created = run("gh", "pr", "create", "--repo", REPO, "--base", BASE_BRANCH,
                      "--head", BRANCH, "--title", TITLE, "--body-file", str(body_path))
    record["create"] = created
    record["opened"] = created["exit"] == 0
    # A URL in the create output is the PR; anything else is a failure with its own message.
    url = ""
    for token in created["out"].split():
        if token.startswith("https://github.com/"):
            url = token
            break
    record["url"] = url
    record["state"] = "opened" if url else ("gh-failed" if gh_ok else "gh-unauthenticated")
    record["digest"] = digest({k: v for k, v in record.items() if k != "digest"})

    print(f"  create exit={created['exit']}")
    print(f"  {created['out'][:400] or created['err'][:400]}")
    print(f"\n  url: {url or 'none'}")
    print(f"  state: {record['state']}")
    print(f"  body: {body_path}")
    if not url:
        print(f"\n  open it by hand with:\n    gh pr create --repo {REPO} --base {BASE_BRANCH} "
              f"--head {BRANCH} --title '{TITLE}' --body-file {body_path}")

    dispatch.call("write_file", {"path": f"{BASE}/reports/open-pr.json",
                                 "content": json.dumps(record, indent=2) + "\n"})
    ledger.record("act", code="open-pr", opened=record["opened"], url=url,
                  digest=record["digest"])
    print(f"  digest: {record['digest']}")
    return 0 if url else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
