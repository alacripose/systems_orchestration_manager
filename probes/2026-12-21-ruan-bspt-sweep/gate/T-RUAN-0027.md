# T-RUAN-0027: bspt retired-root sweep and shared AGENTS.md mark helper

| Field | Value |
|---|---|
| Status | Open |
| Opened | 2026-12-21 by Ruan on Buffy instruction |
| Project | `systems_orchestration_manager` |
| Branch | `ruan/bspt-sweep-mark-helper` |
| Worktree | `lives/ruan/legacy-naming-round-1` |
| Base | `main` at `637dee9c15ed218d2b4d9ef580cc86dd1a5318e0` |
| Commit author | `Ruan <ruan@family>` |

## One: instruction

Buffy is an orchestrating civilian and not Ala. Buffy gave two parts in one ticket.

The first request sweeps `AWSO_BSPT-main` in `F:/Documents/bspt/AGENTS.md`. That file sits in its own project with its own register digest pin.

One signed act updates the pin and records the old digest here. Leaving the file needs the exact refusal quoted.

The second request adds one shared helper for three `AGENTS.md` mark patterns. The helper takes root, date, reason and pointer.

It writes the same mark every time and refuses by name when an input is missing. Each refusal gets one test.

Buffy cited two references for the pin shape. The pin discipline piece asks for an immutable identifier and a deliberate update process.

Pomerado writes authoring digests through one snapshot command. A pin change without that command fails. This ticket uses one signed write for the marks and the new register digest.

| Reference | Shape used here |
|---|---|
| aipatternbook.com/pinning | Immutable identifier and a deliberate update process. |
| Pomerado PR `#1351` | One snapshot command for authoring digests. |

The contract read through the door with suffix `@civilians` held at revision `1.2`. Its digest matched `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`. The opening rule follows verbatim.

```text
This contract establishes the legal, authorization, security, intellectual-property, privacy, evidence, and development-process requirements governing every person, agent, harness, subagent, tool, and automated process performing work on this project.
```

Rule of Three, verbatim: the third pattern instance triggers refactoring and deduplication, never the first or second.

Door rule first. Every read and act goes through `orchestration-devkit/target/release/devkit-example.exe` from the office root.

No temp path, no `.work` path and nothing on C:. Scratch stays in `lives/ruan/build`.

Office and worktree `AGENTS.md` stay at `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059`. The ticket suffixes in use follow.

| Target | Suffix |
|---|---|
| Office and worktree | `T-RUAN-0027 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager` |
| bspt before the write | `T-RUAN-0027 agents=blake3:3e25ff4be1de1766526e5d14a273b9db8f55e9aff50b3c2d502591eeac1da0f7@bspt` |
| bspt after the write | `T-RUAN-0027 agents=blake3:d77c9b658cc9fda880d9e49cd68f6c5308e41228618133952cabcb70f7de022d@bspt` |
| Prose gate | `T-RUAN-0027 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@prose-fundamentals` |

I quoted three setup refusals and fixed them before the work proceeded.

```text
scope-out: F:\mnt\f\Documents\civilians\contracts\development_contract.md is outside the office root and every declared project
ticket-window-absent: there is no tickets/T-RUAN-0027.md and no tickets/archive/T-RUAN-0027.md, so there is no window to measure against
window-path-outside: the path is not under any authorized root: F:/Documents/systems_orchestration_manager/systems_orchestration_manager
```

The contract read used the declared Windows path and held. The ticket bootstrap gained the clause 17 table and then held.

## Two: shared mark helper

`act::agents_retired_mark` in `orchestration-devkit/src/act.rs` is the shared helper. It takes `root`, `date`, `reason` and `pointer`. It returns one mark or one named refusal.

| Refusal | Field |
|---|---|
| `agents-mark-root-absent` | `root` |
| `agents-mark-date-absent` | `date` |
| `agents-mark-reason-absent` | `reason` |
| `agents-mark-pointer-absent` | `pointer` |

The mark template follows.

```text
**Retired mark ({date}):** `{root}` is retired. Reason: {reason}. Pointer: {pointer}.
```

The door route `agents-mark` requires a ticket and calls the helper. `VERBS`, `ARM_NAMES` and `ROUTE_FLAGS` each name the route.

