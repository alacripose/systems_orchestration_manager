# The family-wide fixture, 2026-12-11

**Agent:** Buffy, an orchestrating civilian. Ala is the owner and is not in this chat.

## 1. The registered block, quoted before any change

The registered block is the office register itself: `F:/Documents/systems_orchestration_manager/AGENTS.md`,
lines 1 to 69.

| Value | Where it comes from |
|---|---|
| `**Header digest:** \`blake3:b212e42554b5510de3d78a6227ae901b81419113c749484f98315e9492459345\`` | `AGENTS.md` line 68, the block's own digest line |
| `blake3:79b7a9e141c3bdc2fdc7eb7ebd3f9692888330d7fe4b5b5d24a484554eaf118d` | the whole file, `devkit-example hash AGENTS.md` |

The block spans line 1 (`**family-permanent-fixture:begin**`) to line 69
(`**family-permanent-fixture:end**`). Its bytes hash to
`blake3:5a4eeda2408856c0f349776a63dd3f4eab779e96422f07439577301ce9f56031` — **not** the value on its own
digest line, and that is correct: the family's header digest is a structured digest over the roster,
the stages, the rulings and the pre-generator note (`civilian-restore/probes/family_project_audit.py`
line 1066, `schema: civilian-restore.fixture-header/3`), not the digest of the rendered prose. Every
register now carries the same block, so the same digest line, which is the point of the fixture.

## 2. The per-file table

Full table: `evidence/2026-12-11-fixture-rollout.tsv` (`name, final state, digest before, how,
digest after, root`). Summary of the 58 declared desktop rows:

| Final state | Count |
|---|---|
| carries the registered block | 56 |
| stale | 1 — `deadlock-model-forge-bridge` |
| no register | 1 — `testport1` |

Writes, one act per file, each through `prove-write`, each with the digest it read immediately before
and the digest it read immediately after, each with two signatures:

| Ticket | Files | Window |
|---|---|---|
| `FIXTURE-0002` | 28 on F: (27 rewritten + `ala-system` pilot) | 30 F: roots |
| `FIXTURE-0003` | 1 created: `F:/Documents/civilians/AGENTS.md` | that root |
| `FIXTURE-0004` | 27 existing registers off F: (26 replaced, 1 inserted at the top) | 11 C: and 11 D: roots |

No file was written twice. `ala-system` was the pilot: its write was read back before the loop ran.

Two devkit defects blocked the rollout and are fixed in the same commit:

1. **The drive test in `ratchet::measure` refused every path on a multi-drive window.** It asked
   whether *any* root was on a different drive from the path, which is true whenever the window has
   two drives. That is what sent the first 27 off-F: writes to `window-path-outside`, with a detail
   line listing every root's drive. It now asks whether *some* root is on the path's drive.
2. **`act::inside` matched the first declared root, not the deepest.** `Reduced_CSDK_10_Staging` sits
   inside `Project8_Staging`, so its own register was refused
   `ticket-does-not-name-the-project: … is under Project8_Staging, and the ticket names
   Some("Reduced_CSDK_10_Staging")`. `inside` now takes the deepest containing root, and that file
   landed.

## 3. The refusals, quoted

```
Reduced_CSDK_10_Staging  REFUSED ticket-does-not-name-the-project: D:\Users\alacrity\Documents\Documents\deadlockpreview\Project8Staging\Reduced_CSDK_10\AGENTS.md is under Project8_Staging, and the ticket names Some("Reduced_CSDK_10_Staging")
   → fixed in act::inside; written on the next run
deadlock-model-forge-bridge  STALE again after it was written
   → the forge-bridge chat rewrote its own AGENTS.md while this rollout ran; that file is theirs and I did not write it twice
testport1  MISSING, not created
   → C:/Users/ala/Documents/testport1: a new file on C: is what this office keeps clear
debian-popit-shell / debian-cua-devkit / debian-popit-driver  NOT REACHED
   → this devkit has no Debian verb and no carrier: main.rs carries no ssh or debian arm, and
     scope/projects.json names the three under `debian_projects`, which only `sweep` reads
```

The two projects with no register were `civilians` (now created) and `testport1` (not created). The
bridge already had one, 28,203 bytes at 02:03 today; it was rewritten once here and is stale again now.

## 4. The audit

`family-project-audit` is Python, and this office refuses a Python execution surface:

```
$ devkit-example run --program python --ticket "RATCHET-0002 …" -- F:/Documents/civilian-restore/probes/family_project_audit.py
"held": false, "refusal": "python-execution-surface-refused", "detail": "python would be an execution surface"
```

So there is no `missing=0` line to show. The counts above are the door's own measurement — each
register's block hashed with `devkit-example hash` against the office block's digest — not the audit's
output. To get the audit's numbers this office needs either a Rust port of the audit's fixture check or
a carrier that runs the audit on a host where Python is authorized; neither exists here yet.

## 5. Selftest

`187/199 held, 12 refused` before the rollout and after it. The two devkit fixes moved no row, and the
12 refusals are the same 12 that stood before.

## 6. Evidence

| File | What it is |
|---|---|
| `evidence/2026-12-11-fixture-rollout.tsv` | one line per declared project: state, digests, how |
| `evidence/2026-12-11-fixture-audit-refusal.txt` | the audit's refusal and the final count |
