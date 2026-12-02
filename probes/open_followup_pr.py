"""Open the follow-up PR with the review's findings as its body, and verify CI.

The branch is `fix/devkit-review-followup` off `github/main` (`313a105`), one commit, `f2115d3`. Its body
is the third review's own defect list with what was measured before and after, because a PR that fixes
eight measured findings should quote them rather than restate them.

    python probes/open_followup_pr.py --receipt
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
WORKTREE = OWN / "runlogs" / "publish" / "popit-shell-followup"
BRANCH = "fix/devkit-review-followup"
REPO = "alacripose/popit-shell"

BODY = """## What this fixes

The third adversarial review of #202 — merged as `313a105` — measured eight defects on the **merged**
kit. This lands the fixes in the review's own priority order. Every finding was re-measured before it was
fixed, and the two claims that did not survive measurement are retracted below rather than quietly
dropped.

### P0 — a broken kit could report healthy

| defect | measured before | now |
|---|---|---|
| the cross-process lock had no test | neutralising `_exclusive` left the suite at **10 passed** | `test_process_writers_do_not_fork`: 6 real OS processes, 30 rows, `broken_links == []`; removing `_exclusive` fails it |
| `driver_turn()` certified a turn it could not see | returned `held` with `driver_turn.txt` **absent**, because it read the call's arguments | clears the artifact *before* the turn, requires it after. The review's no-op mutation now gives `"driver-turn": false` |

The first row was half-right in a way worth stating. Removing `_PROCESS_LOCK` still passes — at **32
threads x 20 rows**, 640/640 rows and 0 broken links. So that lock is not under-tested; it protects
nothing measurable, because within one process the file lock already serialises the writers. It is
**kept** (the kit also runs where `fcntl` is the implementation, and one machine's `msvcrt` behaviour
does not prove another's) and **documented as an optimisation**, with the measurement in the comment.

There is deliberately **no test** for it. A test whose subject cannot fail is the defect listed as P2
below; adding one would be the same mistake twice in one branch.

### P1 — the tree described itself wrongly

- `docs/TICKET-LEDGER-LOCK.md` documented a deleted feature: `_attest()`, four refusals
  (`act-unattested`, `act-attestation-stale`, `act-attestation-unconfigured`, `act-ledger-head-moved`)
  and three acceptance tests that are not in the kit. Annotated and explained in place, not deleted.
- Five stale copies of a comment about the removed check, plus the dead blank lines they left.
- `WRITE_ROUTES` named routes the handlers do not take. Measured by calling each handler:
  `debian_transport` writes no file, `surface_admit` / `surface_admit_dual` write no file, `write_file`
  appends a row on every call. The route column now says what was measured, and `"none"` is a real value
  for the one-line delegations.

### P2 — a green run that meant nothing

- `test_every_writer_is_declared_with_a_route` asserted `set(routes) == set(MUTATING)` while
  `MUTATING = frozenset(WRITE_ROUTES)`, so that half could not fail.
- `end_to_end` asserted over a `probe_out.txt` it never cleared, so a seeded artifact made it pass while
  the probe did nothing.

### Retraction

`ac0d4a9`'s commit message claimed that removing `write_file` or `surface_admit_dual` fails the suite.
Measured, **both still returned 10 passed**. The claim was wrong. This PR does not repeat it, and the
mutation table below is what was actually measured.

### Verification

```
pytest tools/cua_devkit/test_interlock.py -q    ->  11 passed
python -m tools.cua_devkit.reproduce            ->  exit 0, "state": "held"
```

Removing `_exclusive` fails `test_process_writers_do_not_fork`; making `_write_file` a no-op makes
`reproduce` report `"driver-turn": false`. Both directions of both P0 checks were measured, not asserted.
"""


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {"schema": "popit.open-followup-pr/1", "branch": BRANCH}

    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=str(WORKTREE),
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=120)
    report["head"] = (head.stdout or "").strip()

    body_path = PROJECT / "tickets" / "FOLLOWUP-PR-BODY.md"
    body_path.write_text(BODY, encoding="utf-8")
    report["body"] = {"path": body_path.as_posix(),
                      "bytes": len(BODY.encode("utf-8"))}

    created = subprocess.run(
        ["gh", "pr", "create", "--repo", REPO, "--base", "main", "--head", BRANCH,
         "--title", "devkit: cover the real lock, and stop a green run from certifying nothing",
         "--body-file", str(body_path)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
    report["pr"] = {"exit": created.returncode, "url": (created.stdout or "").strip(),
                    "err": (created.stderr or "").strip()[:400]}
    print(f"  head: {report['head']}")
    print(f"  pr: exit={created.returncode}")
    print(f"  {report['pr']['url'] or report['pr']['err']}")

    if created.returncode == 0:
        # Let CI register, then read the checks. A PR whose CI has not run is not verified.
        import time
        url = report["pr"]["url"]
        number = url.rstrip("/").rsplit("/", 1)[-1]
        report["pr"]["number"] = number
        checks: dict = {}
        for attempt in range(18):
            time.sleep(15)
            seen = subprocess.run(["gh", "pr", "checks", number, "--repo", REPO],
                                  capture_output=True, text=True, encoding="utf-8",
                                  errors="replace", timeout=300)
            text = (seen.stdout or "") + (seen.stderr or "")
            if "pending" in text.lower() or "in_progress" in text.lower() or not text.strip():
                print(f"    waiting for CI ({attempt + 1}/18)")
                continue
            checks = {"exit": seen.returncode, "text": text[-1200:]}
            break
        report["ci"] = checks
        print(f"  ci: exit={checks.get('exit')}")
        for line in (checks.get("text") or "").splitlines()[:8]:
            print(f"    {line.strip()}")

    report["verdict"] = {
        "pr_opened": report["pr"]["exit"] == 0,
        "ci_read": bool(report.get("ci")),
        "all_checks_pass": report.get("ci", {}).get("exit") == 0,
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
    print(f"\n  pr opened: {report['verdict']['pr_opened']}  "
          f"ci pass: {report['verdict']['all_checks_pass']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/open-followup-pr.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="open-followup-pr",
                      pr_opened=report["verdict"]["pr_opened"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'open-followup-pr.json'}")
    return 0 if report["verdict"]["all_checks_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
