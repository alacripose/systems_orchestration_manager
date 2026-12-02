"""Decide the dispatch.py relationship by digest, not by a truncated text diff.

The text diff said `+66 -2 in 4 hunks` but the verdict came back *"unknown — the machine copy was not
readable in full"*, because the reassembly was 6,321 of 6,468 bytes: the driver trims trailing
whitespace per response, the same loss that broke the earlier module transfer. So the diff is a
**truncated** diff and the honest verdict is *don't decide from it*.

The measurement that does not need the bytes on this side is a **digest comparison on the machine**.
`baseline` is `main`'s committed content at the commit that introduced the file (`0e12f79`), and the
question "is the machine's copy main-plus-edits, or an unpushed commit" is answered by asking the
machine whether its copy equals any committed version — which a sha256 taken **there** answers exactly.

Three digests, all computed on the machine:

    sha256 of the machine's dispatch.py
    sha256 of main's dispatch.py, written to a temp file on the machine for the comparison
    sha256 of the file at the commit that first landed it

If the machine's digest matches main's, they are identical and there is nothing to reconcile. If it
matches the older commit, the machine is running stale code. If it matches neither, the content exists
only on the machine — which is *maximally* unpushed, and is the case `reports/kit-tracking-gap.json`
already established for three other files.

    python probes/reconcile_dispatch_digest.py --ticket <ticket> --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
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
WORKTREE = OWN / "runlogs" / "publish" / "popit-shell-worktree"
RELATIVE = "tools/cua_devkit/dispatch.py"
MACHINE_PATH = f"/srv/popit-shell/{RELATIVE}"
BASE_REF = "0e12f79"       # the commit that first landed the file


def git(*args: str) -> str:
    proc = subprocess.run(["git", *args], cwd=str(WORKTREE), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=300)
    return (proc.stdout or "").strip() if proc.returncode == 0 else ""


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ticket", default="")
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    if not args.ticket:
        print("  a ticket is required; run probes/axis_ticket.py first")
        return 2

    ledger = Ledger(OWN)
    debian = Debian(ledger)

    # The three versions this side, written to the machine as files so its own sha256 speaks.
    versions = {
        "main": git("show", f"main:{RELATIVE}"),
        "branch": git("show", f"HEAD:{RELATIVE}"),
        f"base_{BASE_REF}": git("show", f"{BASE_REF}:{RELATIVE}"),
    }
    digests: dict[str, str] = {}
    for name, text in versions.items():
        if not text:
            continue
        staging = OWN / "runlogs" / "publish" / f"dispatch-{name}.py"
        staging.parent.mkdir(parents=True, exist_ok=True)
        staging.write_bytes(text.encode("utf-8"))
        # base64 the content over so nothing is trimmed in transit, then write it on the machine.
        import base64
        payload = base64.b64encode(text.encode("utf-8")).decode("ascii")
        target = f"/tmp/dispatch-{name}.py"
        run = debian.run(f"printf '%s' '{payload}' | base64 -d > {target} && "
                         f"sha256sum {target} | cut -d' ' -f1", ticket=args.ticket)
        out = (run.get("stdout") or "").strip().splitlines()
        digests[name] = out[-1].strip() if out else ""

    # And the machine's own copy.
    own = debian.run(f"sha256sum {MACHINE_PATH} | cut -d' ' -f1; "
                     f"wc -c < {MACHINE_PATH}", ticket=args.ticket)
    lines = [line.strip() for line in (own.get("stdout") or "").splitlines() if line.strip()]
    machine_digest = lines[0] if lines else ""
    machine_bytes = lines[1] if len(lines) > 1 else ""

    matches = [name for name, value in digests.items() if value and value == machine_digest]

    report = {
        "schema": "popit.reconcile-dispatch-digest/1",
        "relative": RELATIVE,
        "machine": {"path": MACHINE_PATH, "sha256": machine_digest, "bytes": machine_bytes},
        "versions": digests,
        "matches": matches,
        "why_digest_not_text": (
            "the text diff reassembled 6321 of 6468 bytes because the driver trims trailing whitespace "
            "per response, so a diff of it is a truncated diff; a sha256 taken on the machine needs no "
            "transfer and cannot be trimmed"),
    }

    if matches == ["main"]:
        relationship = "identical to main"
    elif not matches:
        relationship = "exists only on the machine — maximally unpushed"
    elif "main" in matches:
        relationship = "identical to main"
    else:
        relationship = f"matches an old commit ({', '.join(matches)}); the machine runs stale code"

    report["verdict"] = {
        "relationship": relationship,
        "matches": matches,
        "recommendation": {
            "identical to main": "nothing to reconcile",
            "exists only on the machine — maximally unpushed": (
                "the machine's dispatch.py is not any committed version, so main cannot be 'behind' it: "
                "the file's content was never in the repository. The branch's commit is therefore the "
                "addition, and keeping it unmodified was right — there is no older version to merge "
                "against."),
        }.get(relationship, "read the diff before applying anything"),
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"  {RELATIVE}")
    print(f"  machine: {machine_digest[:24]}  {machine_bytes} bytes")
    print(f"\n  versions, hashed by the machine:")
    for name, value in digests.items():
        mark = "  <-- MATCHES THE MACHINE" if value == machine_digest else ""
        print(f"    {name:16s} {value[:24]}{mark}")
    print(f"\n  RELATIONSHIP: {relationship}")
    print(f"  {report['verdict']['recommendation']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/reconcile-dispatch-digest.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="reconcile-dispatch-digest", relationship=relationship,
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'reconcile-dispatch-digest.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
