# T-RUAN-0026: settled-roots report and retired-root sweep

| Field | Value |
|---|---|
| Status | Open |
| Opened | 2026-12-21 by Ruan on Buffy instruction |
| Project | `systems_orchestration_manager` |
| Branch | `ruan/settled-roots-report` |
| Worktree | `lives/ruan/legacy-naming-round-1` |
| Base | `main` at `6565aefdf852e8c0c19d1ce8b53f05a737ca8d2e` |
| Commit author | `Ruan <ruan@family>` |

## One: instruction

Buffy is an orchestrating civilian, not Ala. Her pronouns are she and her. Ruan is he and him.

Buffy assigned two parts in one ticket. Part one adds a settled-roots report on `scope`. Part two sweeps live back-references to the two retired roots.

Contract: `development_contract.md` revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`. The contract read used the `@civilians` ticket suffix through the door.

```text
This contract establishes the legal, authorization, security, intellectual-property, privacy, evidence, and development-process requirements governing every person, agent, harness, subagent, tool, and automated process performing work on this project.
```

## Two: governing rules

| Item | Value |
|---|---|
| Office `AGENTS.md` before | `blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a`, 55274 bytes |
| Office `AGENTS.md` after | `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059`, 55748 bytes |
| Register digest after | `blake3:444341c4a7e192adcfd23bed53ef190887aaebda984217deb7ecf329515caff2` |
| Gate pin | `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Gate sha256 | `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921` |

New ticket suffix:

```text
T-RUAN-0026 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager
```

```text
Rule of Three: the third pattern instance triggers refactoring and deduplication, never the first or second.
```

- All family reads and acts go through the door from the office root.
- No act uses a temp, tmp or `.work` path.
- Nothing writes to C:.
- The sweep keeps every old row readable.
- Branch only, never `main`. Commit as `Ruan <ruan@family>`.
- I never weaken the gate.

## Three: settled-roots report

`scope --settled --ticket <id>` returns one report of settled declared rows. A row counts as settled when its state reads `retired` or its `live_root` holds a value. The report lists every such row by name.

Each row carries name, root, state, live root, reason, ticket, root digest, time and receipt digest. The receipt digest hashes one canonical line over the row fields.

```text
scope-settled|<name>|<root>|<state>|<live_root>|<root_digest>|<reason>|<at>|<ticket>
```

| Refusal code | When it fires | Selftest row |
|---|---|---|
| `scope-settled-reason-absent` | A settled row has an empty reason. The refusal names the row. | `a-scope-settled-refuses-a-row-with-no-reason` |
| `scope-settled-receipt-absent` | A settled row lacks `root`, `root_digest`, `ticket` or `at`. The refusal names the row. | `a-scope-settled-refuses-a-row-with-no-receipt` |

The real register returned `held: true`, `settled: 2` on the live register digest `blake3:11bd19ab080eadbb0b2f782abb5d305595a5a3141310254db812608798ae8f74`. The saved output sits in `scope-settled-report.json`.

| Row | State | Ticket | Reason | Receipt digest |
|---|---|---|---|---|
| `AWSO_BSPT-main` | `retired` | `T-RUAN-0025` | `The downloaded snapshot is gone and no live root covers this project; bspt at F:/Documents/bspt is a separate declared root.` | `blake3:aa70d14b5333950525a5ba2cab26acec5288d4037e07fdb36973aaf0e1b5b247` |
| `deadlock-tech-transcripts` | `retired` | `T-RUAN-0025` | `The transcript folder is gone and no live root covers it; no declared project holds these transcripts.` | `blake3:2c9264dae151c53a6ae8d7c2cbdc612ae2af8be9e04a4f4fb73d2302e8b0a6bb` |

The report ran on the real scope register through the door. The new route shares the register reader and the settled-state rule with `scope --list`. No second register format exists.

## Four: back-reference sweep

