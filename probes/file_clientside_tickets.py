"""Create the repository and file the four tickets, so the owner-work rule is actually met.

The owner chose option 1: *"Create alacripose/cua-clientside-control"*. That closes the
`owner-work-without-github-ticket` collision recorded in `reports/ticket-gap.json`, which named this as the
rule's literal reading and the largest act.

What this does, in order, and why each step is separate:

  1. **create the repository** — public, with a description naming what it refuses;
  2. **initialise it with the spec** — the `AGENTS.md` and the four ticket files that already exist in this
     office, so the repository is not an empty shell referencing documents it does not have;
  3. **file the four tickets as issues** — one per constraint, each carrying its refusal code in the title
     so the tracker reads as a refusal list rather than a wish list;
  4. **read the issues back** — a filed ticket that cannot be read is not filed. This is the half that has
     failed five times in this session in other clothes.

The repo is pushed from a real clone in `runlogs/publish/cua-clientside-control`, not from the office
directory, because the office holds the spec as evidence and does not become the project's repository.

    python probes/file_clientside_tickets.py --receipt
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

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

SPEC = OWN / "projects" / "cua_clientside_control"
BASE = SPEC.relative_to(OWN).as_posix()
CLONE = OWN / "runlogs" / "publish" / "cua-clientside-control"
REPO = "cua-clientside-control"
OWNER = "alacripose"
FULL = f"{OWNER}/{REPO}"

TICKETS = [
    ("CLIENTSIDE-1", "permission-prompt-absent",
     "A CUA act on a client application requires a user-guided permission prompt"),
    ("CLIENTSIDE-2", "focus-stolen",
     "A second cursor instance drives the client without changing its window focusing"),
    ("CLIENTSIDE-3", "non-streamed-format", "The control refuses a non-streamed format"),
    ("CLIENTSIDE-4", "probe-stale",
     "A probe signs its start and end time, and reverifies rather than reporting a stale result"),
]


def gh(args: list[str], timeout: int = 300) -> dict:
    proc = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=timeout)
    return {"exit": proc.returncode, "out": (proc.stdout or "").strip(),
            "err": (proc.stderr or "").strip()[:400]}


def git(*args: str, timeout: int = 600) -> dict:
    proc = subprocess.run(["git", *args], cwd=str(CLONE), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=timeout)
    return {"exit": proc.returncode, "out": (proc.stdout or "").strip(),
            "err": (proc.stderr or "").strip()[:400]}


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
    report: dict = {"schema": "popit.file-clientside-tickets/1", "repo": FULL}
    steps: list[dict] = []

    # --- 1. the repository -------------------------------------------------------------
    exists = gh(["repo", "view", FULL, "--json", "name"])
    if exists["exit"] == 0:
        steps.append({"step": "create", "state": "already-exists"})
        print("  repository already exists")
    else:
        created = gh(["repo", "create", FULL, "--public",
                      "--description",
                      "A clientside CUA control and renderer: permission prompts, a separate cursor, "
                      "streamed formats only, and signed probe deadlines. Four constraints, each a "
                      "named refusal."])
        steps.append({"step": "create", "exit": created["exit"],
                      "out": created["out"][:160], "err": created["err"]})
        print(f"  created: exit={created['exit']}  {created['out'][:80] or created['err'][:120]}")
        if created["exit"] != 0:
            report["steps"] = steps
            report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})
            if args.receipt:
                dispatch.call("write_file", {"path": f"{BASE}/reports/file-tickets.json",
                                             "content": json.dumps(report, indent=2) + "\n"})
            return 1

    # --- 2. seed it with the spec and push ---------------------------------------------
    if CLONE.is_dir():
        shutil.rmtree(CLONE, ignore_errors=True)
    CLONE.parent.mkdir(parents=True, exist_ok=True)
    cloned = subprocess.run(["gh", "repo", "clone", FULL, str(CLONE)],
                            capture_output=True, text=True, encoding="utf-8",
                            errors="replace", timeout=600)
    steps.append({"step": "clone", "exit": cloned.returncode,
                  "err": (cloned.stderr or "").strip()[:200]})
    if cloned.returncode != 0 or not CLONE.is_dir():
        print(f"  refused: clone failed: {(cloned.stderr or '')[:160]}")
        return 1

    # Copy the spec: AGENTS.md, decisions.json, the four ticket documents, and the receipts.
    copied = []
    for source in sorted(SPEC.rglob("*")):
        if not source.is_file():
            continue
        relative = source.relative_to(SPEC)
        target = CLONE / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        copied.append(relative.as_posix())
    steps.append({"step": "copy", "files": len(copied)})
    print(f"  copied {len(copied)} spec file(s) into the clone")

    # A README so the repository explains itself at the top level.
    readme = CLONE / "README.md"
    readme.write_text(
        "# cua_clientside_control\n\n"
        "A control surface for driving client applications, where each of the owner's four constraints is "
        "a **refusal** rather than a feature:\n\n"
        "| # | constraint | refusal code |\n|---|---|---|\n"
        "| 1 | user-guided permission prompts | `permission-prompt-absent` |\n"
        "| 2 | a separate cursor that does not change window focusing | `focus-stolen` |\n"
        "| 3 | no non-streamed format | `non-streamed-format` |\n"
        "| 4 | signed start/end deadlines, reverify on expiry | `probe-stale` |\n\n"
        "## Why it exists\n\n"
        "Driving a client with ad-hoc window control was measured and failed: five delivery attempts "
        "produced four different readings of the same composer and three retractions. An instrument that "
        "cannot report what it has done cannot be made to by trying harder inside a session.\n\n"
        "## What it replaces\n\n"
        "The nine probes marked `DISALLOWED PENDING THE CLIENT-SIDE CUA CONTROL` in the "
        "`systems_orchestration_manager` office. They are kept and are not run; when this control lands "
        "they are superseded rather than repaired.\n\n"
        "## What it is not\n\n"
        "Not a second CUA driver. The family already has one, and a second implementation beside the first "
        "is how two copies start to drift. This project owns the clientside surface and consumes the "
        "existing driver.\n\n"
        "The specification is `AGENTS.md` and `tickets/`; each ticket carries its acceptance tests.\n",
        encoding="utf-8")
    copied.append("README.md")

    git("add", "-A")
    committed = git("-c", "user.email=lattice@family", "-c", "user.name=Lattice", "commit", "-q", "-m",
                    "Initial spec: the clientside control and its four named refusals\n\n"
                    "The four constraints from the owner, each stated as what the control refuses:\n"
                    "permission-prompt-absent, focus-stolen, non-streamed-format, probe-stale.\n\n"
                    "No control code. The constraints are authorization and freshness requirements, so\n"
                    "they are specified with acceptance tests before any surface is built.")
    pushed = git("push", "-u", "origin", "HEAD")
    steps.append({"step": "commit", "exit": committed["exit"]})
    steps.append({"step": "push", "exit": pushed["exit"], "err": pushed["err"]})
    print(f"  commit: exit={committed['exit']}  push: exit={pushed['exit']}")

    # --- 3. file the four tickets -------------------------------------------------------
    filed = []
    for ticket_id, refusal, title in TICKETS:
        source = SPEC / "tickets" / f"{ticket_id}.md"
        body = (source.read_text(encoding="utf-8") if source.is_file()
                else f"# {ticket_id}\n\n{title}\n\nRefusal code: `{refusal}`\n")
        created = gh(["issue", "create", "--repo", FULL,
                      "--title", f"{ticket_id} [{refusal}] {title}",
                      "--body", body])
        number = created["out"].rstrip("/").rsplit("/", 1)[-1] if created["exit"] == 0 else None
        filed.append({"ticket": ticket_id, "refusal": refusal, "number": number,
                      "exit": created["exit"], "err": created["err"]})
        print(f"  filed {ticket_id:14s} #{number}  exit={created['exit']}")
    report["filed"] = filed

    # --- 4. read them back: a filed ticket that cannot be read is not filed -------------
    listed = gh(["issue", "list", "--repo", FULL, "--limit", "20", "--json", "number,title,state"])
    issues = json.loads(listed["out"]) if listed["exit"] == 0 and listed["out"] else []
    report["readback"] = {"exit": listed["exit"], "issues": issues}
    print(f"  readback: {len(issues)} issue(s)")
    for issue in issues:
        print(f"    #{issue['number']} {issue['state']:6s} {issue['title'][:78]}")

    report["steps"] = steps
    report["copied"] = copied
    report["verdict"] = {
        "repository_created": gh(["repo", "view", FULL, "--json", "name"])["exit"] == 0,
        "spec_pushed": pushed["exit"] == 0,
        "tickets_filed": sum(1 for row in filed if row["number"]),
        "tickets_readable": len(issues),
        "owner_work_rule_satisfied": (sum(1 for row in filed if row["number"]) == len(TICKETS)
                                     and len(issues) >= len(TICKETS)),
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  repository: {FULL}")
    print(f"  tickets filed: {report['verdict']['tickets_filed']}/{len(TICKETS)}  "
          f"readable: {report['verdict']['tickets_readable']}")
    print(f"  owner-work rule satisfied: {report['verdict']['owner_work_rule_satisfied']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/file-tickets.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="file-clientside-tickets",
                      satisfied=report["verdict"]["owner_work_rule_satisfied"],
                      digest=report["digest"])
        print(f"  receipt: {SPEC / 'reports' / 'file-tickets.json'}")
    return 0 if report["verdict"]["owner_work_rule_satisfied"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
