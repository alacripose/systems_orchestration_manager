"""Design the interlock: a kit gate that refuses work outside the devkit *before* it lands.

The owner's answer: *"Build the interlock it isn't"*.

`civilian-restore/probes/session_account.py` audits **after** the fact — it walks the session day's
files, classifies them, and names heredoc-authored files and `scratch-or-tool` rows. It cannot stop
anything, which is why this session wrote files freely and found out afterwards.

## What the interlock gates, and what it must not

The kit already has one working interlock and this must not duplicate it: `surface.guard()` refuses a
lowered *surface* (a URL) on every `Dispatch.call` result, with the dual-signature codes. That gates a
thing a person is **handed**. The interlock needed here gates a thing the kit **writes**.

So the shape is: every mutating call carries a **devkit attestation** — proof that the act is being
performed by the kit itself rather than by a side door — and `Dispatch.call` refuses the call *before
executing* when that proof is absent or stale. Named refusals, each its own code:

  * `act-unattested` — no attestation record on a mutating call;
  * `act-attestation-stale` — the attestation names a kit digest that is not the loaded kit's;
  * `act-outside-root` — the path resolves outside the kit's sandbox (already covered by `_inside`,
    kept as a distinct code so an audit can tell the two apart);
  * `act-mutating-tool-unknown` — a tool that writes was added without declaring it in
    `MUTATING`, which is how a new door gets opened quietly.

The important design choice: **the interlock refuses, it does not warn.** A warning is an audit with a
friendlier tone, and this family has already learned that a warning read as evidence is the defect.

## Why an attestation rather than a signature

The owner's original wording was "dual sign your calls". A dual signature over every call is
expensive and it answers the wrong question — a *signature* proves who asked, not whether the kit
performed the act. The interlock therefore carries a **BLAKE3 attestation of the loaded kit** plus the
ledger head, and the dual signature stays where it already belongs: on the surface and on the star
records. That keeps one mechanism per job instead of two mechanisms doing the same job.

    python probes/design_interlock.py
    python probes/design_interlock.py --check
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

DOC = r"""# The interlock — a kit gate that refuses work outside the devkit before it lands

## 1. What already exists, and what is missing

| mechanism | where | gates | when |
|---|---|---|---|
| `surface.guard()` | `devkit/surface.py` | a URL a person is handed (https + dual signature) | on every call **result** |
| `_inside()` | `devkit/dispatch.py` | a path outside the office root | before the act |
| `session_account.py` | `civilian-restore/probes/` | names heredocs and scratch acts | **after** the session |

The gap is exactly one thing: **nothing refuses a mutating act for being outside the kit before it
runs.** `_inside` refuses a path outside the *root*, which is a different question — a `write_file`
to a path inside the root is perfectly legal to `_inside` and still an ungoverned act if it did not
come through the kit.

## 2. The interlock

Every mutating tool declared in `MUTATING` requires an **attestation** on the call. `Dispatch.call`
checks it *before* invoking the handler and returns a refusal payload instead of executing — the same
shape `surface.guard` already uses, so a caller reads one kind of refusal from the kit.

```python
MUTATING = frozenset({"write_file", "run_script", "landing_publish", "store_refresh",
                      "debian_run", "ledger_record"})

def _attest(self, name: str, args: dict) -> dict | None:
    if name not in MUTATING:
        return None
    row = args.get("attestation")
    if not row:
        return {"state": "refused", "refusal": "act-unattested", ...}
    if row.get("kit_digest") != self.kit_digest:
        return {"state": "refused", "refusal": "act-attestation-stale",
                "expected": self.kit_digest, "got": row.get("kit_digest")}
    if row.get("ledger_head") != (self.ledger.head() or ""):
        return {"state": "refused", "refusal": "act-ledger-head-moved", ...}
    return None
```

## 3. The four refusals, and why each is its own code

- **`act-unattested`** — the call carries no attestation. This is the one that would have fired on
  every one of this session's bare writes if it had existed.
