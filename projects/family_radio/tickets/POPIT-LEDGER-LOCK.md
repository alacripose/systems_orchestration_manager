# `Ledger.record()` reads the tail and appends with no lock. So concurrent acts fork the chain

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
whose `prev_digest` names that same tail. So the chain has two successors for one predecessor and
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

- `chain()["state"]` is `refused` from then on. And it is the field the office's pre-report audit
  reads. So a correct audit of a correct session reports a failure forever.
- `session_account` (the family's devkit gate probe in `civilian-restore/probes/`) derives its account
  from this ledger; a forked ledger degrades its accounting silently.
- There is no repair path: `Ledger` has no retraction writer and no verification that a row it is
  about to write still names the current tail.

## Proposed fix

Serialise the read+append. Either is acceptable and both are small:

1. **`flock` / `msvcrt.locking`** around `rows()`+`open("a")`, with the lock file beside the ledger; or
2. **read-modify-write under `O_EXCL`** on a `.lock` sibling, retrying a bounded number of times and
   raising a named refusal (`ledger-lock-timeout`) when it cannot acquire.

Either way the row should also assert that `prev_digest` still equals the current tail at write time.
And raise `ledger-head-moved` rather than writing a row that it knows forks the chain. A silent fork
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
