Discovery CIV-2026-12-08-01 — parent contract: Civilians development and conformity (accepted 2026-12-08).

## What was found

`civilian_scope.py` counted 54 rows but never stated when or at which bytes the counts were taken, and
`docs/civilians-from-openlock-brief.md:5` restated **30 blocked / 8 partial** while the register measured
**27 blocked / 11 partial** at `cfa81a0` (register sha256 `4fd09a3f1e0288ae…`). The brief's rule is "a row
moves only on its own evidence", but the counts beside it had drifted from the instrument they describe.

Second finding: the seven rows for durable identity and the six memory planes set `status` from **this
desk's** surface while their `blocker` text read as a family-wide absence ("No AgentId/identity record is
built", "no location, participant set, causal outcome"). Measured against V4 §7.1/§7.2 — the requirement
those rows cite — four were wrong and three were right:

| Row | Evidence | Verdict |
|---|---|---|
| `durable-identity` | `AgentIdentity.java:10-17`, `MindPersistence.java:23-34,121`, `MindJournal.java:22-32`, `ContinuityLedger.java:22-35` | partial in the family |
| `memory-working` | `Intention.java:8-22,97-116`, `IntentionState.java:3-14` | partial |
| `memory-episodic` | `Episode.java:6-15` (has `where`), `EpisodicMemory.java:7-20` | partial — row said no location exists |
| `memory-procedural` | `SkillDefinition.java:9-17` (preconditions/postconditions/failureModes) | implemented — row said none exists |
| `memory-semantic` | no belief store in the Java tree | absent |
| `memory-social` | `AgentMind.java:249-251` records `EpisodeKind.SOCIAL` only | absent as specified |
| `memory-autobiographical` | `EpisodicMemory.recent()` is a window | absent |

Full verdicts with quoted source: `systems_orchestration_manager/logs/investigations/2026-12-08-civilians/verdicts-memory-and-identity.md`.

## Corrective action taken (this branch)

- `civilian_scope.py` now reports a `measured` block in `state()`: `at` (`MEASURED_AT = "2026-12-08"`) plus
  the sha256 of the register file, computed at call time, so a quoted count always carries its instrument.
- New per-row `family_state` axis, separate from `status`, populated for all seven contested rows with the
  verdict, the `file:line` basis, and the path to the verdict record. `status` was **not** flipped: the
  status vocabulary describes this desk, and re-labelling it would have hidden the desk's real gap.
- `docs/civilians-from-openlock-brief.md:5` no longer restates counts; it says to run the register and quote
  its `measured` block, and records the stale figure it used to carry.

## Verification

`python civilian_scope.py` → exit 0, `errors: 0`, `{'wired': 13, 'partial': 11, 'designed': 2,
'blocked': 27, 'owed': 1, 'total': 54}`, `measured.at = 2026-12-08`, and all seven rows carrying
`family_state`. Verification of runtime behaviour (Java tests) is **not** claimed here; it belongs to
CIV-2026-12-08-02.