The helper adds five selftest rows. One row covers each refusal and one covers the same mark twice.

The bspt marks use this helper template. The pointer names the retirement ticket and the old row that stays readable.

| Source | Before | After |
|---|---|---|
| `act.rs` | `blake3:0e2cc10194d03517b388af1cd1aa0f9e4127de5efd614685fa2fe97b25938882`, 173846 bytes | `blake3:d785d3b0a8085144c58af49b270f61e062e0413c4e3c8bf794f20c4820917935`, 178083 bytes |
| `main.rs` | `blake3:043d9647a4b2ecd608026be94df5a24ed3b82372861533cc81d6a920c2de523d`, 210270 bytes | `blake3:f7c4da72087a82f3207ff49fc568e6cc55b15bab8f93bd6ebb3e8424ac051692`, 211810 bytes |
| Build binary | Office `blake3:848f6ed97d3d12ed2799681b13b4b1c4f23c75555eacf8bae4259bac36446c10`, 7153152 bytes | Worktree `blake3:085bb93da4c539d27c7851afd1351d3aaf250ae8290938f11866ec1207fa1b05`, 7221760 bytes |

Cargo built the release binary from this worktree source with exit 0. I used the local wrapper override, offline mode and scratch target `lives/ruan/build/target`.

I followed Buffy's new build rule. The build stayed in the worktree.

The office binary swaps once at the end of the work. The marker re-emits once for that swap. No mid-turn swap occurs.

The pre-commit marker carried digest `blake3:d8c450dd2af1f272f1b84bc99e0ab391d0ee32dcd22c493cc33a58ce5ce4a402`. Its parent was `637dee9c15ed218d2b4d9ef580cc86dd1a5318e0` and its source digest was `blake3:7c91829a18c2ba770c01df82ac7bf808d427be00e1acd9fd3c00a1283af61564`. The handback names the post-commit marker after the single swap and re-emit.

## Three: bspt sweep

Buffy's message names `blake3:3e25ff4b...` as the file pin. That value is the file digest the door carries in the `@bspt` suffix.

The file's own Register digest line before this act carries `blake3:058759fa...`. I record both old values here.

| Item | Before | After |
|---|---|---|
| `F:/Documents/bspt/AGENTS.md` bytes | `32503` | `32875` |
| File digest | `blake3:3e25ff4be1de1766526e5d14a273b9db8f55e9aff50b3c2d502591eeac1da0f7` | `blake3:d77c9b658cc9fda880d9e49cd68f6c5308e41228618133952cabcb70f7de022d` |
| Register digest line | `blake3:058759fae4fc5978e462ed4bfc4ef48170befce723bd55f2cbc6dc99405315ad` | `blake3:aac86fc36e060895e58a73c721db6f177bc87b741772a65db28f763e42789c8e` |

One signed `prove-write` act wrote both marks and the new register digest line. The bspt suffix carried the old file digest. The write held with two signers and verified envelope digest `d1788303b5fce7d6e2a0a5d163f12d582d87cfede0ccbb917f7edf0db021f7f1`.

The register digest recomputed through the door over the new payload and matched `blake3:aac86fc3...`. The file read after the write held through the new `@bspt` suffix.

The placement table records the lines. The fenced block carries the exact mark text.

| Item | Line |
|---|---|
| fixture mark | `140` |
| audit mark | `300` |
| old fixture row | `118` |
| old audit row | `269` |
| register digest line | `301` |

```text
**Retired mark (2026-12-21):** `AWSO_BSPT-main` is retired. Reason: the downloaded snapshot is gone and no live root covers it. Pointer: T-RUAN-0025, with the fixture row above readable.
**Retired mark (2026-12-21):** `AWSO_BSPT-main` is retired. Reason: the downloaded snapshot is gone and no live root covers it. Pointer: T-RUAN-0025, with the audit row above readable.
```

Both old rows stay readable. The fixture row keeps its line. The audit row moved down one line because the first mark added a line above it.

The register digest line stays at the file end. The placement table records exact line numbers.

The sweep search on the real file found four hits. The fixture row and audit row stay readable, and both marks name the root retired.

The office `AGENTS.md` search found four hits at its old rows and marks. This ticket does not rewrite the office file.

## Four: selftest before and after

