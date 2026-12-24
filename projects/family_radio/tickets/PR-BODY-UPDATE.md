## Review: four blocking defects found, all fixed and re-measured

An adversarial review of the first push found four blockers. All were reproduced independently before
any code changed, and all four are fixed in this revision.

| id | defect | measured before | now |
|---|---|---|---|
| D1 | `python -m tools.cua_devkit.reproduce` — the CI job — regressed | `main` exit 0 `held`; branch `KeyError: 'result'` | exit 0, `held` |
| D2 | no call shape both parsed and attested | `parse()` with `attestation` → `calls: 0`; without → `act-unattested` | instance attestation |
| D3 | `{"x": 1}` was a valid attestation | file written | refused `act-unattested` |
| D4 | five ledger-writing handlers outside `MUTATING`, one refusal fictional | `writers_outside` non-empty | empty; `act-mutating-tool-unknown` implemented |

### What the design went through

Four designs, each measured and discarded:

1. attestation **inside `args`** — `parse()` rejects the key, so the call cannot be made;
2. attestation **on the envelope** — parsable, but tautological: a call reaching `Dispatch.call` is
   already carried by the kit;
3. **instance attestation with the ledger head pinned at construction** — the instance moves its own
   head by writing. So it refuses itself on the second write;
4. **instance attestation, digest only** — current.

The final shape: `Dispatch(root, ledger, attestation={"kit_digest": ...})`. The digest is **computed**
from the kit's module files rather than read from `CUA_DEVKIT_DIGEST`; unset, the old version handed
`Dispatch` an attestation the interlock correctly refused. So the kit could not boot its own
`reproduce.py`. A gate that cannot run what it guards is broken, not strict. The ledger head is
checked in `Ledger.record`, the only place it can be checked soundly.

### Tests

11 passed, including the four the review named weak, rewritten:

- `test_a_mutating_handler_must_be_declared` — reads the source and delimits each method body, so a
  writer cannot hide by not being mentioned (the old version counted docstring mentions and reported
  `_attest`, `_done`, `_list_dir`, `_search` as writers);
- `test_an_unattested_dispatch_cannot_write`, `test_a_stale_kit_digest_is_refused`;
- `test_an_instance_survives_writing_through_itself` — the third design's failure, as a test;
- `test_reproduce_still_exits_zero` — the CI job, as a test rather than a claim in a ticket.

`test_an_unset_kit_digest_is_a_refusal_not_a_bypass` is **retired, not weakened**: it asserted the
environment design, and the digest is computed now.

### Verification

- `python -m tools.cua_devkit.reproduce` → exit 0, `"state": "held"`
- `python tools/gate.py` → 89 checks, 0 refusals
- the review's own attack scripts re-run against the fixed tree
