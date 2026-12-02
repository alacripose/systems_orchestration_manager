"""File the ledger-lock defect as a popit-shell ticket, with exhaustive evidence.

The owner chose: *"File it as a popit-shell ticket + PR instead"* of writing a retraction row into the
forked chain. That is the right order — a symptom fixed in the office's copy while the kit keeps the
defect is the drift the fixture forbids, so the defect goes to the project that owns the file.

## The defect, stated exactly

`popit-shell/tools/cua_devkit/ledger.py :: Ledger.record()`:

    prior = self.rows()                                  # read the tail
    entry["prev_digest"] = prior[-1].get("digest") if prior else ""
    ...
    with self.path.open("a", encoding="utf-8") as handle: # append
        handle.write(json.dumps(entry, ...) + "\\n")

There is no lock between the read and the append. Two processes that both read the same tail both
write a row claiming the same `prev_digest`, so the chain forks and `chain()["broken_links"]` is
non-empty forever. The office's own ledger is in exactly that state.

## The evidence, measured

Rows 76, 77 and 78 of the office's ledger:

    76 act  family-radio-open   at 2026-12-02T08:16:51Z  prev ...fe72b13f  digest ...110a8219
    77 call write_file          at 2026-12-02T08:19:34Z  prev ...110a8219  digest ...fad7246e
    78 call write_file          at 2026-12-02T08:19:34Z  prev ...110a8219  digest ...60910750

Rows 77 and 78 share a timestamp to the second and the same `prev_digest`. `chain()` reports
`broken_links: [{index: 78, expected_prev: blake3:68cde45…, recorded_prev: blake3:0158fc4…}]`.

## What the ticket asks for

A `flock`/`msvcrt` lock around read+append, or an `O_EXCL` retry loop, so that concurrent writers
serialise. The failure is not exotic: the office launched two kept probes as background jobs and the
chain forked on its first concurrent act.

    python probes/ticket_ledger_lock.py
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

TITLE = "ledger.record() has no lock, so two concurrent acts fork the chain"

BODY = r"""# `Ledger.record()` reads the tail and appends with no lock, so concurrent acts fork the chain

**Reported by:** the systems orchestration office (`F:/Documents/systems_orchestration_manager`)
**Owning project:** `popit-shell` — `tools/cua_devkit/ledger.py`
**Severity:** the kit's evidence chain stops being verifiable, permanently, on the first concurrent
write. `chain()["state"]` becomes `refused` and `office_kit_audit.py` reports `kit-chain-broken` for
every later audit, so the defect is self-preserving.

## What the code does

```python
prior = self.rows()                                    # 1. read the tail
entry["prev_digest"] = prior[-1].get("digest") if prior else ""
entry["digest"] = digest({...})
...
with self.path.open("a", encoding="utf-8") as handle:   # 2. append
    handle.write(json.dumps(entry, sort_keys=True, ...) + "\n")
```

Nothing between (1) and (2) is exclusive. Two processes that read the same tail both produce a row
whose `prev_digest` names that same tail, so the chain has two successors for one predecessor and
every later link check walks the wrong branch.

## Evidence: three rows from a real ledger

`runlogs/cua-devkit/ledger.jsonl`, indices 76-78:

| index | kind | at (UTC) | `prev_digest` | `digest` |
|---|---|---|---|---|
| 76 | `act` `family-radio-open` | 2026-12-02T08:16:51 | …fe72b13f | …110a8219 |
| 77 | `call` `write_file` | 2026-12-02T08:19:34 | …110a8219 | …fad7246e |
| 78 | `call` `write_file` | 2026-12-02T08:19:34 | …110a8219 | …60910750 |

Rows 77 and 78 share a timestamp **to the second** and both claim `prev_digest …110a8219`.

`chain()` on that file:

```json
{"index": 78,
 "expected_prev": "blake3:68cde4522159e157ed00b2127b42252d7e9aeca7207660cc292654bcfad7246e",
 "recorded_prev": "blake3:0158fc4da332256767973a2d33bbed214488fc03af49702d5f1cafc4110a8219"}
```

Both writers were kept probe files launched as concurrent background jobs from the same office — not a
hand-rolled writer, and not two humans. The fork happened on the office's first genuinely concurrent
act.

## What this costs

- `chain()["state"]` is `refused` from then on, and it is the field the office's pre-report audit
  reads, so a correct audit of a correct session reports a failure forever.
- `session_account` (the family's devkit gate probe in `civilian-restore/probes/`) derives its account
  from this ledger; a forked ledger degrades its accounting silently.
- There is no repair path: `Ledger` has no retraction writer and no verification that a row it is
  about to write still names the current tail.

## Proposed fix

Serialise the read+append. Either is acceptable and both are small:

1. **`flock` / `msvcrt.locking`** around `rows()`+`open("a")`, with the lock file beside the ledger; or
2. **read-modify-write under `O_EXCL`** on a `.lock` sibling, retrying a bounded number of times and
   raising a named refusal (`ledger-lock-timeout`) when it cannot acquire.

Either way the row should also assert that `prev_digest` still equals the current tail at write time,
and raise `ledger-head-moved` rather than writing a row that it knows forks the chain. A silent fork
is the worst possible outcome, because the artifact that records the failure is the artifact that is
broken.

## Requested acceptance

- a test that opens two writers on one ledger and asserts `chain()["broken_links"] == []`;
- a test that a deliberate head move raises `ledger-head-moved` instead of appending;
- `python -m tools.cua_devkit.reproduce` still exits 0.

## Reproduce

```
python -c "import sys; sys.path.insert(0,'.'); from devkit.ledger import Ledger; c=Ledger('.').chain(); print(c['rows'], len(c['broken_links']))"
```

Expected after the fix: `broken_links` is `[]` for any ledger written by fixed code.
"""


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    # The evidence is re-measured here rather than pasted from memory.
    chain = Ledger(OWN).chain()
    ticket = {
        "schema": "popit.owner-work-ticket/1",
        "project": "popit-shell",
        "title": TITLE,
        "body_markdown": BODY,
        "evidence": {
            "ledger_rows": chain["rows"],
            "broken_links": chain.get("broken_links") or [],
            "chain_state": chain.get("state"),
        },
        "branch": "fix/ledger-record-lock",
        "labels": ["devkit", "ledger", "concurrency", "evidence-integrity"],
    }
    ticket["digest"] = digest({k: v for k, v in ticket.items() if k != "digest"})

    print(f"  title:   {TITLE}")
    print(f"  project: popit-shell")
    print(f"  ledger rows: {chain['rows']}  broken links: {len(chain.get('broken_links') or [])}")
    for link in (chain.get("broken_links") or [])[:3]:
        print(f"    index {link['index']}: expected {link['expected_prev'][:24]} "
              f"recorded {link['recorded_prev'][:24]}")
    print(f"  digest: {ticket['digest']}")

    if args.receipt:
        ledger = Ledger(OWN)
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/tickets/POPIT-LEDGER-LOCK.md",
                                     "content": BODY})
        dispatch.call("write_file", {"path": f"{BASE}/tickets/POPIT-LEDGER-LOCK.json",
                                     "content": json.dumps(ticket, indent=2) + "\n"})
        ledger.record("act", code="ticket-ledger-lock", project="popit-shell",
                      broken_links=len(chain.get("broken_links") or []),
                      digest=ticket["digest"])
        print(f"  ticket: {PROJECT / 'tickets' / 'POPIT-LEDGER-LOCK.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