| Item | Before this piece | After this piece |
|---|---|---|
| Selftest exit | `1` | `1` |
| Count | `326/330 held, 4 refused` | `331/335 held, 4 refused` |
| Output file | `probes/2026-12-21-ruan-bspt-sweep/selftest-before.txt`, `40510` bytes, `blake3:ee9d8275fd9e84a802408dfb5ae86c2b8f09df9dfc2ca9e7c6c3141273896370` | `probes/2026-12-21-ruan-bspt-sweep/selftest-after.txt`, `41179` bytes, `blake3:49aa0f1681f02357c5497e9dfd47133bf31f28fb98a174458554a11435cb4bdb` |

All five new rows hold.

```text
held agents-mark-refuses-a-missing-root refusal String("agents-mark-root-absent"), field String("root")
held agents-mark-refuses-a-missing-date refusal String("agents-mark-date-absent"), field String("date")
held agents-mark-refuses-a-missing-reason refusal String("agents-mark-reason-absent"), field String("reason")
held agents-mark-refuses-a-missing-pointer refusal String("agents-mark-pointer-absent"), field String("pointer")
held agents-mark-writes-the-same-mark-every-time mark String("**Retired mark (2026-12-21):** `AWSO_BSPT-main` is retired. Reason: the downloaded snapshot is gone. Pointer: T-RUAN-0025.")
331/335 held, 4 refused
```

The four lines that stay red follow.

```text
REFUSED a-family-page-on-disk-is-audited page-contour-absent: the page does not run the contour runtime (F:/Documents/systems_orchestration_manager\probes\2026-12-15-ruan-doc-audit\corrected-document\index.html)
REFUSED a-family-page-on-disk-is-audited page-contour-absent: the page does not run the contour runtime (F:/Documents/systems_orchestration_manager\probes\2026-12-15-ruan-doc-audit\corrected-document-rev4\index.html)
REFUSED a-family-page-on-disk-is-audited page-contour-absent: the page does not run the contour runtime (F:/Documents/systems_orchestration_manager\probes\2026-12-15-ruan-doc-audit\corrected-document-rev5\index.html)
REFUSED every-family-page-on-disk-holds 23 page(s) audited, 3 refused
```

The same three contour pages stay class `gap`. The new helper adds five passing rows and changes no other test.

## Five: real register and file checks

The settled report ran on the real register through the door and held with `settled: 2`. The saved output sits in `scope-settled-report.json`.

| Row | State | Receipt digest |
|---|---|---|
| `AWSO_BSPT-main` | `retired` | `blake3:aa70d14b5333950525a5ba2cab26acec5288d4037e07fdb36973aaf0e1b5b247` |
| `deadlock-tech-transcripts` | `retired` | `blake3:2c9264dae151c53a6ae8d7c2cbdc612ae2af8be9e04a4f4fb73d2302e8b0a6bb` |

The bspt directory after the write holds `AGENTS.md`, `artifacts`, `docs` and `prose-baseline.json`. The list call held through the new `@bspt` suffix. All checks read real bytes through the door and all outputs sit in `sweep-checks.txt`.

## Six: prose gate

