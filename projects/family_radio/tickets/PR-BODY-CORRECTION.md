## Correction: the interlock was decorative, so it is removed

A second adversarial review attacked `4734dd8` and found that three of the four claimed fixes did not
hold. I re-measured every claim before changing anything (`reports/verify-pr202-pass2.json`). All of
them held.

### The finding

**The interlock gated nothing an adversary had to get past.** Three independent bypasses, each writing
a real file, measured from outside the package:

| bypass | result |
|---|---|
| call `kit_attestation()` — exported, no arguments, no caller check | file written |
| compute the digest by hand from the readable source files | matches, file written |
| set `CUA_DEVKIT_DIGEST` — checked first, returned verbatim | file written |

The only caller excluded was one that omitted the third argument. That caller is
`driver/driver_turn.py:75`, the production path — so the driver refused **every** write while
`reproduce` reported `"driver-turn": {"state": "held"}`, because `Dispatch.call` *returns* a refusal and
the harness labelled the return value `executed`. The CI job was certifying a security property the code
did not have.

Also measured, and also fixed:

- `reproduce.py:267-268` still indexed `["result"]` unguarded. The previous pass never touched those
  lines, so the `KeyError` was masked by fixtures rather than fixed.
- `test_interlock.py`'s D4 ratchet looked up `def {name}(` after the regex had already consumed the
  underscore, so `body_of()` returned `""` for every handler and the assertion could never fail.
  Emptying `MUTATING` entirely still passed.
- The `act-mutating-tool-unknown` guard appeared 5 times verbatim; 4 were unreachable.

### Why the design was wrong, not just buggy

An attestation the caller can compute is not an attestation. Three passes put it in `args`, on the
envelope, and on the instance — the same mistake with the argument in a different place. The check and
the bypass run in the same trust domain, so no in-process gate can hold.

**What actually works is already in the family: the ledger.** A carried act leaves a row; a bare write
leaves none. `civilian-restore/probes/session_account.py` and this office's `office_kit_audit.py`
compare artifacts against records, and neither can be fooled by a dict. Shipping a gate that does not
gate is worse than shipping none, so the apparatus is removed rather than repaired.

### What this commit does

- **removes** `_attest`, `kit_digest`, `_effective_digest`, `kit_attestation`, `_KIT_DIGEST`, the
  `CUA_DEVKIT_DIGEST` override, the `attestation` constructor parameter and its refusals;
- **keeps** the locks — measured good twice: 16 real processes × 5 rows = 80 rows, `broken_links: []`,
  `state: held` — and `MUTATING` as a testable inventory;
- **fixes** `reproduce.py`'s unguarded `["result"]` (`get("result", {})`), the driver's construction, and
  the 5 duplicate guards (now 1);
- **fixes** the ratchet test to look up `def _{name}(`, plus `test_the_write_inventory_is_not_empty` so
  a scan that finds nothing cannot pass vacuously.

### Verification

| check | result |
|---|---|
| `python -m tools.cua_devkit.reproduce` | exit 0, `"end-to-end": true`, `"state": "held"` |
| `pytest tools/cua_devkit/test_interlock.py` | 7 passed |
| `kit_attestation` / `_attest` present | false / false |
| duplicate `act-mutating-tool-unknown` blocks | 1 |
| ratchet test with `MUTATING = frozenset()` | **fails** (it could not before) |

Receipt: `projects/family_radio/reports/fix-pr202-pass3.json`, all 7 checks held.

### What is still owed on this PR

`test_the_write_inventory_covers_every_ledger_writer` scans for direct `self.ledger.record(` calls. The
five indirect writers the original D4 named — `civilian_learn`, `debian_probe`, `debian_transport`,
`family_bring_forward`, `kit_autology` — reach the ledger through `self.debian.*` and
`self.ledger.bring_forward()`, so a call-site scan cannot see them. `MUTATING` lists all 13, but the
ratchet does not prove all 13 are writers. Closing that needs a declared registry rather than a source
scan, and it is stated here rather than papered over.
