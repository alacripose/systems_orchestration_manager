# Whole-register canon, its cost, and the pushes

## The governing source, quoted

`prose-fundamentals/tools/family_prose_gate.py:410`:

> The owner's words are evidence and are not edited to fit a budget (line 410). The
> register is skipped; text outside a valid AGENTS.md register is scored.

## The decision, beside the two already recorded

`DECIDED` in the gate now carries:

- `fixture: owner-canon-digest`
- `audit: generated-structure`
- `register: owner-canon-digest`
- `register_source`: `prose-fundamentals/tools/family_prose_gate.py:410`
- `register_reason`: the whole `AGENTS.md` register is owner canon; the gate scores writer prose outside a valid register.

The digest is BLAKE3 over the register's own bytes, with its `Register digest` line replaced by the fixed placeholder `**Register digest:**`. A valid register is skipped. A missing or stale line is `register-digest-mismatch`.

## The registers written

- 56 desktop registers: 55 files written (`testport1` has no `AGENTS.md`), every one at 0 findings.
- 3 Debian registers: written and sha256-matched (`debian-popit-shell`, `debian-cua-devkit`, `debian-popit-driver`), every one at 0 findings.
- The office register `AGENTS.md` is committed in `7ccab86` with its register digest; the office hook reports `findings 0`.

## The twelve planted refusals still hold

`ui-budget`, `sentence-budget`, `no-meta`, `passive-voice`, `term-undefined`, `evidence-missing` + `number-unsourced`, `claim-kind-invalid`, `wrapped` sentence-budget, `table` `no-semicolon`, `quote` `no-semicolon`, `fixture-outside` `no-semicolon`, `fixture-digest` `fixture-digest-mismatch`. The selftest adds the register cases: a valid `AGENTS.md` passes, `register-copy.md` refuses `no-semicolon`, and a stale `bad/AGENTS.md` refuses `register-digest-mismatch`. `state: pass`.

## The new sweep

`F:/Documents/prose-fundamentals/sweep.json`:

- desktop: 56 roots, 264,670 findings, 7 pass, 49 refused.
- Debian: 3 registers, 0 refused (the local copy is named `AGENTS.md`, so the register canon applies).
- family total: 264,670 (prior 278,460; the drop is the canon registers and the Debian fixtures).

The sweep hung on the row after `ala_package_designer`; the bounded runner (`projects/prose-audit/sweep_runner.py`) scans one root per process with a 120 s limit. So a slow root is a named row, not a stalled sweep.

## The pushes

- `prose-fundamentals` `0410bd1..2894c01` main, gate `2894c01`.
- `systems_orchestration_manager` `3edaa50..7ccab86` `fbdh-002-desk-session-collab-origin`.
- `deadlock-classic` `d08c583..89c5233` main.
- 6 project registers pushed: `alacripose-landing` `de8cd71` (CI 48773029948 success), `deadlock-classic` `d08c583` (CI 48773111962 failure), `popit-shell` `1bf0857` (no run for this head), `ala_civ_bots_prototype` `34f858f` (CI 48773176322 failure), `shploingus-clean` `94fcc1f` (CI 48773266147 in progress), `soul-lens` `1109235` (CI 48773283887 success).
- 12 project registers committed with no configured remote: `ala-system`, `AWA3D`, `mako-ios6`, `mc3-client13`, `popit-blender`, `planet-shploingus`, `shploingus`, `shploingus-game`, `ala_package_designer`, `db-mc-indev`, `dl-enclave`, `one-lane`.
- 7 refused by their own hooks: `brass-meridian`, `deadlock-model-forge`, `openlock`, `secure-shell`, `secure_shell_v2` (`home-path-posix` at `AGENTS.md:62`), `civilian-restore` (pre-commit crash), `portal-shell` (pre-staged vocabulary file).