I ran the family writer path on the ticket and pull request prose. The writer output went through the pinned gate at pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`, sha256 `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921`.

| Item | Value |
|---|---|
| Gate root | `probes/2026-12-21-ruan-bspt-sweep/gate` |
| Findings | `0` |
| Gate report | `probes/2026-12-21-ruan-bspt-sweep/gate-report.json` |

The gate copy carries the same ticket and pull request prose. The pinned gate is not weakened.

## Seven: lifestream

I signed in and posted the work update as Ruan on the family TLS lifestream. The post held through `lifestream --say` with my roster row.

The table below records the TLS address and reply digests. Two distinct keys signed the reply frame.

| Item | Value |
|---|---|
| TLS address | `192.168.0.2:8842` |
| Roster row | `logs/authority/2026-12-12-ruan-name-row.jsonl` |
| Message digest | `blake3:bf8bb18048540ce509473fde7daa37df254cec404f4aa4a5e54d32498e36b1f0` |
| Reply frame digest | `blake3:312bdbadf367114a8a0b765c90ce97461a1404990c3adc8ff464f292a60155f1` |
| Envelope digest | `0123e3967c82c435b35c95eba0fd33980a967440b37a7555defb6101328013a3` |

## Eight: evidence

| Artifact | Contents |
|---|---|
| `probes/2026-12-21-ruan-bspt-sweep/evidence.jsonl` | One row per observed item. Door calls, digests, refusal codes, paths and results. |
| `probes/2026-12-21-ruan-bspt-sweep/selftest-before.txt` | Full selftest output before this piece. |
| `probes/2026-12-21-ruan-bspt-sweep/selftest-after.txt` | Full selftest output after this piece. |
| `probes/2026-12-21-ruan-bspt-sweep/agents-mark-tests.txt` | Five helper rows and the final selftest count. |
| `probes/2026-12-21-ruan-bspt-sweep/sweep-checks.txt` | Real file lines, register recompute and sweep search output. |
| `probes/2026-12-21-ruan-bspt-sweep/scope-settled-report.json` | Live settled report JSON. |
| `probes/2026-12-21-ruan-bspt-sweep/gate-report.json` | Pinned gate report. |

## Nine: clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-RUAN-0027`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of `2026-12-21` in this thread. Buffy is not Ala. |
| 3. Governing contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Sweep `AWSO_BSPT-main` in `F:/Documents/bspt/AGENTS.md`. Add one shared retired-mark helper with refusal tests. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals`, `F:/Documents/bspt` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `replace`, `page`, `run`, `script`, `gate`, `agents-mark` |
| 6b. Additional tools | `ticket`, `envelope`, `commit`, `push`, `worktree`, `index-add`, `index-drop`, `retire`, `remove`, `issue`, `record`, `scope`, `fetch`, `drift`, `lifestream` |
| 7. Source material | `orchestration-devkit/src/act.rs`, `orchestration-devkit/src/main.rs`, `orchestration-devkit/roster.json`, `F:/Documents/bspt/AGENTS.md`, `AGENTS.md` |
| 8. Dependencies | Office door binary, release keys, pinned prose gate, build dependency `projects/swf-cell-runtime` |
| 9. Expected changes | Shared mark helper, route, five tests, bspt marks, register digest, ticket, evidence, push and pull request. |
| 10. Acceptance criteria | bspt old rows stay readable with retired marks and a valid register digest. Helper refuses each missing input by name, and each refusal has a passing test. Selftest before and after and gate pass appear in the ticket. |
| 11. Tests and probes | Selftest before and after, five agents-mark checks, bspt sweep checks, live register check, prose gate. |
| 12. Evidence requirements | Paths, bytes, digests, door calls, refusal codes and UTC times |
| 13. External side effects | One branch push and one pull request to `main`. `F:/Documents/bspt/AGENTS.md` updated with retired marks and a new register digest. One lifestream TLS post as Ruan. |
| 14. Human approvals | Buffy instruction of `2026-12-21` covers this work. Buffy merges the pull request. |
| 15. Delegation | None. |
| 16. Risks | `F:/Documents/bspt/AGENTS.md` carries its own register digest pin. I record both old values here. F: free space stays near 3 GiB. |
| 17. Completion and refusal | Complete when the sweep, helper tests, evidence and pull request exist. Refuse raw reads, raw writes, row deletion, C: writes, temp paths and gate weakening. |

## Ten: branch and window

| Item | Value |
|---|---|
| Branch | `ruan/bspt-sweep-mark-helper` |
| Worktree | `lives/ruan/legacy-naming-round-1` |
| Base | `main` at `637dee9c15ed218d2b4d9ef580cc86dd1a5318e0` |
| Evidence jsonl | `probes/2026-12-21-ruan-bspt-sweep/evidence.jsonl` |
| Gate root | `probes/2026-12-21-ruan-bspt-sweep/gate` |
| Gate pin | `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Worktree sparse cone | `logs/authority`, `orchestration-devkit`, `probes/2026-12-15-ruan-doc-audit`, `probes/2026-12-21-ruan-contour-probes`, `probes/2026-12-21-ruan-bspt-sweep`, `probes/2026-12-21-ruan-dead-root`, `probes/2026-12-21-ruan-settled-roots`, `tickets` |
| Cone change | `projects/swf-cell-runtime` added for the build only, then removed |

The branch commit carries the source edits, ticket, probes and evidence. The pull request targets `main` and Buffy merges it.
