# T-SABLE-0042 record: the page that teaches the gate passes it

| Field | Value |
|---|---|
| Ticket | `T-SABLE-0042` |
| Door defect ticket | `tickets/T-SABLE-0043.md` |
| Task issue | `https://github.com/alacripose/systems_orchestration_manager/issues/142` |
| Door defect issue | `https://github.com/alacripose/systems_orchestration_manager/issues/143` |
| Branch | `sable/digest-chain-followup` |
| Date | 2026-12-23, year 2026 |

## One: documents corrected by rule

Sable applied the prose rules to three T-SABLE-0041 documents. Long sentences became short sentences with one idea. Every actor took a name in active voice. Figures, digests and commands moved into tables or code blocks. Existing table columns and the refusal table stayed intact.

| Document | Bytes | Digest |
|---|---|---|
| `tickets/T-SABLE-0041.md` | `6571` | `blake3:0e195282ca514d4c85b0079f6a92ecf5f525ef414a614b6a10988f4614b0f43b` |
| `probes/T-SABLE-0041/route-record.md` | `7496` | `blake3:936f43392be4caae7654ecaa1eb4d6b463fba4d63c140cd94d988215e986cb20` |
| `probes/T-SABLE-0041/copyable-page.md` | `3051` | `blake3:f976f81ca96df5364b50de128f2e2cfabebf5184d946633bd84c73f8754a888e` |

## Two: gate counts before and after

Sable ran the pinned gate through the registered name on a fresh stream for each count.

| Stage | Port | Session id | State | Findings | Files | Strings | Stdout digest |
|---|---|---|---|---|---|---|---|
| Before | `8754` | `desk-4464-1798047936056` | `refused` | `82` | `3` | `154` | `blake3:962a9b5fdb079e8424b3313ec84e73583d3fe93f75dc1179ef69b0ef552f7d16` |
| First fix | `8755` | `desk-13872-1798048554368` | `refused` | `1` | `3` | `360` | `blake3:75ab01c6ad465621b956eb4aec5620aeb1a16a916c1c3223d26abb3f0386cfa5` |
| After | `8756` | `desk-17992-1798048582697` | `pass` | `0` | `3` | `360` | `blake3:f959c1b5d0acdbb82f2ca6dfe266220fdc0a2eff030a9c48431153bca1bbb937` |

The first fix left one finding: sentence budget 19 in the ticket evidence row. Sable split that cell into two sentences. The family writer rewrite returned `changed: false` for all three documents in session `desk-17992-1798048582697`.

Gate digest on all three runs: `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`. Pin: `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. Gate sha256: `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921`.

## Three: eight prose files

Sable ran the gate over the same eight prose files through the registered name on a fresh stream.

| File | Path |
|---|---|
| Ticket 0035 | `tickets/T-SABLE-0035.md` |
| Record 0035 | `probes/T-SABLE-0035/blockout-threads-naming-record.md` |
| Ticket 0036 | `tickets/T-SABLE-0036.md` |
| Packet Maren | `probes/T-SABLE-0036/handover-maren.md` |
| Packet Mira | `probes/T-SABLE-0036/handover-mira.md` |
| Record 0036 | `probes/T-SABLE-0036/life-folders-and-handover-record.md` |
| Ticket 0037 | `tickets/T-SABLE-0037.md` |
| Issue body 0037 | `probes/T-SABLE-0037/issue-body.md` |

| Port | Session id | State | Findings | Files | Strings | Floor | Stdout digest |
|---|---|---|---|---|---|---|---|
| `8757` | `desk-17960-1798048724232` | `pass` | `0` | `8` | `561` | `1` | `blake3:f2c6e6222f8b8785b25f315f106082f8570d0049d2dc906537f94ac6abfeab83` |

The eight prose files stayed unchanged and returned the same counts as T-SABLE-0041.

## Four: door defect, breach row and closure comment

| Item | Value |
|---|---|
| Door defect ticket | `tickets/T-SABLE-0043.md` |
| Door defect issue | `https://github.com/alacripose/systems_orchestration_manager/issues/143` |
| Task issue | `https://github.com/alacripose/systems_orchestration_manager/issues/142` |
| Closure comment on issue 140 | `https://github.com/alacripose/systems_orchestration_manager/issues/140#issuecomment-8002648952` |
| Breach row | `logs/authority/2026-12-23-stream-logs-in-f-temp.jsonl` |
| Breach row bytes | `1598` |
| Breach row digest | `blake3:8048a301a80ce0c1880fa14a0e386ab81a94835719037013021eb3565d52f30d` |

The door defect ticket stays open with both table paths, both digests and the quoted `program-row-absent` refusal. The breach row records the three T-SABLE-0041 stream logs in `F:\Temp`.

## Five: evidence and stream logs

| Evidence | Digest |
|---|---|
| `probes/T-SABLE-0042/gate-before-three.json` | `blake3:f6d73ba3ee347ce1aac356da62b98d81a2835118be1bf356e00a9936a30af892` |
| `probes/T-SABLE-0042/gate-after-three.json` | `blake3:ec4418a04fdffb992c60e7624528afeea6a64e6b272f918acbd507cac01861c5` |
| `probes/T-SABLE-0042/writer-three.json` | `blake3:c6e60b0c544602c32f01cfa6d98165d32652be899d40d5e4439c820b6fc6c177` |
| `probes/T-SABLE-0042/gate-eight-files-T42.json` | `blake3:35b30d8015a3c266acd969d6dbeacd26c3be92bc4680341fd6626328f5632949` |
| `probes/T-SABLE-0042/stream-8754.log` | `blake3:f7652761e8864256fc3e22bd9cea19583a7a9e7ee02c1b103056ce9c27300f38` |
| `probes/T-SABLE-0042/stream-8755.log` | `blake3:6f90f2d9c199a37f45c6f4c26719425e14c57e36fa4854f7f527f4d84fbe9af6` |
| `probes/T-SABLE-0042/stream-8756.log` | `blake3:ac48a4132c2b4348f239a82f68cc47f2436c6feb7eff2e940b2dbe0835b8e2f9` |
| `probes/T-SABLE-0042/stream-8757.log` | `blake3:f7c0fc256d56619f93cbbad6d7d859487198bb48fa832a1a0e33a665ca99dc9d` |

Each stream wrote its output into `probes/T-SABLE-0042/` and stopped in the same turn.
