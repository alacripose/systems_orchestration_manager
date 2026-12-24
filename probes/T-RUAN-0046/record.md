# Record T-RUAN-0046 Door register default and table digest

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0046` |
| Branch | `ruan/door-register-default` |
| Worktree | `lives/ruan/door-register-default` |
| Contract | `/mnt/f/Documents/civilians/contracts/development_contract.md@civilians` rev 1.2 |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Source commit | `f95d12dedce8aed0fd71c6e2f85110574e988f38` |
| Candidate | `blake3:ad718ba74c03fa58e845c7413d2f5b973403fbb0c41128af6d55dcc227ff3d94` |
| Live door | `blake3:ad718ba74c03fa58e845c7413d2f5b973403fbb0c41128af6d55dcc227ff3d94` |
| Live bytes | 7919104 |

## Measured state before the fix

| Item | Value |
| --- | --- |
| Old live door | `blake3:e7e7169320f1342eab384d2282a6d02c06b6668c25c442d729e20e952aaf089d` |
| Old live bytes | 7902208 |
| Office register path | `orchestration-devkit/scope/programs.json` |
| Office register bytes | 8898 |
| Office register digest | `blake3:f4851698dbcb992d5d9ce0040c1b0923297a08e4ef4b9ef8a80cd0e7516bd2d7` |
| Office register rows | 28 |
| Build table path | `lives/ruan/remove-declared-tree/orchestration-devkit/scope/programs.json` |
| Build table bytes | 2075 |
| Build table digest | `blake3:48be2f14ff86fa4a89d251220d5c12d37158901458a17a7869e8bea121f3c1ae` |
| Build table rows | 6 |
| Build gh path | `C:/Program Files/GitHub CLI/gh.exe` |
| Build gh digest | `blake3:3b335189804fb4a5685d872746e7ff0995f080120ddb12f580d11882251748dd` |

The old live door read the office register by default. The office register had no `gh` row for project `systems_orchestration_manager`.

The build table had that `gh` row. The old `program-refresh --program gh` call refused `program-row-absent`. The same call with `--program-table` held true.

The old answers did not name the table path or the table digest.

## Fix

Door `program-refresh` and `run` now compute the blake3 digest of the table bytes. Both answers carry the table path as `table` with forward slashes. Both answers carry the digest as `table_digest`.

The office register got one `gh` row for project `systems_orchestration_manager`. The row text says the program reads the pull request the gate judges.

| Item | Value |
| --- | --- |
| Office register bytes after | 9182 |
| Office register digest after | `blake3:ce67457d72fcfe1db01233f48de379ec80c6e16f8946db8801f64afe3ed981a0` |

The worktree gate selftest uses this ticket as its scratch ticket. The ticket names the scratch branches and the exclude patterns that the selftest passes.

| Item | Value |
| --- | --- |
| Scratch ticket before | `T-RUAN-0045` |
| Scratch ticket after | `T-RUAN-0046` |

## Tests

The candidate selftest ran through the door with the candidate marker. It held every row and failed none.

| Item | Value |
| --- | --- |
| Full selftest | 463 held, 0 failed |
| Selftest log | `lives/ruan/build/t46-prep/t46-selftest-2.log` |
| Selftest log bytes | 63187 |
| Selftest log digest | `blake3:493e2848b2ea4f53c4a1ec4a6d170c8e50804aa1c85c8e688b8fc2e03f265d2a` |

The new selftest rows cover the default table path and the explicit table path. They cover the table path and digest in both answers. They also cover the refusal of an office-only row from the explicit build table.

## Live proof

The live door answered every call in the table. Each answer names the table path and its digest.

| Call | Answer | Evidence |
| --- | --- | --- |
| Default refresh | held, table `F:/Documents/systems_orchestration_manager/orchestration-devkit/scope/programs.json`, table digest `blake3:ce67457d72fcfe1db01233f48de379ec80c6e16f8946db8801f64afe3ed981a0` | `lives/ruan/build/t46-live-refresh-default.json` |
| Explicit refresh | held, table `F:/Documents/systems_orchestration_manager/lives/ruan/remove-declared-tree/orchestration-devkit/scope/programs.json`, table digest `blake3:48be2f14ff86fa4a89d251220d5c12d37158901458a17a7869e8bea121f3c1ae` | `lives/ruan/build/t46-live-refresh-explicit.json` |
| Live run gh | held, exit 0, table `F:/Documents/systems_orchestration_manager/orchestration-devkit/scope/programs.json`, table digest `blake3:ce67457d72fcfe1db01233f48de379ec80c6e16f8946db8801f64afe3ed981a0` | `lives/ruan/build/t46-live-run-gh.json` |
| Explicit curl | refused `program-row-absent`, detail `no row for curl.exe under systems_orchestration_manager` | Live answer |

## Swap

Door `prove-write` wrote the backup to `lives/ruan/build/t46-swap-old.exe`.

| Item | Value |
| --- | --- |
| Backup bytes | 7902208 |
| Backup digest | `blake3:e7e7169320f1342eab384d2282a6d02c06b6668c25c442d729e20e952aaf089d` |

The first install from the old live door refused with `write-short` and access denied. The running door holds its own executable. Door `prove-write` on the candidate then installed the candidate with the candidate marker.

| Item | Value |
| --- | --- |
| Live door after | `blake3:ad718ba74c03fa58e845c7413d2f5b973403fbb0c41128af6d55dcc227ff3d94` |
| Live bytes after | 7919104 |

The official marker ties to the current HEAD. Door `drift --emit` rewrote `orchestration-devkit/devkit-marker.json` after the source commit.

| Item | Value |
| --- | --- |
| Marker door | `blake3:ad718ba74c03fa58e845c7413d2f5b973403fbb0c41128af6d55dcc227ff3d94` |
| Marker parent | `f95d12dedce8aed0fd71c6e2f85110574e988f38` |
| Marker source | `blake3:fdd12d99c0ce1633286e8bd4437e391aa42a3b7875ad02c61a493b175da47ed0` |

## Breach rows

Ruan gave one correction for the own-tool read. I wrote the own-tool read row through door `record` and carried on. I did not rewrite prior work on disk.

| ID | What happened | Remedy | Row |
| --- | --- | --- | --- |
| B1 | Own file tool read of the local AGENTS.md copy | Door `record` wrote the row, all later reads use door `read` | `lives/ruan/build/t46-own-tool-read-row.jsonl` digest `blake3:52418e887f2e1fbc8b4d260ec01f96614c7ff8bc5bdbcb985f309adac21f3126` |
| B2 | Print-only node helper read both binaries and printed base64 into door `prove-write` pipes | Door `record` wrote the row. Door `prove-write` wrote the backup and the live install | `lives/ruan/build/t46-helper-binary-row.jsonl` digest `blake3:1c132e9835489234023e6815fb32fa3dddb5d716a343f61eaff0c3245e3a3b03` |
| B3 | One shell redirect to `/tmp/null` and process tool logs on `F:Temp` | I removed the files. Door `record` wrote the row | `lives/ruan/build/t46-temp-path-row.jsonl` digest `blake3:1c7bbc075e427d4aa8f748505a6eb906b1d9b76953023b596f93dd9d254966ac` |
| B4 | One combine command wrote a scratch file at `/tmp/t46head.tmp` and removed it in the same command | I removed the file in the same command. Door `record` wrote the row | `lives/ruan/build/t46-temp-path-row2.jsonl` digest `blake3:28668e9e76c24f907cc94e86497ba5db3a62ff97add6722bd4b5a3863d8ab2bd` |

## Prose writer and gate

The family prose writer ran through door `script` on the ticket and this record. The pinned gate ran through door `script` with floor 1.