The sweep keeps old rows and adds dated retired marks in the tombstone shape. Each mark names the root, the retirement ticket and the reason. Each check reads real files through the door.

| File | Finding before | Action | Result |
|---|---|---|---|
| Office `AGENTS.md` | Line `118` and line `466` name `AWSO_BSPT-main` as a live location and audit row. | Added marks after each pinned block. Left both old rows readable. | Marks sit at lines `140` and `498`. Old rows sit at lines `118` and `467`. |
| Worktree `AGENTS.md` | Same content as office `AGENTS.md`. | Same marks and same digest. | Digest `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059`. |
| `orchestration-devkit/scope/projects.json` | Both rows carry `state: retired`, reason, ticket and root digest. | Left unchanged. No hand edit. | Settled report lists both rows. |
| `tickets/T-RUAN-0023.md` | Lines `125` and `126` record both roots as missing. | Left unchanged. Old record stays readable. | Both rows already treat the roots as missing, not live. |
| `tickets/T-RUAN-0025.md` | Settlement record names both roots retired. | Left unchanged. Committed evidence stays immutable. | Old receipt rows stay readable. |
| `F:/Documents/bspt/AGENTS.md` | Lines `118` and `268` name `AWSO_BSPT-main`. | Named here and left untouched. | Own live register digest `blake3:3e25ff4be1de1766526e5d14a273b9db8f55e9aff50b3c2d502591eeac1da0f7` pins the file. The file sits outside the office branch. |
| `F:/Documents/civilian-restore/docs/FAMILY-PROJECT-AUDIT.md` | Canonical audit record holds the old roster row. | Named here and left untouched. | Scope note pins its digest `blake3:a8e345d547a932231187a914da6aeb217a3c5a43b8f1f639b71e837bc609a688`. The file sits outside the office branch. |
| `projects/basement-chat/contract` copies and `probes` snapshots | Old roster copies hold live rows. | Named here and left untouched. | Frozen records and evidence snapshots. Edits would rewrite history and break recorded digests. |

The second mark names both retired roots. Its exact line follows.

```text
**Retired marks (2026-12-21):** `AWSO_BSPT-main` is retired under `T-RUAN-0025` because the downloaded snapshot is gone. `deadlock-tech-transcripts` is retired under `T-RUAN-0025` because the transcript folder is gone. The rows above stay readable, and no live root covers either project.
```

The office file digest moved from `blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a` to `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059`. The register digest line now carries `blake3:444341c4a7e192adcfd23bed53ef190887aaebda984217deb7ecf329515caff2`. The new suffix above carries the new file digest.

## Five: binary and marker

I built the new door from this worktree source through Cargo with the local wrapper override. The old executable moved to `orchestration-devkit/target/release/devkit-example.exe.hold7`.

| Item | Before | After |
|---|---|---|
| `act.rs` | `blake3:276fd25ffc6f22922b2beb119c1719769024281cc2ec85f4e58220b61ebfb3cd`, 166037 bytes | `blake3:0e2cc10194d03517b388af1cd1aa0f9e4127de5efd614685fa2fe97b25938882`, 173846 bytes |
| `main.rs` | `blake3:9b1cdb2a5ecc76079546edcd7f6e017630e5519ce0cfb23e2f5a5dd074cf671b`, 209757 bytes | `blake3:043d9647a4b2ecd608026be94df5a24ed3b82372861533cc81d6a920c2de523d`, 210270 bytes |
| Door binary | `blake3:b27f49939901451241bff9483cd05ead6a62d4c5f4aef2a8ca16e8a91afbb43f`, 7092736 bytes | `blake3:848f6ed97d3d12ed2799681b13b4b1c4f23c75555eacf8bae4259bac36446c10`, 7153152 bytes |

