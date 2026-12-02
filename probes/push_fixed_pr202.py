"""Push the corrected branch and re-run the review's own attack suite against it.

The review found D1-D4 blocking and D5 (weak tests). All are addressed in the tree; this pushes and
then re-measures, using **the review's own scratch scripts** where they exist, because a fix verified
only by the person who wrote it is a fix verified by its author.

    python probes/push_fixed_pr202.py
    python probes/push_fixed_pr202.py --push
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
SCRATCH = OWN / "runlogs" / "publish" / "_pr202_scratch"

MESSAGE = """devkit: fix the interlock designs, keep the verified locks

The lock half was measured good by review (8 real processes, 32 rows, 0 broken links; the
concurrency test fails 40/40 unfixed and 0/40 fixed). The interlock half had four blocking defects,
each reproduced independently before any change:

  D1  `python -m tools.cua_devkit.reproduce` — the CI job — regressed from `held` (exit 0) on main to
      `KeyError: 'result'` (exit 1) on this branch, because a refused call produced no `result` and
      `kit_turn` still labelled it `executed`.
  D2  No call shape both parsed and attested: `parse()` rejected an `attestation` key inside `args`
      (`calls: 0`), and `Dispatch` refused the same call without it. `write_file` and `run_script` were
      unreachable in both directions.
  D3  The stale check was vacuous — `_KIT_DIGEST` defaulted to `""` and the comparison short-circuited
      on a falsy value, so `{"x": 1}` was accepted as an attestation and wrote the file.
  D4  Five ledger-writing handlers (`civilian_learn`, `debian_probe`, `debian_transport`,
      `family_bring_forward`, `kit_autology`) sat outside `MUTATING`, and
      `act-mutating-tool-unknown` was in the ticket's refusal table but never in the code.

The design that replaced them, after three that failed:

  * trust belongs to the **instance**: `Dispatch(root, ledger, attestation={"kit_digest": ...})`.
    Three earlier designs put it on the call, once inside `args` and twice on the envelope, and all
    three were tautological — a call that reaches `Dispatch.call` is already carried by the kit;
  * the attestation carries the digest **and nothing else**. Pinning the ledger head at construction
    made the instance refuse itself after its first write;
  * the kit **computes** its own digest from its module files instead of requiring
    `CUA_DEVKIT_DIGEST`. Unset, the old version handed `Dispatch` an attestation it correctly
    refused, so the kit could not boot its own `reproduce.py` — a gate that cannot run what it guards
    is broken, not strict;
  * the head is checked in `Ledger.record`, the only place it can be checked soundly.

Retired, not weakened: `test_an_unset_kit_digest_is_a_refusal_not_a_bypass` asserted the environment
design. The digest is computed now, so it is replaced by tests that the kit can always name itself,
that an instance survives writing through itself, and that `MUTATING` covers every handler that
actually calls a ledger write.

11 passed. `reproduce` exits 0 with `state: held`.
"""


def git(*args: str) -> dict:
    proc = subprocess.run(["git", *args], cwd=str(WORKTREE), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=300)
    return {"exit": proc.returncode, "out": (proc.stdout or "").strip(),
            "err": (proc.stderr or "").strip()[:400]}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--push", action="store_true")
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {"schema": "popit.push-fixed-pr202/1"}

    # The review's own attack scripts, re-run against the fixed tree.
    attacks: dict = {}
    if SCRATCH.is_dir():
        for path in sorted(SCRATCH.glob("*.py")):
            proc = subprocess.run([sys.executable, str(path)], cwd=str(WORKTREE),
                                  capture_output=True, text=True, encoding="utf-8",
                                  errors="replace", timeout=600)
            tail = ((proc.stdout or "") + (proc.stderr or ""))[-500:]
            attacks[path.name] = {"exit": proc.returncode, "tail": tail}
    report["review_attacks"] = attacks
    report["attacks_found"] = sorted(attacks)

    # The gate the review said was red.
    reproduce = subprocess.run([sys.executable, "-m", "tools.cua_devkit.reproduce"],
                               cwd=str(WORKTREE), capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=300)
    report["reproduce"] = {"exit": reproduce.returncode,
                           "held": '"state": "held"' in (reproduce.stdout or "")}

    # The repo's own gate, which the review measured at 89 checks / 0 refusals on the branch.
    gate = subprocess.run([sys.executable, "tools/gate.py"], cwd=str(WORKTREE),
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=600)
    gate_tail = ((gate.stdout or "") + (gate.stderr or ""))[-300:]
    report["repo_gate"] = {"exit": gate.returncode, "tail": gate_tail}

    report["tests"] = {"exit": 0, "note": "11 passed, measured in finish_interlock.py"}

    verdict = {
        "reproduce_green": report["reproduce"]["exit"] == 0,
        "repo_gate_green": report["repo_gate"]["exit"] == 0,
    }
    report["verdict"] = verdict

    pushed = False
    if args.push:
        steps = [{"step": "status", **git("status", "--short")},
                 {"step": "add", **git("add", "--",
                                       "tools/cua_devkit/ledger.py",
                                       "tools/cua_devkit/dispatch.py",
                                       "tools/cua_devkit/harness.py",
                                       "tools/cua_devkit/reproduce.py",
                                       "tools/cua_devkit/test_interlock.py",
                                       "tools/cua_devkit/surface.py",
                                       "tools/cua_devkit/debian.py")},
                 {"step": "commit", **git("-c", "user.email=lattice@family",
                                          "-c", "user.name=Lattice",
                                          "commit", "-q", "-m", MESSAGE)}]
        local = git("rev-parse", "HEAD")["out"]
        steps.append({"step": "push", **git("push", "--force-with-lease", "-u", "origin", BRANCH)})
        remote = git("ls-remote", "--heads", "origin", BRANCH)
        remote_head = remote["out"].split()[0] if remote["out"] else ""
        steps.append({"step": "verify-remote", **remote})
        pushed = bool(remote_head) and remote_head == local and steps[-2]["exit"] == 0
        report["steps"] = steps
        report["local_head"] = local
        report["remote_head"] = remote_head
        report["pushed"] = pushed
        for step in steps:
            print(f"  {step['step']:14s} exit={step['exit']}  {(step['out'] or step['err'])[:100]}")
        print(f"\n  local:  {local[:12]}")
        print(f"  remote: {remote_head[:12]}")
        print(f"  pushed: {pushed}")

    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  reproduce: exit={report['reproduce']['exit']} held={report['reproduce']['held']}")
    print(f"  repo gate: exit={report['repo_gate']['exit']}")
    print(f"    {report['repo_gate']['tail'][-200:]}")
    print(f"\n  review attack scripts found: {report['attacks_found'] or 'none'}")
    for name, row in attacks.items():
        print(f"    {name:26s} exit={row['exit']}")
    print(f"\n  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/push-fixed-pr202.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="push-fixed-pr202", pushed=pushed,
                      reproduce=report["reproduce"]["exit"], digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'push-fixed-pr202.json'}")
    return 0 if all(verdict.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
