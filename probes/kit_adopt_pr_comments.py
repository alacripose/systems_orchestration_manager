"""Put the two PR comment files back through the kit, so the office audit accounts for every byte.

`probes/office_kit_audit.py` refused `act-outside-kit` for:

    projects/family_radio/tickets/PR-BODY-UPDATE.md
    projects/family_radio/tickets/PR-BODY-CORRECTION.md

That is correct and it is my fault. Both were written with the editor because they were authored as
comments to paste into `gh`, and the office rule is that **every write inside `projects/` goes through
`Dispatch.call`** — a file the kit did not carry is unaccounted, and the audit cannot tell an honest
editor write from a side door. The probe exemption in `AGENTS.md` covers `probes/`, not `projects/`.

The fix is not to add them to an exemption list. It is to **rewrite them through the kit**, which
records the act, and then the audit has something to account for. The content is unchanged — these are
the exact comment bodies already posted to PR #202, and the ticket's own copy is the record of what was
said, so a byte-identical rewrite is the correct repair rather than a paraphrase.

    python probes/kit_adopt_pr_comments.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
TARGETS = ("tickets/PR-BODY-UPDATE.md", "tickets/PR-BODY-CORRECTION.md")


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

    adopted = []
    for relative in TARGETS:
        path = PROJECT / relative
        if not path.is_file():
            adopted.append({"path": relative, "state": "absent"})
            continue
        content = path.read_text(encoding="utf-8")
        result = dispatch.call("write_file", {"path": f"{BASE}/{relative}", "content": content})
        adopted.append({"path": relative, "state": result.get("state", "written"),
                        "bytes": result.get("bytes"),
                        "refusal": result.get("refusal"),
                        "content_unchanged": (PROJECT / relative).read_text(encoding="utf-8")
                                             == content})

    report = {"schema": "popit.kit-adopt-pr-comments/1",
              "why": ("both files were authored with the editor, so office_kit_audit refused "
                      "act-outside-kit; a file inside projects/ must be carried by Dispatch or it is "
                      "unaccounted, and the audit cannot tell an honest editor write from a side door"),
              "adopted": adopted}
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print("  adopted through Dispatch:")
    for row in adopted:
        print(f"    {row['path']:40s} {row.get('state')}  "
              f"{row.get('bytes')} bytes  unchanged={row.get('content_unchanged')}")
    print(f"\n  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/kit-adopt-pr-comments.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="kit-adopt-pr-comments", files=len(adopted),
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'kit-adopt-pr-comments.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