| Marker item | Value |
|---|---|
| Final marker digest | `blake3:0012ea0c7556fd3d3a518410b5b509469167a91fdaae5310f00b1d609aab00ae` |
| Parent | `6565aefdf852e8c0c19d1ce8b53f05a737ca8d2e` |
| Door digest | `blake3:848f6ed97d3d12ed2799681b13b4b1c4f23c75555eacf8bae4259bac36446c10` |
| Source digest | `blake3:e5bfe9ae74c9652d3c3e3a961a75c07b810bb03bae48eee88a6b959a2830d757` |
| Check | Two signers. `drift --check` held. |

The source edits changed the drift source digest, so the door re-emitted the marker during the work. The final marker matches the new binary, the new source and the branch parent.

The prior ticket asked for no further marker emit. This work emitted one for its own base and binary.

The build needed the path dependency `projects/swf-cell-runtime` in the sparse cone. I added it for the build only, then restored the cone with the new evidence folder included. The window table lists the final cone.

## Six: selftest before and after

| Item | Before this piece | After this piece |
|---|---|---|
| Selftest exit | 1 | 1 |
| Count | 324/328 held, 4 refused | 326/330 held, 4 refused |
| Output file | `probes/2026-12-21-ruan-settled-roots/selftest-before.txt`, 40757 bytes, `blake3:f71b31f9053e9c7a18e981483f9ac649a4b9d026fae9f134b09349e37efe5b77` | `probes/2026-12-21-ruan-settled-roots/selftest-after.txt`, 41140 bytes, `blake3:0002b7655ee398e10a22a3569d7fa3e914a72c4969438a2fc30680e5de7ab93a` |

The two new selftest rows hold.

```text
held      a-scope-settled-refuses-a-row-with-no-reason live settled report clean true; planted missing reason refused as String("scope-settled-reason-absent") for String("guard-plant-dead")
held      a-scope-settled-refuses-a-row-with-no-receipt live settled report clean true; planted missing receipt refused as String("scope-settled-receipt-absent") for String("guard-plant-dead")
326/330 held, 4 refused
```

The four lines that stay red follow.

```text
REFUSED   a-family-page-on-disk-is-audited   page-contour-absent: the page does not run the contour runtime (F:/Documents/systems_orchestration_manager\probes\2026-12-15-ruan-doc-audit\corrected-document\index.html)
REFUSED   a-family-page-on-disk-is-audited   page-contour-absent: the page does not run the contour runtime (F:/Documents/systems_orchestration_manager\probes\2026-12-15-ruan-doc-audit\corrected-document-rev4\index.html)
REFUSED   a-family-page-on-disk-is-audited   page-contour-absent: the page does not run the contour runtime (F:/Documents/systems_orchestration_manager\probes\2026-12-15-ruan-doc-audit\corrected-document-rev5\index.html)
REFUSED   every-family-page-on-disk-holds     23 page(s) audited, 3 refused
```

The same three contour pages keep class `gap`. The sweep touched no contour page. The new report route adds two passing rows and changes no other test.

## Seven: prose gate

I ran the family writer path on the ticket and pull request prose. The writer changed two semicolons inside quoted register reasons.

I kept the exact reason text from the live register. Then the pinned gate ran on the gate root with floor one.

