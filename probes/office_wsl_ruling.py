"""Record the owner's ruling that office acts may use WSL as a workspace.

The devkit's `debian.py` refuses a `/mnt/` path as `wsl-workspace-substitution`, which is a rule about
*Debian projects*: WSL must never stand in for the physical Debian machine. On 2026-12-02 the owner
ruled that as systems orchestration manager this office may run WSL as a workspace, because the
Debian machine is not a good fit for a Windows-side Vulkan renderer experiment.

A ruling that lives in a chat message is not a register. This writes it where the family looks, and
through the kit, so the row is chained and non-authoritative in the way every harness-carried act is:

  * `logs/authority/2026-12-02-office-may-use-wsl-as-workspace.jsonl` — the ruling, with the verbatim
    owner text and the scope it applies to;
  * a `ledger.record(...)` row through `Dispatch.call`, so the kit's own chain carries it.

The scope matters and is written into the row: this authorizes *office* acts (the systems
orchestration manager's own tooling and probes). It does not authorize a Debian project to answer a
Debian act from WSL, and `Debian.run` still refuses that by name.
"""
from __future__ import annotations

import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

AUTHORITY = OWN / "logs" / "authority" / "2026-12-02-office-may-use-wsl-as-workspace.jsonl"
SCHEMA = "popit.owner-ruling/1"
OWNER_TEXT = ("as the systems orchestrator manager you are allowed office acts such as running wsl "
              "as a workspace because the debian machine is not a good fit for this")
SCOPE = "office-acts"


def main() -> int:
    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)

    row = {
        "schema": SCHEMA,
        "at": "2026-12-02T05:45:00+00:00",
        "code": "office-may-use-wsl-as-workspace",
        "authority": "authoritative",
        "owner_text": OWNER_TEXT,
        "scope": SCOPE,
        "permits": [
            "office acts may run a WSL distro as a workspace",
            "office probes may read and write under /mnt/<drive>/... for office work",
            "office tooling may invoke WSL to measure the Windows host's GPU stack",
        ],
        "does_not_permit": [
            "a Debian project answering a Debian act from WSL",
            "reporting Debian work as done because WSL answered",
            "replacing the physical Debian machine with WSL as the restore target",
        ],
        "still_refused_by_kit": ["wsl-workspace-substitution (Debian.run)",
                                 "probe-reached-wsl-not-debian (Debian.probe)"],
        "reason": "the Debian machine is not a good fit for a Windows-side Vulkan renderer experiment",
    }
    row["digest"] = digest({key: value for key, value in row.items() if key != "digest"})

    AUTHORITY.parent.mkdir(parents=True, exist_ok=True)
    before = AUTHORITY.read_text(encoding="utf-8") if AUTHORITY.is_file() else ""
    if "office-may-use-wsl-as-workspace" not in before:
        with AUTHORITY.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n")

    # Also through the kit, so the ruling is in the chained ledger and not only in a side file.
    recorded = dispatch.call("ledger_record", {
        "kind": "act", "authority": "non-authoritative",
        "code": "office-may-use-wsl-as-workspace", "scope": SCOPE,
        "owner_text_digest": digest({"owner_text": OWNER_TEXT}),
        "authority_path": AUTHORITY.as_posix(),
    })
    out = OWN / "probes" / "office-wsl-ruling.json"
    report = {"schema": "popit.office-wsl-ruling/1", "authority_path": AUTHORITY.as_posix(),
              "authority_digest": row["digest"], "scope": SCOPE,
              "ledger_row": {"kind": recorded.get("kind"), "code": recorded.get("code"),
                             "digest": recorded.get("digest")},
              "state": "held"}
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"  ruling recorded: {AUTHORITY.as_posix()}")
    print(f"  digest: {row['digest']}")
    print(f"  ledger digest: {recorded.get('digest')}")
    print(f"  receipt: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
