# T-RUAN-0043 door program table record

## One: fault and root cause

The live door binary came from `lives/ruan/remove-declared-tree`.

It read its program table from a compile-time path.

The path came from `env!("CARGO_MANIFEST_DIR")` in `orchestration-devkit/src/act.rs`.

The function name is `program_row_file`.

A build inside a worktree baked that worktree path into the binary.

The worktree went away and the binary kept reading its dead table.

Ember hit the fault.

The door refused her `commit --worktree` and `run` calls.

The refusal name is `program-table-unreadable`.

The missing path is `lives/ruan/remove-declared-tree/orchestration-devkit/scope/programs.json`.

Ember wrote a minimal table with an empty program list there so she could commit.

The live door still reads that minimal table.

The live door answers `program-row-absent` for office rows such as `curl.exe`.

The live door refuses `run --program curl.exe` with `run-script-program-refused`.

The fixed default resolves the office register at run time through `office()`.

The fixed door accepts `--program-table <path>` or `--program-table=<path>` for an explicit table.

The flag lifts in `main.rs` before the flag rule.

The flag does not eat arguments after `--`.

## Two: governing words and issue

I read the contract through the door with suffix `@civilians`.

I read my own `AGENTS.md` through the door in full.

| Document | Bytes | Lines | Digest |
|---|---|---|---|
| Contract revision `1.2` | `85367` | `1965` | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office `AGENTS.md` | `55748` | `574` | `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059` |
| Worktree `AGENTS.md` | `56321` | `574` | `blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112` |
| Prose gate tool | | | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |

The Rule of Three quote sits in the ticket.

| Issue item | Value |
|---|---|
| Ticket | `tickets/T-RUAN-0043.md` |
| GitHub issue | `https://github.com/alacripose/systems_orchestration_manager/issues/131` |
| Issue state | Created before the fix with a signed claim |

## Three: failing test first

I added the test row to `act::selftest` before the fix.

The row name is `the-default-program-table-is-the-office-register`.

The row pins the path the default resolves to.

The row checks more than the answer alone.

I built the failing door from `lives/ruan/build/t43-work`.

The worktree held one source change and no fix.

| Failing run item | Value |
|---|---|
| Binary bytes | `7845376` |
| Selftest log | `t43-failing.log` |
| Selftest result | `453/455 held, 2 refused` |
| New row | `REFUSED the-default-program-table-is-the-office-register` |
| Failing default path | `F:/Documents/systems_orchestration_manager/lives/ruan/build/t43-work/orchestration-devkit/scope/programs.json` |
| Marker row | `REFUSED a-server-stop-reaches-the-route` |

The failing row named the worktree table as the default.

The other refused row ran the rebuilt binary without a matching scratch marker.

That row hit the marker gate.

I added the scratch marker before the passing selftest run.

## Four: fix and source commit

`act.rs` now holds `default_program_row_file`, `program_row_file_for`, `set_program_table` and a thread-local explicit table.

The default is `office()/orchestration-devkit/scope/programs.json` when present.

The fallback is `office()/scope/programs.json`.

Both `refresh_program` and the `run` program check call `program_row_file`.

`main.rs` parses the global `--program-table` flag and calls `set_program_table`.

A missing flag value refuses with `flag-value-absent`.

| Row | What it proves |
|---|---|
| `the-default-program-table-is-the-office-register` | Default path is the office register |
| `an-explicit-program-table-is-read-when-asked` | Opt-in path selects the named table |
| `a-worktree-only-row-does-not-resolve-by-default` | `gh` stays out of the office register |
| `an-explicit-worktree-row-resolves-when-asked` | `gh` resolves from the named table |

| Source item | Value |
|---|---|
| Branch | `ruan/door-office-register` |
| Source commit | `a29e18d24f650274d77309ae15127966d720e8b7` |
| Commit author | `Ruan <ruan@family>` |
| Source diff | `2` files, `120` insertions, `2` deletions |

## Five: candidate rebuild and selftest

I built the candidate through door `run --program cargo` from the worktree manifest.

The target folder is `lives/ruan/build/t43-build/target`.

| Setting | Value |
|---|---|
| Release debug | `false` |
| Strip | `symbols` |
| Incremental | `false` |
| Jobs | `2` |
| Target directory | `lives/ruan/build/t43-build/target` |
| Build directory | `lives/ruan/build/t43-build/target/build` |
| Compiler TMP and TEMP | `lives/ruan/build/t43-prep/compiler-work` |
| Manifest path helper | A `projects` junction to the office projects folder |
| Junction cleanup | The junction cannot stay after the build, so I removed it |

| Candidate item | Value |
|---|---|
| Path | `lives/ruan/build/t43-build/target/release/devkit-example.exe` |
| Bytes | `7873536` |
| Digest | `blake3:b13c7a084d514d3eb975f12e774ac842188fb1e8c1a705c1bfdf789f0ac68c4a` |
| Source digest in scratch marker | `blake3:4d09086151344608fa06533272065f131063905891120afebb5f4c546e49e36d` |
| Selftest | `458/458 held` |
| Selftest log | `t43-fixed.log` |

I ran the full selftest from the office root.

The scratch marker sat at `t43-rebuilt-marker.json`.

## Six: both answers with the rebuilt binary

I ran the candidate binary from the office root.

The environment set `DEVKIT_ROOT` to the office.

The candidate reads the office register by default.

The live door reads the dead worktree table and misses office rows.

