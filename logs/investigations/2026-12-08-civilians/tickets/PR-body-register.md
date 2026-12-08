Closes #204. Work order for the remaining gaps: #205.

## Why

Two record defects, both found while settling the Civilians memory/identity investigation:

1. The register counted 54 rows but never said **when** or at **which bytes**. Beside it,
   `docs/civilians-from-openlock-brief.md:5` restated *30 blocked / 8 partial* while the register measured
   **27 blocked / 11 partial** at `cfa81a0` — a stale figure presented as current in a file whose own rule
   is "a row moves only on its own evidence".
2. The seven identity/memory rows set `status` from **this desk's** surface, but their `blocker` text read
   as a family-wide absence ("No AgentId/identity record is built"). Measured against V4 §7.1/§7.2 — the
   requirement those rows cite — four rows were wrong and three were right.

## What changed

- `state()` now returns a `measured` block: `at` (`MEASURED_AT = "2026-12-08"`) and the sha256 of the
  register file, read at call time, so any quoted count carries its instrument.
- New per-row `family_state`, separate from `status`, on all seven contested rows — the measured family
  state, the `file:line` basis, and the path to the verdict record. `status` was **not** flipped: that
  vocabulary describes this desk, and re-labelling it would have hidden the desk's real gap.
- `docs/civilians-from-openlock-brief.md:5` no longer restates counts; it points at the register's
  `measured` block and records the stale figure it used to carry.

## Verification

`python civilian_scope.py` — exit 0, `errors: 0`,
`{'wired': 13, 'partial': 11, 'designed': 2, 'blocked': 27, 'owed': 1, 'total': 54}`,
`measured.at = 2026-12-08`, all seven rows carrying `family_state`. The pre-commit secrets gate passes
(0 findings).

Java runtime behaviour is **not** verified here — that is #205's acceptance, and no part of it is claimed.

## Note on the working copy

`artifacts/receipts/prose-family.json` carries 11 uncommitted regeneration lines with raw
`D:\Users\<name>` paths, which made `tools/secrets_gate.py --check` exit 1 for *every* commit in this
repository. The working copy was rewritten to the family's own redaction token (`<legacy-home>`, as
`portal-shell/AGENTS.md` already writes it); that file is still uncommitted and is not part of this branch.
The producer that wrote raw paths is reported separately.
