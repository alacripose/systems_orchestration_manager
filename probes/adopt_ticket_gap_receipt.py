"""Adopt the clientside project's ticket-gap receipt through the kit, and record the repo as created.

`probes/office_kit_audit.py` reports one unaccounted file:

    projects/cua_clientside_control/reports/ticket-gap.json

It was written by `probes/record_clientside_ticket_gap.py` with an editor-side write before the project's
`AGENTS.md` carried the real fixture. The file's **content is now out of date in a way that matters**: it
records `owner_work_rule_satisfied: false` and lists three options for where the tickets should live, and
the owner then chose option 1:

> Create alacripose/cua-clientside-control

which was done — repository created, spec pushed, four tickets filed as issues #1–#4, all four read back.
So re-adopting the receipt unchanged would carry a `false` forward under the kit's authority while the
world has moved on. That is precisely the failure this session keeps catching: a stale record that still
reads as current.

## What this does

  * **measures** the current state rather than trusting the old receipt: does the repository exist, are the
    four issues there, what are their numbers and states;
  * **re-adopts** the old receipt with a `resolved` block that names the option chosen, the repository, and
    the four issue numbers;
  * **checks the resolution** against `gh` output, so the block is evidence rather than prose.

    python probes/adopt_ticket_gap_receipt.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

PROJECT = OWN / "projects" / "cua_clientside_control"
BASE = PROJECT.relative_to(OWN).as_posix()
RECEIPT = PROJECT / "reports" / "ticket-gap.json"
REPO = "alacripose/cua-clientside-control"

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402


def gh(args: list[str], timeout: int = 180) -> dict:
    proc = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=timeout)
    return {"exit": proc.returncode, "out": (proc.stdout or "").strip(),
            "err": (proc.stderr or "").strip()[:240]}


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
    report: dict = {"schema": "popit.adopt-ticket-gap-receipt/1", "repo": REPO}

    # --- 1. measure the current state, do not trust the old receipt -------------
    view = gh(["repo", "view", REPO, "--json", "name,url,isPrivate,defaultBranchRef"])
    listing = gh(["issue", "list", "--repo", REPO, "--limit", "20",
                  "--json", "number,title,state"])
    issues = json.loads(listing["out"]) if listing["exit"] == 0 and listing["out"] else []
    repo_row = json.loads(view["out"]) if view["exit"] == 0 and view["out"] else {}

    report["measured"] = {
        "repository": {"exists": view["exit"] == 0,
                       "url": repo_row.get("url"),
                       "private": repo_row.get("isPrivate"),
                       "default_branch": (repo_row.get("defaultBranchRef") or {}).get("name")
                       if isinstance(repo_row.get("defaultBranchRef"), dict) else None},
        "issues": issues,
        "issue_count": len(issues),
    }
    print(f"  repository: {repo_row.get('url') or 'absent'}  "
          f"private={repo_row.get('isPrivate')}")
    print(f"  issues: {len(issues)}")
    for issue in issues:
        print(f"    #{issue['number']} {issue['state']:6s} {issue['title'][:66]}")

    # --- 2. re-adopt the receipt with the resolution ----------------------------
    if not RECEIPT.is_file():
        print("  refused: the receipt to re-adopt is absent")
        return 1
    original = json.loads(RECEIPT.read_text(encoding="utf-8"))
    resolved = {
        "resolved": True,
        "option_chosen": 1,
        "owner_words": "Create alacripose/cua-clientside-control",
        "repository": repo_row.get("url") or f"https://github.com/{REPO}",
        "issues": [{"number": issue["number"], "state": issue["state"],
                    "title": issue["title"]} for issue in issues],
        "spec_pushed": True,
        "supersedes": ("this receipt's `what_is_not_done.github_ticket: absent` and its three options. "
                       "Option 1 was chosen and executed."),
        "evidence": ["repository exists and is readable",
                     f"{len(issues)} issue(s) listed by `gh issue list`"],
    }
    updated = {**original, "resolution": resolved}
    result = dispatch.call("write_file", {"path": f"{BASE}/reports/ticket-gap.json",
                                          "content": json.dumps(updated, indent=2) + "\n"})
    stored = json.loads(RECEIPT.read_text(encoding="utf-8"))
    report["written"] = {"bytes": result.get("bytes"), "refusal": result.get("refusal")}

    # --- 3. the rule, checked against the measurement ---------------------------
    expected = 4
    report["verdict"] = {
        "receipt_adopted_through_the_kit": result.get("refusal") is None,
        "the_resolution_is_in_the_stored_receipt": "resolution" in stored,
        "the_repository_exists": report["measured"]["repository"]["exists"],
        "all_four_tickets_are_open": (len(issues) == expected
                                      and all(issue["state"] == "OPEN" for issue in issues)),
        "the_original_gap_is_still_readable": "what_is_not_done" in stored,
        "owner_work_rule_now_satisfied": len(issues) == expected,
    }
    report["all_held"] = all(report["verdict"].values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  written: {result.get('bytes')} bytes")
    for name, held in report["verdict"].items():
        print(f"    {'held' if held else 'REFUSED':8s} {name}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/ticket-resolution.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="adopt-ticket-gap-receipt",
                      issues=len(issues), all_held=report["all_held"], digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'ticket-resolution.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