| Check | Door | Answer |
|---|---|---|
| `program-refresh --program curl.exe` | Live old | `program-row-absent` |
| `run --program curl.exe -- --version` | Live old | `run-script-program-refused` |
| `program-refresh --program curl.exe` | Candidate default | Held, `program-digest-current`, path `C:/Windows/System32/curl.exe` |
| `run --program curl.exe -- --version` | Candidate default | Held, exit `0`, stdout `curl 8.18.0 (Windows) libcurl/8.18.0 Schannel zlib/1.3.1 WinIDN WinLDAP` |
| `program-refresh --program gh` | Candidate default | `program-row-absent` |
| `run --program gh -- --version` | Candidate default | `run-script-program-refused` |
| `program-refresh --program gh --program-table lives/ruan/build/t43-work/orchestration-devkit/scope/programs.json` | Candidate opt-in | Held, `program-digest-current`, path `C:/Program Files/GitHub CLI/gh.exe` |
| `run --program gh --program-table... -- --version` | Candidate opt-in | Held, exit `0`, stdout `gh version 2.100.0 (2026-09-03)` |
| `program-refresh --program gh --program-table=...` | Candidate opt-in | Held, `program-digest-current` |
| `program-refresh --program curl.exe --program-table...` | Candidate opt-in | `program-row-absent` |

The real-world sanity check is the `curl.exe` run with real output.

The opt-in run shows the worktree-only row `gh` resolves only when asked.

The receipt files sit under `lives/ruan/build/t43-prep` with prefix `t43-proof-`.

## Seven: register digests and rows

| Table | Path | Rows | Digest |
|---|---|---|---|
| Office register | `orchestration-devkit/scope/programs.json` | `26` | `blake3:e3a7b6e80cc6cb5e274658085f2b0ab9046cc7604d0f24047885477e7bfb5508` |
| Worktree table | `lives/ruan/build/t43-work/orchestration-devkit/scope/programs.json` | `10` | `blake3:a58346d7786112b63bc77ba76af358a263bd614c57dab6c78aae925c7aee039a` |
| Dead table | `lives/ruan/remove-declared-tree/orchestration-devkit/scope/programs.json` | `0` | `blake3:06ccc08f0291bf158c8b8cdab1fca8df55b8866d16c8ba5b0a7237777b8a1d9d` |

The office row `curl.exe` sits in the office register only.

The worktree-only row `gh` sits in the worktree table only.

## Eight: swap runbook and live state

I wrote the runbook through the door before the swap attempt.

The runbook sits in the gate folder.

The first holder check matched zero processes.

The repeat check ran immediately before install and matched one process.

| Holder field | Value |
|---|---|
| First check time | `2026-12-23T14:33:20Z` |
| Repeat check time | `2026-12-23T14:37:35Z` |
| Process ID | `21456` |
| Process name | `devkit-example.exe` |
| Executable path | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe` |
| Command line | `... devkit-example.exe stream 8742 30000` |
| Process start | `2026-12-23T14:34:08Z` |
| Parent process | `18468` `cmd.exe` `lives/ruan/marlowe-watch/probes/marlowe-watch/desk-stream-task.cmd` |
| Listeners | `127.0.0.1:8742` and `192.168.0.2:8842` |
| Handle | Open executable image handle on the live binary |

The swap stopped before the install call.

I did not replace the live binary behind Ala's back.

The live binary digest stays in the table below.

The live door still reads the dead table and still misses office rows.

| Live state after the stop | Value |
|---|---|
| Live binary digest | `blake3:075801cdcc2073a14fd8d88cbf85eb35ce0bb059c74e62a6a95795bd45a41498` |
| Office register digest | `blake3:e3a7b6e80cc6cb5e274658085f2b0ab9046cc7604d0f24047885477e7bfb5508` |

The swap needs Ala to close the desk stream process or name a safe window.

Then rerun `lives/ruan/build/t43-prep/t43-swap.js`.

## Nine: prose, gate, streams and Debian

The family prose writer and pinned gate ran through the devkit stream using the `script` route.

The gate tool digest sits in the governing words table.

The gate folder holds copies of the ticket, this record, the runbook and the gate output.

The pinned gate ran through the devkit stream and answered pass with zero findings.

The gate output sits in the gate folder.

| Gate item | Value |
|---|---|
| State | `pass` |
| Findings | `0` |
| Output | `probes/T-RUAN-0043/gate/gate-output.txt` |

The lifestream post held true over TLS.

| Lifestream item | Value |
|---|---|
| Session | `desk-21456-1798036448807` |
| Message digest | `blake3:15925373a5a094d9dc857ed43ebea61aeac14b4810c0ee0cad5d68d8c252a771` |

The Debian read held true through the door.

| Debian item | Value |
|---|---|
| Host | `192.168.0.15` |
| Path | `/etc/os-release` |
| Name | `Debian GNU/Linux 13 (trixie)` |
| Bytes | `286` |
| Lines | `10` |
| Digest | `blake3:d23b2bc9b14f1e18b5fa208ae2a145dfc7e09bacd1edb9063e6a6277eadc36d9` |
| Transport | `wsl.exe -d Debian -u root -- ssh root@192.168.0.15` |

## Ten: branch and file map

| Branch item | Value |
|---|---|
| Branch | `ruan/door-office-register` |
| Base | `b831f642a05c49c7045295021a63196e051f40cd` |
| Source commit | `a29e18d24f650274d77309ae15127966d720e8b7` |
| Ticket | `tickets/T-RUAN-0043.md` |
| Issue | `https://github.com/alacripose/systems_orchestration_manager/issues/131` |
| Record | `probes/T-RUAN-0043/door-program-table.md` |
| Runbook | `probes/T-RUAN-0043/swap-runbook.md` |
| Evidence folder | `probes/T-RUAN-0043/evidence` |
| Gate folder | `probes/T-RUAN-0043/gate` |

The evidence copies hold selftest logs, proof receipts, build receipts and holder checks.

They also hold register hashes, lifestream readings, Debian readings and the swap stop receipt.

The gate copies hold the ticket, this record, the runbook and the gate output.
