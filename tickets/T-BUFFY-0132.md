# T-BUFFY-0132: root prose-requests.json union and copy-register conflict survey

Status: open. Author Celandine (she/her). Buffy asked for this piece on 2027-01-02.

Ticket stamp: agents=blake3:f826c7bdd7dc62a729882f72084487525531949ea9654bd33597342d043b62e6@systems_orchestration_manager

| Field | Value |
|---|---|
| Ticket | `T-BUFFY-0132` on `systems_orchestration_manager`, dated `2027-01-02`. |
| Branch | `celandine/prose-register-0132` |
| Project | `systems_orchestration_manager` |
| Contract | Rev `1.2` `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office register digest | `blake3:f826c7bdd7dc62a729882f72084487525531949ea9654bd33597342d043b62e6` |
| Gate pin | `prose-fundamentals` `77476e696bc6bdc3ec25877cd39534a2220542c2` |
| Gate file sha256 | `14b815410e049841e78ef65d8b4c04b2fd5b2e922664a967e55b07b27f3ebfa7` |

| Clause 17 item | Value |
|---|---|
| 1. Ticket and project | Ticket `T-BUFFY-0132` on `systems_orchestration_manager`, dated `2027-01-02`. |
| 2. Owner instruction | Buffy's message of 2027-01-02: the pinned prose gate refuses this repo with `copy-register-absent` because it reads `prose-requests.json` at the repo root or `.agents/prose-requests.json` (`REQUEST_FILES` line 575 at the pin), and neither exists on main or any remote branch. Find every copy of that register in this repo's history and on disk and put them side by side. Tell where they disagree. Make one root `prose-requests.json` that is the union, resolved by the family's own writing rules, not by whichever copy is newest. Every entry keeps a source: which file and commit it came from. Do not invent an entry and do not drop one because it looks unused; note any entry that should go and leave it in place. Prove the gate runs on this branch: it must stop refusing with `copy-register-absent` and answer with findings instead. Paste that output in the ticket. Note in plain words that the gate then reports real findings over existing prose, and that fixing those is a separate piece named but not done here. Same rules: own branch, ticket and PR, never main, no temp paths, nothing on C: outside the project's own folder, no unmeasured cmd window over Ala's desktop, no Claude Code or Codex, no paid CI. Read `AGENTS.md`, the registers and the contract at `F:/Documents/civilians/contracts/development_contract.md` rev 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` before starting, and follow its Rule of Three as written there. |
| 3. Governing clause | Contract rev `1.2`, `AGENTS.md`, T-RUAN-0117. Rule of Three, verbatim: "the third instance of a pattern should trigger refactoring and deduplication. The 1st and 2nd absolutely should not." |
| 4. Objective | Inventory every copy of the repo copy register in history and on disk, name the disagreements, put one union `prose-requests.json` at the root with source file and commit on every entry, and prove the pinned gate runs on the branch and answers with findings. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager`, branch worktree `lives/celandine/prose-register-0132`, `probes/T-BUFFY-0132`, `tickets/T-BUFFY-0132.md`, and read-only gate at `F:/Documents/prose-fundamentals/tools/family_prose_gate.py`. No C: write. |
| 6. Permitted tools | Door `hash`, `read`, `worktree`, `ticket`, `prove-write`, `envelope`, `commit`, `push`, `issue`, `run` (gh and git inspectors), pinned prose gate, editor tools for kept probe files. |
| 7. Source material | Buffy's message of 2027-01-02; `AGENTS.md`; `AGENTS-INDEX.md`; the contract; pinned gate `family_prose_gate.py` at `77476e696bc6bdc3ec25877cd39534a2220542c2`; history root registers at `99aa2a2a374bfe6e3d0b40c21a6d2357358b236e` and `338a4970283c95d19a25b2119953c21b32861d87`; on-disk copies named below. |
| 8. Dependencies | Office door binary `orchestration-devkit/target/release/devkit-example.exe`, release keys `keys/release-a.key` and `keys/release-b.key`, gh CLI through the door, `/c/Users/ala/.venv-html-to-docx/Scripts/python.exe`, prose gate pin `77476e69`, `F:/Documents/prose-fundamentals` checkout at that commit. |
| 9. Expected changes | `prose-requests.json` at the root, `tickets/T-BUFFY-0132.md`, and kept probe evidence under `probes/T-BUFFY-0132/evidence/`: `inventory.json`, `gate-before.json`, `gate-after.json`. No other tracked file. |
| 10. Acceptance criteria | Every copy is listed side by side with commit or no-commit fact and hash. Disagreements are stated. Root register is the union of the repo register copies and every entry has source file and commit; no entry is invented or dropped; any doubtful entry is named and left in place. Gate on the branch no longer returns `copy-register-absent` and returns findings; output is pasted here. The separate prose-fix piece is named and not done. |
| 11. Tests and probes | Pinned gate run on the branch worktree before and after the register: `python family_prose_gate.py --root <worktree> --floor 1`; history reads with `git show`; hash checks on every copy. |
| 12. Evidence requirements | `probes/T-BUFFY-0132/evidence/inventory.json`, `gate-before.json`, `gate-after.json`; gate outputs captured exactly; ticket and register digests recorded by commit. |
| 13. External side effects | One branch push, one issue on `alacripose/systems_orchestration_manager`, one pull request. No merge. No box change. |
| 14. Required human approvals | Buffy's brief of 2027-01-02 covers branch, ticket and PR. Buffy or Ala takes the PR to merge. |
| 15. Delegation | None. Celandine works directly. No subagent. |
| 16. Risks | F: had 1,170,204 KB free. A full worktree checkout hit `Out of diskspace` at 400 files and the door cleaned it up. The retry uses the door sparse excludes `projects/swf-cell-runtime`, `probes/T-BUFFY-0043`, `runlogs` plus the default `tickets/archive`; measured F: free after add was 610,252 KB. Gate scan is capped at 400 files (`MAX_FILES_PER_PROJECT`), `capped: true`, `partial: true`, `skipped_large: 2`, so the 2340 findings cover the first 400 tracked files, not the whole repo. `AGENTS.md` carries a `register-digest-mismatch` finding outside this piece. |
| 17. Completion and refusal | Done when the register union is on the branch, the gate output is pasted, the branch is pushed, and the issue and PR are open. Refuse default-branch writes, merges, temp paths, C: writes outside the project folder, paid CI, Claude Code or Codex, visible windows over Ala's desktop, deletion of probes, and any prose edits to fix the gate findings. |
| 18. Links | This ticket; `probes/T-BUFFY-0132/evidence/inventory.json`; `probes/T-BUFFY-0132/evidence/gate-before.json`; `probes/T-BUFFY-0132/evidence/gate-after.json`; `T-BUFFY-0131` (register path note); PR link added by Buffy. |

## One: every copy side by side

History root registers in this repository:

| Source | Commit or ref | Bytes | sha256 | Schema | Requests | Notes |
|---|---|---|---|---|---|---|
| `prose-requests.json` (99aa) | `99aa2a2a374bfe6e3d0b40c21a6d2357358b236e` on `fix/tamsin-door-gaps`, 2026-12-17 | 160 | `695270412f6579bd4bb2e0d40d8089a7ed318d4c08e71da1c6e51841651c5ff0` | `prose-requests/1` | 1 | One `whole_surface: true` row with `requested_by` and `reason`; no `where`, no quote, no digest. |
| `prose-requests.json` (338a) | `338a4970283c95d19a25b2119953c21b32861d87` on `t-prose-0005-registers-and-pin`, 2026-12-15 (same bytes again at `8f21fe75`) | 3382 | `5df1358cbfa4dca6bbed0d911ec309024d68e4834a551d405ce05ae4445de37c` | `popit.prose-requests/1` | 5 | One `whole_surface: true` row for Quill documentation pages with nested `evidence` (`quote`, `source`, `message_digest`); four exact `string` rows with nested evidence. |

On-disk copies:

| Path | Commit or fact | Bytes | sha256 | Schema | Requests | Class and notes |
|---|---|---|---|---|---|---|
| `lives/buffy/t-prose-0005/prose-requests.json` | identical to 338a (`338a4970`) | 3382 | `5df1358cbfa4dca6bbed0d911ec309024d68e4834a551d405ce05ae4445de37c` | `popit.prose-requests/1` | 5 | Mirror of the 338a root register. |
| `lives/tamsin/door-gaps-tree/prose-requests.json` | identical to 99aa (`99aa2a2a`) | 160 | `695270412f6579bd4bb2e0d40d8089a7ed318d4c08e71da1c6e51841651c5ff0` | `prose-requests/1` | 1 | Mirror of the 99aa root register. |
| `lives/tamsin/roster-scratch/lf-gate-mirror/prose-requests.json` | identical to 99aa (`99aa2a2a`) | 160 | `695270412f6579bd4bb2e0d40d8089a7ed318d4c08e71da1c6e51841651c5ff0` | `prose-requests/1` | 1 | Second mirror of the 99aa root register. |
| `lives/quill/tree/projects/civilian-expression/prose-requests.json` | `c1b68e96fd58b41de43597051d325acda8548001` on `life/quill` (nested repo at `lives/quill/tree`) | 1000 | `36663b4908c14a17798a04b6a0e8b9fbc28015689679d8c160b8b3be2b0ad670` | `popit.prose-requests/1` | 1 | Quill page register; flat `speaker`/`quote`/`asked_in`/`path`/`digest`/`check`; identical to two-machine-rule. |
| `lives/quill/tree/projects/two-machine-rule/prose-requests.json` | `c1b68e96fd58b41de43597051d325acda8548001` on `life/quill` | 1000 | `36663b4908c14a17798a04b6a0e8b9fbc28015689679d8c160b8b3be2b0ad670` | `popit.prose-requests/1` | 1 | Same page register ask; identical bytes. |
| `projects/deadlock-godot-bridge/prose-requests.json` | `a680af3` in nested bridge repo, later `61e7dac`, HEAD `4fe17d2912ddbbe1a988ace7a611feed16e23187` | 24 | `0a050399a49ff5c4e711b73da3a721265b3376a12eca80652e101b27b5a57efc` | none | 0 | Empty `requests`; CRLF. Nested project register. |
| `lives/ruan/build/t35-build/projects/deadlock-godot-bridge/prose-requests.json` | identical to bridge file | 24 | `0a050399a49ff5c4e711b73da3a721265b3376a12eca80652e101b27b5a57efc` | none | 0 | Worktree copy of nested bridge register. |
| `lives/ruan/build/t36-build/projects/deadlock-godot-bridge/prose-requests.json` | identical to bridge file | 24 | `0a050399a49ff5c4e711b73da3a721265b3376a12eca80652e101b27b5a57efc` | none | 0 | Worktree copy of nested bridge register. |
| `lives/ruan/door-worktree-path-gate/projects/deadlock-godot-bridge/prose-requests.json` | identical to bridge file | 24 | `0a050399a49ff5c4e711b73da3a721265b3376a12eca80652e101b27b5a57efc` | none | 0 | Worktree copy of nested bridge register. |
| `probes/T-BUFFY-0095/prose-requests.json` | no commit (probe staging file) | 21 | `5824b184c28cf0c23227b846f1229c9a2786e9589f1d0c28158b18c65dd022b3` | none | 0 | Staging copy for the bridge register; LF. |
| `probes/2026-12-15-ruan-contract/prose-requests.json` | no commit (probe fixture) | 38 | `6edcdb4f22a808c3867fa66154541adf7c9c27bee397b3658b54cfede5a69a6a` | none | 1 | Bare `whole_surface: true` row; fixture for another project doc audit, not this repo register. |
| `probes/2026-12-15-ruan-doc-audit/corrected-document/prose-requests.json` | no commit (probe fixture) | 38 | `6edcdb4f22a808c3867fa66154541adf7c9c27bee397b3658b54cfede5a69a6a` | none | 1 | Same fixture. |
| `probes/2026-12-15-ruan-doc-audit/corrected-document-rev4/prose-requests.json` | no commit (probe fixture) | 38 | `6edcdb4f22a808c3867fa66154541adf7c9c27bee397b3658b54cfede5a69a6a` | none | 1 | Same fixture. |
| `probes/2026-12-15-ruan-doc-audit/corrected-document-rev5/prose-requests.json` | no commit (probe fixture) | 38 | `6edcdb4f22a808c3867fa66154541adf7c9c27bee397b3658b54cfede5a69a6a` | none | 1 | Same fixture. |
| `probes/2026-12-15-ruan-doc-audit/proofs/prose-requests.proof.json` and rev4/rev5 proof files | no commit (door proof envelopes) | 886 | `b0af0ffbe53a43b07c4c51c38ebfbee49db68e8111798f7b261abbf224d28db6` | none | not a register | Door proof envelopes, not registers. |
| `probes/2026-12-15-ruan-doc-audit/prose-requests-rev4.write.json` | no commit (door write receipt) | 1232 | `1411649782354c5a83879cd287d95b4fc915a36a917b3716dd3c7c45b742efb9` | none | not a register | Door write receipt. |
| `probes/2026-12-15-ruan-doc-audit/prose-requests-rev5.write.json` | no commit (door write receipt) | 1232 | `2a28c11eb6d0ca144fbd884b634006b8b7c5dd33f96fb2f01dd7104086b88ef6` | none | not a register | Door write receipt. |
| `runlogs/publish/popit-shell-followup/prose-requests.json` | no commit (ignored runlog) | 6087 | `f749c657f9a167392b91ba736b4ba2621e642e7fb3dfdeaa4654ef0a9fa5f173` | `popit.prose-requests/1` | 58 | Snapshot of the popit-shell project register, not this repo register. |
| `runlogs/publish/popit-shell-worktree/prose-requests.json` | no commit (ignored runlog) | 6087 | `f749c657f9a167392b91ba736b4ba2621e642e7fb3dfdeaa4654ef0a9fa5f173` | `popit.prose-requests/1` | 58 | Same snapshot. |

Machine-readable form: `probes/T-BUFFY-0132/evidence/inventory.json`.

## Two: where the copies disagree

- Schema: the 99aa register uses `prose-requests/1`. The 338a register, the buffy mirror and the Quill page registers use `popit.prose-requests/1`. The bridge register and the probe fixtures carry no schema.
- Whole-surface scope: the 99aa row claims the whole office family project surfaces with no `where`, quote or digest. The 338a row limits the whole surface to Quill documentation pages and gives the long issue 56 quote with `message_digest`. The Quill page registers limit it to the whole page and give a shorter issue 56 quote with a local ask file path and digest. So the two root writers wrote the same rule with different scope and different evidence.
- Evidence shape: 338a nests evidence as `quote`/`source`/`message_digest`. The Quill page registers use flat `speaker`/`quote`/`asked_in`/`path`/`digest`/`check`. The 99aa row uses `requested_by`/`reason` with no quote. The bridge register is empty. The probe fixtures use a bare `whole_surface: true` row. The popit-shell runlog copy uses `string`/`where` with no evidence.
- Entry sets: 99aa has one wide whole-surface row. 338a has one scoped whole-surface row plus four exact strings. Each Quill page register has one whole-page row. The bridge register has none. The probe fixture has one bare whole-surface row. The popit-shell runlog copy has 58 strings for another project.
- Overlap: the buffy mirror equals 338a byte for byte. Both tamsin mirrors equal 99aa byte for byte. The two Quill register files equal each other byte for byte. Both root whole-surface rows are distinct.

## Three: the union resolution

The root `prose-requests.json` on this branch has schema `popit.prose-requests/1` and 7 request rows:

- 1 row from `99aa2a2a374bfe6e3d0b40c21a6d2357358b236e` (whole office surface, kept verbatim).
- 5 rows from `338a4970283c95d19a25b2119953c21b32861d87` (Quill documentation pages whole surface, plus four exact strings, kept verbatim).
- 1 row from the Quill page registers at `c1b68e96fd58b41de43597051d325acda8548001` (whole page, issue 56 quote and ask file path/digest, kept verbatim; the two identical files are one row).

Every row carries a `source` object with the source file and commit it came from. No row is edited or invented. Identical copies are merged only where the bytes are identical. Both whole-surface rows stay because neither is dropped.

The probe fixture copies and the popit-shell runlog snapshot are listed in the inventory but are not copies of this repo's register (one is another project's audit fixture, the other is another project's root register in an ignored runlog). Their rows stay out of the root register. The bridge register contributes no row because its request list is empty.

Entry to review: the 99aa whole-surface row is wider than every other copy and carries no owner quote or source digest. I think it should be narrowed to a named surface or removed once Buffy decides. I leave it in place as instructed.

## Four: gate before and after

Pin: `prose-fundamentals` at `77476e696bc6bdc3ec25877cd39534a2220542c2`. Gate file `tools/family_prose_gate.py` sha256 `14b815410e049841e78ef65d8b4c04b2fd5b2e922664a967e55b07b27f3ebfa7`. `REQUEST_FILES` sits at line 575: `('prose-requests.json', '.agents/prose-requests.json')`.

Command on the branch worktree:

```text
/c/Users/ala/.venv-html-to-docx/Scripts/python.exe /f/Documents/prose-fundamentals/tools/family_prose_gate.py --root F:/Documents/systems_orchestration_manager/lives/celandine/prose-register-0132 --floor 1
```

Before the register (`probes/T-BUFFY-0132/evidence/gate-before.json`): `state: refused`, `code: copy-register-absent`, `files: 400`, `prose_files: 46`, `prose_strings: 6504`, `findings: 2340`, `capped: true`, `partial: true`. This reproduces the refusal Buffy described.

After the register (`probes/T-BUFFY-0132/evidence/gate-after.json`): `state: refused`, `code: prose-refused`, `files: 400`, `prose_files: 46`, `prose_strings: 6504`, `record_files: 333`, `copy_strings: 0`, `findings: 2340`, `capped: true`, `partial: true`, `skipped_large: 2`. The refusal code is no longer `copy-register-absent`.

Full output after the register, pasted as the gate printed it:

```json
{
  "root": "F:\\Documents\\systems_orchestration_manager\\lives\\celandine\\prose-register-0132",
  "state": "refused",
  "code": "prose-refused",
  "prose_files": 46,
  "prose_strings": 6504,
  "record_files": 333,
  "evidence_files": 0,
  "exempt_files": 0,
  "exempt": [],
  "partial": true,
  "files": 400,
  "copy_strings": 0,
  "floor": 1,
  "findings": 2340,
  "sample": [
    {
      "file": "AGENTS.md",
      "line": 1,
      "code": "register-digest-mismatch",
      "detail": "stated blake3:414009a0f5a9854ae7656c3a2a2becab40121e44aabf995ac6f339a2e5cf8d4e, computed blake3:ade8addfedcdd8a4690313d92ce440715a60578907186f3fe1960bac74f5da5c"
    },
    {
      "file": "devkit/README.md",
      "line": 3,
      "code": "word: harness",
      "detail": "A small, testable answer to the failure recorded in code: a harness th"
    },
    {
      "file": "devkit/README.md",
      "line": 3,
      "code": "sentence-budget 67",
      "detail": "A small, testable answer to the failure recorded in code: a harness th"
    },
    {
      "file": "devkit/README.md",
      "line": 12,
      "code": "no-semicolon",
      "detail": "native calls only: fenced code blocks holding code, checked against co"
    },
    {
      "file": "devkit/README.md",
      "line": 12,
      "code": "sentence-budget 19",
      "detail": "native calls only: fenced code blocks holding code, checked against co"
    },
    {
      "file": "devkit/README.md",
      "line": 13,
      "code": "no-semicolon",
      "detail": "code / code remove envelope frames and receipt rows before text enters"
    },
    {
      "file": "devkit/README.md",
      "line": 13,
      "code": "sentence-budget 37",
      "detail": "code / code remove envelope frames and receipt rows before text enters"
    },
    {
      "file": "devkit/fixtures/envelope-log.txt",
      "line": 1,
      "code": "read-aloud: symbol",
      "detail": "_ { }"
    },
    {
      "file": "devkit/fixtures/leaked-json.txt",
      "line": 1,
      "code": "no-semicolon",
      "detail": "I will patch the audit and then rerun the report. [{\"type\":\"json\",\"val"
    },
    {
      "file": "devkit/fixtures/leaked-json.txt",
      "line": 1,
      "code": "read-aloud: unbalanced",
      "detail": "{}"
    },
    {
      "file": "devkit/fixtures/leaked-json.txt",
      "line": 1,
      "code": "read-aloud: symbol",
      "detail": "_ { }"
    },
    {
      "file": "devkit/fixtures/reasoning-bleed.txt",
      "line": 1,
      "code": "word: harness",
      "detail": "<thought>The harness wants python -c \"print(1)\" for this probe, so I w"
    },
    {
      "file": "devkit/fixtures/reasoning-bleed.txt",
      "line": 1,
      "code": "sentence-budget 23",
      "detail": "<thought>The harness wants python -c \"print(1)\" for this probe, so I w"
    },
    {
      "file": "docs/2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 1,
      "code": "no-dash",
      "detail": "em or en dash"
    },
    {
      "file": "docs/2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 1,
      "code": "passive-voice",
      "detail": "is configured"
    },
    {
      "file": "docs/2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 7,
      "code": "passive-voice",
      "detail": "was established"
    },
    {
      "file": "docs/2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 13,
      "code": "read-aloud: symbol",
      "detail": "*"
    },
    {
      "file": "docs/2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 14,
      "code": "read-aloud: symbol",
      "detail": "*"
    },
    {
      "file": "docs/2026-12-01-axis-unreachable-and-the-key-that-is-not-there.md",
      "line": 17,
      "code": "sentence-budget 22",
      "detail": "A key can live under the WSL side, another profile, an agent directory"
    },
    {
      "file": "docs/2026-12-01-civilian-bodies-one-body-two-controllers.md",
      "line": 1,
      "code": "passive-voice",
      "detail": "is verified"
    },
    {
      "file": "docs/2026-12-01-civilian-bodies-one-body-two-controllers.md",
      "line": 3,
      "code": "passive-voice",
      "detail": "were rejected"
    },
    {
      "file": "docs/2026-12-01-civilian-bodies-one-body-two-controllers.md",
      "line": 3,
      "code": "passive-voice",
      "detail": "was established"
    },
    {
      "file": "docs/2026-12-01-civilian-bodies-one-body-two-controllers.md",
      "line": 3,
      "code": "sentence-budget 25",
      "detail": "The second leaned on a 2019 patent as though it were the modern source"
    },
    {
      "file": "docs/2026-12-01-civilian-bodies-one-body-two-controllers.md",
      "line": 3,
      "code": "paragraph-budget 5",
      "detail": "Third version. The first asserted a GTA VI NPC architecture as fact. T"
    },
    {
      "file": "docs/2026-12-01-civilian-bodies-one-body-two-controllers.md",
      "line": 3,
      "code": "number-unsourced",
      "detail": "2019"
    },
    {
      "file": "docs/2026-12-01-lattice-answered-archived-history.md",
      "line": 1,
      "code": "no-dash",
      "detail": "em or en dash"
    },
    {
      "file": "docs/2026-12-01-lattice-answered-archived-history.md",
      "line": 11,
      "code": "passive-voice",
      "detail": "is written"
    },
    {
      "file": "docs/2026-12-01-lattice-answered-archived-history.md",
      "line": 11,
      "code": "sentence-budget 20",
      "detail": "code takes a code cursor, long-polls only rows *after* it, and advance"
    },
    {
      "file": "docs/2026-12-01-lattice-answered-archived-history.md",
      "line": 11,
      "code": "paragraph-budget 6",
      "detail": "This record originally blamed the toast for a log with no boundary bet"
    },
    {
      "file": "docs/2026-12-01-lattice-answered-archived-history.md",
      "line": 17,
      "code": "sentence-budget 19",
      "detail": "I ignored that surface, opened code by hand, started my cursor at zero"
    },
    {
      "file": "docs/2026-12-01-lattice-answered-archived-history.md",
      "line": 17,
      "code": "sentence-budget 26",
      "detail": "The confusion about where the rows came from is mine: they were earlie"
    },
    {
      "file": "docs/2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 3,
      "code": "passive-voice",
      "detail": "be satisfied"
    },
    {
      "file": "docs/2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 3,
      "code": "sentence-budget 22",
      "detail": "It is two family rules that cannot both be satisfied by the same strin"
    },
    {
      "file": "docs/2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 3,
      "code": "number-unsourced",
      "detail": "2026"
    },
    {
      "file": "docs/2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 33,
      "code": "no-semicolon",
      "detail": "So the gate requires the string code to be present, and then refuses i"
    },
    {
      "file": "docs/2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 33,
      "code": "passive-voice",
      "detail": "is blocked"
    },
    {
      "file": "docs/2026-12-01-sweep-and-read-aloud-contradiction.md",
      "line": 41,
      "code": "read-aloud: symbol",
      "detail": "*"
    },
    {
      "file": "docs/2026-12-01-the-body-can-see-the-desktop.md",
      "line": 1,
      "code": "no-dash",
      "detail": "em or en dash"
    },
    {
      "file": "docs/2026-12-01-the-body-can-see-the-desktop.md",
      "line": 3,
      "code": "passive-voice",
      "detail": "is supposed"
    },
    {
      "file": "docs/2026-12-01-the-body-can-see-the-desktop.md",
      "line": 3,
      "code": "sentence-budget 27",
      "detail": "code polled code off-thread and nothing else, so a body that is suppos"
    }
  ],
  "capped": true,
  "skipped_large": 2,
  "captured_files": 0,
  "captured": []
}
```

In plain words: the gate now runs on the branch and answers with real findings instead of the missing-register refusal. The findings are over existing prose in the first 400 tracked files the gate reads, for example sentence budget, passive voice, dash, semicolon, word rules, and the existing `register-digest-mismatch` on `AGENTS.md`. The scan is capped at 400 files (`MAX_FILES_PER_PROJECT`), so 2340 is the count over that partial scan, not the whole tree. Two large files are skipped by the gate's own limit.

Fixing those findings over existing prose is a separate piece. I name that piece here as the existing-prose prose-gate cleanup, under its own ticket after `T-BUFFY-0132`. I do not fix any existing prose on this branch.

## Five: Rule of Three and scope

Rule of Three, verbatim from `AGENTS.md`: "the third instance of a pattern should trigger refactoring and deduplication. The 1st and 2nd absolutely should not." This branch adds one register and one ticket. It does not refactor code or deduplicate code on a first or second pattern. The only merging of rows is the requested register union, and it merges only identical copies. No secret value appears in the ticket, register or evidence. No paid job and no CI job ran. No temp path and no C: write occurred.

## Six: after merge

Merged to `main` as `7f209e35` on 2027-01-02. The pinned gate ran at the branch head and matched Celandine numbers: 46 prose files, 6504 prose strings, 2340 findings, `capped: true`, `partial: true`, `skipped_large: 2`. The gate now answers with findings instead of refusing for a missing register. Those findings are over prose written before the gate could run. Clearing them is a separate piece. It is much larger than this one. Nobody has started it. Its name is the existing-prose prose-gate cleanup.

This record is on branch `wick/prose-register-0132-record`.
