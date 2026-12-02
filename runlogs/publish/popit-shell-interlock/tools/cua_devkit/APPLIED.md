# What was applied, and how it was verified

anchors: {"ledger_record": true, "ledger_kinds": true, "dispatch_call": true, "dispatch_guard": true}
applied: {"helper": true, "record_replaced": true, "dispatch_interlock": true}

Verified by grep on the staged bytes, not by the absence of an error:

- `with _exclusive(` present: `True`
- `ledger-head-moved` present: `True`
- `ledger-lock-timeout` present: `True`
- `self._attest(name, args)` present: `True`
- `MUTATING = frozenset` present: `True`

The earlier push copied the unpatched source, and `verify_pushed_branch.py` measured
`record_uses_lock: False`. This file exists because that happened.