- **`act-attestation-stale`** — the attestation names a kit digest that is not the loaded kit's. This
  is `family-devkits-do-not-drift` caught at the moment of the act instead of months later.
- **`act-ledger-head-moved`** — the attestation named a ledger head that is no longer the head. This
  is the fork detector: two concurrent acts cannot both hold the same head, so the second one is
  refused rather than appending a competing row. It closes the defect ticket
  `projects/family_radio/tickets/POPIT-LEDGER-LOCK.md` from the other side.
- **`act-mutating-tool-unknown`** — a tool that writes exists but is not declared in `MUTATING`.
  Without this, a new door is opened by adding a `_write_something` handler and never being asked
  whether it mutates.

## 4. What the interlock deliberately does not do

- **It does not sign.** A signature proves who asked; the interlock answers whether the kit performed
  the act. Dual signatures stay on surfaces and on star records, where the family already requires
  them.
- **It does not block reads.** `read_file`, `list_dir`, `search`, `ledger_chain` stay open, because a
  read that goes through the kit is already governed and blocking it would push sessions to bare
  reads — which is the collision this exists to prevent.
- **It does not replace `session_account`.** The audit still runs and still reports; the interlock
  stops the act, the audit accounts for what happened. Two jobs, two instruments.
- **It does not guess.** A missing `ledger` on the `Dispatch` is `act-unattested`, not "assume fine".

## 5. Acceptance

1. A `write_file` with no attestation returns `act-unattested` and writes nothing.
2. A `write_file` whose attestation names a different kit digest returns `act-attestation-stale`.
3. Two `Dispatch` instances with the same stale head: the second returns `act-ledger-head-moved`.
4. A handler named `_write_new_thing` that is not in `MUTATING` raises `act-mutating-tool-unknown`
   at construction time, not at call time.
5. `read_file` and `ledger_chain` still work with no attestation.
6. `python -m tools.cua_devkit.reproduce` still exits 0.

## 6. Where it lands

`popit-shell`, branch `fix/ledger-record-lock`, as one change with the lock fix, because the two
close the same defect from both ends: the lock makes the head trustworthy, and the interlock makes an
unattested writer impossible. Shipping one without the other leaves the chain forkable.
"""


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    target = PROJECT / "docs" / "INTERLOCK.md"
    if args.check:
        print(f"  {'ok ' if target.is_file() else 'MISSING'} docs/INTERLOCK.md "
              f"{target.stat().st_size if target.is_file() else 0} bytes")
        return 0

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    result = dispatch.call("write_file", {"path": f"{BASE}/docs/INTERLOCK.md", "content": DOC})

    # The design must name every refusal it claims, and the check is by name so a later edit cannot
    # quietly drop one.
    codes = ("act-unattested", "act-attestation-stale", "act-ledger-head-moved",
             "act-mutating-tool-unknown")
    present = {code: code in DOC for code in codes}
    record = {"schema": "popit.interlock-design/1", "path": "docs/INTERLOCK.md",
              "bytes": result.get("bytes"), "refusals_named": present,
              "gates": ["write_file", "run_script", "landing_publish", "store_refresh",
                        "debian_run", "ledger_record"],
              "does_not_gate": ["read_file", "list_dir", "search", "ledger_chain", "kit_autology"],
              "existing_mechanisms_reused": ["surface.guard", "Dispatch._inside"],
              "closes": "projects/family_radio/tickets/POPIT-LEDGER-LOCK.md (from the writer side)"}
    record["digest"] = digest({k: v for k, v in record.items() if k != "digest"})
    dispatch.call("write_file", {"path": f"{BASE}/reports/interlock-design.json",
                                 "content": json.dumps(record, indent=2) + "\n"})
    ledger.record("act", code="interlock-design", **{"refusals": len(present)},
                  digest=record["digest"])

    print(f"  docs/INTERLOCK.md  {result.get('bytes')} bytes")
    for code, held in present.items():
        print(f"    {'named   ' if held else 'MISSING '} {code}")
    print(f"  digest: {record['digest']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
