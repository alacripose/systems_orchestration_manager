# The interlock — a kit gate that refuses work outside the devkit before it lands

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
- **`act-ledger-head-moved`** — the attestation named a ledger head that is no longer the head.
- This is the fork detector: two concurrent acts cannot both hold the same head.
- So the second one is refused rather than appending a competing row.
- It closes the defect ticket `projects/family_radio/tickets/POPIT-LEDGER-LOCK.md` from the other side.
- **`act-mutating-tool-unknown`** — a tool that writes exists but is not declared in `MUTATING`.
  Without this, a new door is opened by adding a `_write_something` handler and never being asked
  whether it mutates.

## 4. What the interlock deliberately does not do

- **It does not sign.**
- A signature proves who asked;
- the interlock answers whether the kit performed the act.
- Dual signatures stay on surfaces and on star records, where the family already requires them.
- **It does not block reads.** `read_file`, `list_dir`, `search`, `ledger_chain` stay open, because a
  read that goes through the kit is already governed and blocking it would push sessions to bare
  reads — which is the collision this exists to prevent.
- **It does not replace `session_account`.**
- The audit still runs and still reports;
- the interlock stops the act, the audit accounts for what happened.
- Two jobs, two instruments.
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

`popit-shell`, branch `fix/ledger-record-lock`, as one change with the lock fix, because the two close the same defect from both ends: the lock makes the head trustworthy. And the interlock makes an unattested writer impossible. Shipping one without the other leaves the chain forkable.