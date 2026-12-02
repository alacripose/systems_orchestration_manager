## What this fixes

The third adversarial review of #202 — merged as `313a105` — measured eight defects on the **merged**
kit. This lands the fixes in the review's own priority order. Every finding was re-measured before it was
fixed, and the two claims that did not survive measurement are retracted below rather than quietly
dropped.

### P0 — a broken kit could report healthy

| defect | measured before | now |
|---|---|---|
| the cross-process lock had no test | neutralising `_exclusive` left the suite at **10 passed** | `test_process_writers_do_not_fork`: 6 real OS processes, 30 rows, `broken_links == []`; removing `_exclusive` fails it |
| `driver_turn()` certified a turn it could not see | returned `held` with `driver_turn.txt` **absent**, because it read the call's arguments | clears the artifact *before* the turn, requires it after. The review's no-op mutation now gives `"driver-turn": false` |

The first row was half-right in a way worth stating. Removing `_PROCESS_LOCK` still passes — at **32
threads x 20 rows**, 640/640 rows and 0 broken links. So that lock is not under-tested; it protects
nothing measurable, because within one process the file lock already serialises the writers. It is
**kept** (the kit also runs where `fcntl` is the implementation, and one machine's `msvcrt` behaviour
does not prove another's) and **documented as an optimisation**, with the measurement in the comment.

There is deliberately **no test** for it. A test whose subject cannot fail is the defect listed as P2
below; adding one would be the same mistake twice in one branch.

### P1 — the tree described itself wrongly

- `docs/TICKET-LEDGER-LOCK.md` documented a deleted feature: `_attest()`, four refusals
  (`act-unattested`, `act-attestation-stale`, `act-attestation-unconfigured`, `act-ledger-head-moved`)
  and three acceptance tests that are not in the kit. Annotated and explained in place, not deleted.
- Five stale copies of a comment about the removed check, plus the dead blank lines they left.
- `WRITE_ROUTES` named routes the handlers do not take. Measured by calling each handler:
  `debian_transport` writes no file, `surface_admit` / `surface_admit_dual` write no file, `write_file`
  appends a row on every call. The route column now says what was measured, and `"none"` is a real value
  for the one-line delegations.

### P2 — a green run that meant nothing

- `test_every_writer_is_declared_with_a_route` asserted `set(routes) == set(MUTATING)` while
  `MUTATING = frozenset(WRITE_ROUTES)`, so that half could not fail.
- `end_to_end` asserted over a `probe_out.txt` it never cleared, so a seeded artifact made it pass while
  the probe did nothing.

### Retraction

`ac0d4a9`'s commit message claimed that removing `write_file` or `surface_admit_dual` fails the suite.
Measured, **both still returned 10 passed**. The claim was wrong. This PR does not repeat it, and the
mutation table below is what was actually measured.

### Verification

```
pytest tools/cua_devkit/test_interlock.py -q    ->  11 passed
python -m tools.cua_devkit.reproduce            ->  exit 0, "state": "held"
```

Removing `_exclusive` fails `test_process_writers_do_not_fork`; making `_write_file` a no-op makes
`reproduce` report `"driver-turn": false`. Both directions of both P0 checks were measured, not asserted.