| Item | Value |
|---|---|
| Gate pin | `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Gate sha256 | `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921` |
| Gate root | `probes/2026-12-21-ruan-settled-roots/gate` |
| Findings | `0` |
| Gate report | `probes/2026-12-21-ruan-settled-roots/gate-report.json` |

## Eight: evidence files

| File under `probes/2026-12-21-ruan-settled-roots` | Bytes | Digest |
|---|---|---|
| `selftest-before.txt` | 40757 | `blake3:f71b31f9053e9c7a18e981483f9ac649a4b9d026fae9f134b09349e37efe5b77` |
| `selftest-after.txt` | 41140 | `blake3:0002b7655ee398e10a22a3569d7fa3e914a72c4969438a2fc30680e5de7ab93a` |
| `scope-settled-report.json` | 1307 | `blake3:0ba8de5a6b37ad96586062e95d9814bbe5a1f8b40b24cc94d78a3885c605a86a` |
| `scope-settled-tests.txt` | 407 | `blake3:b4291870cda94129d3f4a26f586a327c0b55d2229764ebef9e58c986ff8a2280` |
| `sweep-checks.txt` | 2382 | `blake3:ff340f1909333d3acd778ffecc948fb37dc63f04709c260f668d6e44d056e032` |
| `evidence.jsonl` | One row per observed item. | Door calls, digests, refusal codes, paths and results. |

## Nine: ticket fields (contract clause 17)

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-RUAN-0026`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of `2026-12-21` in this thread. Buffy is not Ala. |
| 3. Governing contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Add a settled-roots report on `scope` with two named refusals and tests. Sweep live back-references to the two retired roots with short retired marks. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals`, `F:/Documents/bspt` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `replace`, `page`, `run`, `script`, `gate` |
| 6b. Additional tools | `ticket`, `envelope`, `commit`, `push`, `worktree`, `index-add`, `index-drop`, `retire`, `remove`, `issue`, `record`, `scope`, `fetch`, `drift` |
| 7. Source material | `orchestration-devkit/src/act.rs`, `orchestration-devkit/src/main.rs`, `orchestration-devkit/scope/projects.json`, `AGENTS.md`, `tickets/T-RUAN-0023.md`, `tickets/T-RUAN-0025.md`, `probes/2026-12-21-ruan-dead-root/evidence.jsonl` |
| 8. Dependencies | Office door binary, release keys, pinned prose gate, path dependency `projects/swf-cell-runtime` during build only |
| 9. Expected changes | Scope report route and two tests, final ticket, evidence, AGENTS retired marks, branch push and pull request. |
| 10. Acceptance criteria | Report lists both settled rows with reason, ticket and receipt digest. Each refusal has a passing test, and the ticket shows selftest and gate results. Sweep marks live references and names pinned files it leaves. |
| 11. Tests and probes | Selftest before and after, two settled report refusal tests, live settled report check, sweep checks, prose gate. |
| 12. Evidence requirements | Paths, bytes, digests, door calls, refusal codes and UTC times |
| 13. External side effects | One branch push and one pull request to `main`. Office `AGENTS.md` updated with retired marks. |
| 14. Human approvals | Buffy instruction of `2026-12-21` covers this work. Buffy merges the pull request. |
| 15. Delegation | None. |
| 16. Risks | Generated and fixture blocks in `AGENTS.md` carry digest pins. The sweep leaves those blocks untouched. F: free space stays near 3 GiB. |
| 17. Completion and refusal | Complete when the report, refusal tests, sweep marks, evidence and pull request exist. Refuse raw reads, raw writes, row deletion, C: writes, temp paths and gate weakening. |

## Ten: branch and window

| Item | Value |
|---|---|
| Branch | `ruan/settled-roots-report` |
| Worktree | `lives/ruan/legacy-naming-round-1` |
| Base | `main` at `6565aefdf852e8c0c19d1ce8b53f05a737ca8d2e` |
| Final cone | `logs/authority`, `orchestration-devkit`, `probes/2026-12-15-ruan-doc-audit`, `probes/2026-12-21-ruan-contour-probes`, `probes/2026-12-21-ruan-dead-root`, `probes/2026-12-21-ruan-settled-roots`, `tickets` |
| Cone change | `projects/swf-cell-runtime` added for the build only, then removed |
| Evidence jsonl | `probes/2026-12-21-ruan-settled-roots/evidence.jsonl` |
| Gate root | `probes/2026-12-21-ruan-settled-roots/gate` |
| Gate pin | `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Office root branch | `fbdh-002-desk-session-collab-origin`, `69a5253`, unchanged |
| Free space on F: | `3064352768` bytes at handback |
