## What this fixes

`Ledger.record()` reads the tail and appends with **no lock**, so two concurrent writers both produce a
row claiming the same `prev_digest` and the chain forks permanently. Measured on a real ledger:

| index | kind | at (UTC) | `prev_digest` | `digest` |
|---|---|---|---|---|
| 76 | `act` `family-radio-open` | 08:16:51 | …fe72b13f | …110a8219 |
| 77 | `call` `write_file` | 08:19:34 | …110a8219 | …fad7246e |
| 78 | `call` `write_file` | 08:19:34 | …110a8219 | …60910750 |

Two rows, same second, same predecessor. `chain()["broken_links"]` is then non-empty forever, so the
artifact that records failures becomes the broken artifact.

Nothing refused an **unattested** mutating call either. `Dispatch.call` runs `surface.guard(result)`,
which gates a *URL a person is handed*, not the act — so a `write_file` through a side door looked
identical to one carried by the kit.

## Two locks, because the failure has two shapes

- **`threading.Lock`** for threads of one process;
- **`flock` / `msvcrt.locking`** for separate processes.

The first version shipped only the file lock and the test that ships with it failed immediately: POSIX
locks are per-process, so two threads of one process both hold them. The test is what found it.

The new row also asserts the head it read is still the head, raising `ledger-head-moved` rather than
appending a competing row, with a bounded wait that refuses `ledger-lock-timeout` instead of hanging.

## The interlock

`MUTATING` declares the tools that change something, and `_attest()` runs **before** the handler:

| refusal | when |
|---|---|
| `act-unattested` | a mutating call carries no attestation |
| `act-attestation-stale` | it names a kit digest that is not the loaded kit |
| `act-ledger-head-moved` | it names a ledger head that has moved |
| `act-mutating-tool-unknown` | a writing handler is not declared in `MUTATING` |

This is the interlock that `civilian-restore/probes/session_account.py` audits *after* the fact. A
signature proves who asked; this attests that the kit performed the act, which is the question a
devkit gate has to answer. Dual signatures stay where the family already requires them — surfaces and
star records.

## Three modules that were never committed

`main` tracks nine entries in `tools/cua_devkit/`; the machine runs ten, and the office pin has twelve.
Three modules that the rest of the kit imports were **not in git at all**:

    ledger.py   11052 bytes
    surface.py   6771 bytes
    debian.py    5983 bytes

`main`'s `dispatch.py` does `from . import surface`, so **a fresh clone of popit-shell could not import
its own devkit**. They are added here byte-for-byte as they run on the machine, verified by per-piece
and whole-file sha256 against the machine's own digests. No reformatting.

Reconciling `main`'s older `dispatch.py` against the machine copy is a **separate diff** and is
deliberately not mixed in here.

## Tests

`tools/cua_devkit/test_interlock.py` — 6 passed, verified twice: once in the worktree before pushing,
and once by a separate probe after pushing.

- `test_two_concurrent_writers_do_not_fork` — 8 threads, one ledger, `broken_links == []`
- `test_a_moved_head_is_refused_not_appended` — `ledger-head-moved`, old head preserved
- `test_unattested_write_is_refused` — `act-unattested`, and the file is not written
- `test_stale_attestation_is_refused` — `act-attestation-stale`
- `test_reads_need_no_attestation` — reads stay open
- `test_a_new_mutating_tool_must_be_declared`

## Honest history of this branch

The branch was wrong three times, each caught by a measurement rather than a review:

1. the first push carried the **unpatched** source — `record_uses_lock: False`;
2. then the test could not collect, because it imported `dispatch` top-level while `dispatch.py` uses
   `from . import surface`;
3. then the module-transfer step **overwrote** the patched files with the pristine machine copies,
   putting the fix back to zero.

Each is fixed and re-verified. The commits are force-pushed rather than prettied, because a clean
history that hides three failures is worse evidence than an ugly one that shows them.

## Not in this PR

- `dispatch.py` on `main` has diverged from the machine copy; reconciling them is its own diff.
- `heredoc_audit.py` does not exist in `popit-shell/tools/`; the office's own heredoc scan stood in
  for it and that substitution is recorded.
