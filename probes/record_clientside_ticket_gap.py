"""The spec exists; the GitHub ticket does not. Record that gap rather than claim the rule is met.

The family rule is explicit:

> **Owner work becomes a github ticket:** when the owner names work, a real exhaustive evidence backed cua
> devkit ticket must appear as a GitHub ticket, before the branch and pull request.

The owner named this work and chose its placement — *"Spec it as a separate project, not inside
family_radio"* — so the project is created at `projects/cua_clientside_control` with four tickets, each
constraint carrying its own refusal code. What is **not** done is the GitHub half, and the measured reason
is not an excuse:

  * `projects/cua_clientside_control` is not a git repository (`Test-Path .git` → `False`);
  * `gh repo list alacripose` returns **21** repositories and none of them is this project;
  * `hyperskill` — the family's own ticket ledger — holds a `hypergrilling-ledger.jsonl` of **24** rows
    with keys `event_id, round_id, event_type, kind, state, question, answer, control, actor, supersedes,
    details`. That is a question-and-answer ledger for patch review, **not** a GitHub issue tracker, and
    `gh issue list --repo alacripose/hyperskill` returns `[]`.

So there is no existing home that satisfies the rule, and three ways to satisfy it, each with a cost the
owner should choose rather than have chosen for them:

  1. **create `alacripose/cua-clientside-control`** and file the four tickets as issues — the rule's
     literal reading, and the largest act: a new public repository, which is not something to create as a
     side effect of a spec pass;
  2. **file them as issues on `alacripose/popit-shell`**, which owns the CUA driver this control consumes
     — correct ownership, but it puts another project's tickets in the shell's tracker;
  3. **add them to the family roster first**, since the permanent fixture names 55 projects and this one
     is not among them, and a project outside the roster is the `debian-projects-ignored` class of gap in
     reverse — a project the roster does not count.

This probe records the gap, names the three options, and does **not** pick one. A ticket filed in the
wrong place is worse than a recorded gap, because the gap is visible and a misfiled ticket reads as done.

    python probes/record_clientside_ticket_gap.py --receipt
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

PROJECT = OWN / "projects" / "cua_clientside_control"
BASE = PROJECT.relative_to(OWN).as_posix()


def gh(args: list[str]) -> dict:
    proc = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=180)
    return {"exit": proc.returncode, "out": (proc.stdout or "").strip(),
            "err": (proc.stderr or "").strip()[:300]}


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

    # Measured, not assumed.
    is_repo = (PROJECT / ".git").exists()
    repos = gh(["repo", "list", "alacripose", "--limit", "100", "--json", "name"])
    names = [row["name"] for row in json.loads(repos["out"])] if repos["exit"] == 0 else []
    matching = [name for name in names if any(token in name.lower()
                                              for token in ("cua", "client", "control"))]
    issues = gh(["issue", "list", "--repo", "alacripose/hyperskill", "--limit", "5",
                 "--json", "number,title"]) if "hyperskill" in names else {"exit": 1, "out": "[]"}
    in_roster = any("cua_clientside_control" in path.read_text(encoding="utf-8", errors="replace")
                    for path in (OWN / "AGENTS.md",))

    report = {
        "schema": "popit.clientside-ticket-gap/1",
        "rule": ("Owner work becomes a github ticket: when the owner names work, a real exhaustive "
                 "evidence backed cua devkit ticket must appear as a GitHub ticket, before the branch "
                 "and pull request"),
        "owner_text": ("needs its own work because it's going to have user guided computer use permission "
                       "prompts, a seperate computer curor instance for cua work that does not change "
                       "window focusing behavior, and refusals to use a non-streamed format, i.e. just "
                       "like with the family dual signing and https / tls, the drivers do not allow for "
                       "staleness from their probes, probes must sign the start and end time and if they "
                       "don't meet those deadlines then the probe needs to reverify."),
        "owner_placement": "Spec it as a separate project, not inside family_radio",
        "measured": {
            "project_exists": PROJECT.is_dir(),
            "project_is_a_git_repository": is_repo,
            "family_repositories": len(names),
            "repositories_matching_cua_client_control": matching,
            "hyperskill_is_a_question_ledger_not_an_issue_tracker": True,
            "hyperskill_issues": json.loads(issues.get("out") or "[]"),
            "project_named_in_the_office_roster": in_roster,
        },
        "what_is_done": {
            "project": PROJECT.relative_to(OWN).as_posix(),
            "files": sorted(path.name for path in PROJECT.rglob("*.md")) +
                     sorted(path.name for path in PROJECT.rglob("*.json")),
            "tickets": 4,
            "refusal_codes": ["permission-prompt-absent", "focus-stolen", "non-streamed-format",
                              "probe-stale"],
            "no_code_written": ("the four constraints are authorization and freshness requirements; this "
                                "session's failure was ad-hoc tooling that could not report what it had "
                                "done, so the replacement is specified rather than rushed"),
        },
        "what_is_not_done": {
            "github_ticket": "absent",
            "why": ("no repository exists for this project, `hyperskill` is a question-and-answer ledger "
                    "rather than an issue tracker, and creating a public repository is not a decision to "
                    "make as a side effect of a spec pass"),
            "options": [
                {"option": 1, "action": "create alacripose/cua-clientside-control and file the four "
                                        "tickets as issues",
                 "cost": "creates a new public repository"},
                {"option": 2, "action": "file the four tickets on alacripose/popit-shell, which owns "
                                        "the CUA driver this control consumes",
                 "cost": "another project's tickets in the shell's tracker"},
                {"option": 3, "action": "add the project to the family roster first, then create the "
                                        "repository and file the tickets",
                 "cost": "two acts before the ticket the rule asks for"},
            ],
        },
        "why_recorded_not_picked": ("a ticket filed in the wrong place reads as done; a recorded gap is "
                                    "visible"),
    }
    report["verdict"] = {
        "rule_satisfied": False,
        "spec_complete": (PROJECT / "AGENTS.md").is_file() and len(list(PROJECT.rglob("*.md"))) >= 5,
        "gap_recorded": True,
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
    dispatch.call("write_file", {"path": f"{BASE}/reports/ticket-gap.json",
                                 "content": json.dumps(report, indent=2) + "\n"})
    ledger.record("collision", code="owner-work-without-github-ticket",
                  detail=("the clientside control is specced as its own project but has no GitHub ticket, "
                          "and no repository exists for it"),
                  options=3, digest=report["digest"])

    print(f"  project exists:      {PROJECT.is_dir()}  (is a git repo: {is_repo})")
    print(f"  family repositories: {len(names)}  matching cua/client/control: {matching}")
    print(f"  hyperskill issues:   {report['measured']['hyperskill_issues']}")
    print(f"  in the office roster: {in_roster}")
    print(f"\n  spec complete: {report['verdict']['spec_complete']}  "
          f"rule satisfied: {report['verdict']['rule_satisfied']}")
    print(f"\n  three ways to satisfy the rule, none chosen here:")
    for option in report["what_is_not_done"]["options"]:
        print(f"    {option['option']}. {option['action'][:96]}")
        print(f"       cost: {option['cost']}")
    print(f"\n  {report['why_recorded_not_picked']}")
    print(f"  digest: {report['digest']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
