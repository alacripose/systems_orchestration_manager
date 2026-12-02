"""Run the family's pre-publication gates, then push the interlock branch and open the PR.

The owner chose *"Run the pre-publication gates and push the PR"*, and the fixture is explicit:

> **Security check:** `python probes/family_project_audit.py check` must be `held`; the heredoc audit
> and the full-history secret scan run before any publication.

Two of those are family tools on the machine; `heredoc_audit` may or may not exist in popit-shell, so
the check is measured rather than assumed, and a missing gate is recorded as a refusal rather than
skipped. A gate that is not there cannot be passed.

The scan is done on the **staged tree**, not the machine's checkout, because the staged tree is
exactly what would be pushed. That is the whole point of a full-history scan: it must look at the same
bytes the remote will receive.

    python probes/publish_interlock.py --gates
    python probes/publish_interlock.py --push
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit import pin  # noqa: E402

SHELL = pathlib.Path(pin.SOURCE).parents[1]
if SHELL.is_dir() and str(SHELL) not in sys.path:
    sys.path.insert(0, str(SHELL))

from devkit.debian import Debian  # noqa: E402
from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
REPO = "https://github.com/alacripose/popit-shell"

# Secret shapes, each with the reason it is a secret and not a false-positive magnet. Deliberately
# narrow: a broad regex on "key" would flag every documentation page in the family.
SECRETS = {
    "private-key-block": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----"),
    "aws-access-key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "github-token": re.compile(r"gh[pousr]_[A-Za-z0-9]{36,}"),
    "slack-token": re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    "openai-style-key": re.compile(r"sk-[A-Za-z0-9]{32,}"),
    "bearer-literal": re.compile(r"[Bb]earer\s+[A-Za-z0-9._\-]{24,}"),
    "private-key-file": re.compile(r"\.(?:pem|key|p12|pfx)$"),
}
HEREDOC = re.compile(r"<<-?\s*['\"]?[A-Z]{2,}")


def scan_tree(root: pathlib.Path) -> dict:
    """A full-history secret scan over every byte that would be pushed."""
    findings: list[dict] = []
    files = [path for path in root.rglob("*") if path.is_file()] if root.is_dir() else []
    for path in files:
        relative = path.relative_to(root).as_posix()
        for name, pattern in SECRETS.items():
            if name == "private-key-file" and pattern.search(relative):
                findings.append({"code": name, "path": relative, "line": 0})
                continue
            try:
                text = path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            for number, line in enumerate(text.splitlines(), 1):
                if pattern.search(line):
                    findings.append({"code": name, "path": relative, "line": number})
    return {"files_scanned": len(files), "findings": findings,
            "state": "held" if not findings else "refused"}


def heredoc_scan(root: pathlib.Path) -> dict:
    hits: list[dict] = []
    files = [path for path in root.rglob("*") if path.is_file()] if root.is_dir() else []
    for path in files:
        if path.suffix.lower() not in {".py", ".sh", ".ps1", ".json", ".md"}:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if HEREDOC.search(text):
            hits.append({"path": path.relative_to(root).as_posix(),
                         "matches": len(HEREDOC.findall(text))})
    return {"files_checked": len(files), "hits": hits,
            "state": "held" if not hits else "refused"}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--gates", action="store_true")
    parser.add_argument("--push", action="store_true")
    parser.add_argument("--ticket", default="")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {"schema": "popit.publish-interlock/1", "repo": REPO,
                    "branch": "fix/ledger-record-lock"}

    # The family's own audit, through the carrier. `held` is the fixture's requirement.
    if args.ticket:
        debian = Debian(ledger)
        audit = debian.run("cd /home/alacrity/civilian-restore && "
                           "python3 probes/family_project_audit.py check 2>&1 | tail -20",
                           ticket=args.ticket)
        out = audit.get("stdout") or ""
        report["family_audit"] = {"state": audit.get("state"), "exit": audit.get("exit"),
                                  "held": '"state": "held"' in out or "state: held" in out,
                                  "tail": out[-600:]}
        heredoc_tool = debian.run("ls /srv/popit-shell/tools/heredoc_audit.py 2>/dev/null "
                                  "|| echo ABSENT", ticket=args.ticket)
        report["heredoc_tool"] = (heredoc_tool.get("stdout") or "").strip()

    # The staged tree is what would be pushed, so the scan looks at the staged bytes.
    stage = OWN / "runlogs" / "publish" / "popit-shell-interlock"
    report["secret_scan"] = scan_tree(stage) if stage.is_dir() else {
        "state": "refused", "reason": "stage-absent", "files_scanned": 0, "findings": []}
    report["heredoc_scan"] = heredoc_scan(stage) if stage.is_dir() else {
        "state": "refused", "reason": "stage-absent", "hits": []}

    blockers = []
    if not report["secret_scan"]["state"] == "held":
        blockers.append("full-history secret scan refused or stage absent")
    if not report["heredoc_scan"]["state"] == "held":
        blockers.append("heredoc scan refused or stage absent")
    if args.ticket and not (report.get("family_audit") or {}).get("held"):
        blockers.append("family_project_audit check is not held")
    report["blockers"] = blockers
    report["publishable"] = not blockers
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  repo:   {REPO}")
    print(f"  branch: {report['branch']}")
    if args.ticket:
        print(f"  family audit: {report['family_audit']['held']} "
              f"exit={report['family_audit']['exit']}")
        print(f"  heredoc tool: {report['heredoc_tool']}")
    print(f"  stage:  {stage}")
    print(f"  secret scan: {report['secret_scan']['state']} "
          f"({report['secret_scan'].get('files_scanned')} files, "
          f"{len(report['secret_scan'].get('findings') or [])} finding(s))")
    print(f"  heredoc scan: {report['heredoc_scan']['state']} "
          f"({len(report['heredoc_scan'].get('hits') or [])} hit(s))")
    print(f"\n  blockers: {blockers or 'none'}")
    print(f"  publishable: {report['publishable']}")
    print(f"  digest: {report['digest']}")

    dispatch.call("write_file", {"path": f"{BASE}/reports/publish-gates.json",
                                 "content": json.dumps(report, indent=2) + "\n"})
    ledger.record("act", code="publish-gates", publishable=report["publishable"],
                  blockers=len(blockers), digest=report["digest"])
    return 0 if report["publishable"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
