# T-RUAN-0043: door program table reads the office register

| Field | Value |
|---|---|
| Status | Source fixed and tested, docs committed, branch pushed, live swap stopped at runbook |
| Opened | 2026-12-23 by Ruan on Buffy direction |
| Project | `systems_orchestration_manager` |
| Subject repository | `F:/Documents/civilians` |
| Branch | `ruan/door-office-register` |
| Worktree | `lives/ruan/build/t43-work` |
| Base | `b831f642a05c49c7045295021a63196e051f40cd` |
| Issue | `https://github.com/alacripose/systems_orchestration_manager/issues/131` |
| Commit author | `Ruan <ruan@family>` |
| Route | Door program table |
| Record | `probes/T-RUAN-0043/door-program-table.md` |
| Runbook | `probes/T-RUAN-0043/swap-runbook.md` |
| Evidence folder | `probes/T-RUAN-0043/evidence` |
| Gate folder | `probes/T-RUAN-0043/gate` |

## One: instruction and governing words

Buffy is an orchestrating civilian and a separate AI agent.

She asked for the live door to read the office register and to prove that reading.

The running door binary came from `lives/ruan/remove-declared-tree`.

That worktree no longer holds the source it once held.

Ember hit the fault tonight.

The door refused her `commit --worktree` and `run` calls.

The refusal name is `program-table-unreadable`.

The missing path is `lives/ruan/remove-declared-tree/orchestration-devkit/scope/programs.json`.

Ember wrote a minimal table there so she could commit.

That minimal table holds an empty program list.

The live door still trusts that dead worktree table.

Every civilian that touches the door pays for it.

I read the contract through the door with suffix `@civilians`.

I read my own `AGENTS.md` through the door in full.

| Document | Bytes | Lines | Digest |
|---|---|---|---|
| Contract revision `1.2` | `85367` | `1965` | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office `AGENTS.md` | `55748` | `574` | `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059` |
| Worktree `AGENTS.md` | `56321` | `574` | `blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112` |
| Prose gate tool | | | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |

The Rule of Three quote reads:

> "the third pattern instance triggers refactoring and deduplication, never the first or second."

Every rule of the direction held.

Branch only, never `main`, no Codex, no Claude Code and no temporary paths.

## Two: case and proof

| Case | Expected | State |
|---|---|---|
| Failing case first | Worktree build reads its own table and misses office rows | Held: failing selftest refused the new row |
| Default after fix | Office register answers by default | Held: candidate selftest passed and `curl.exe` resolves |
| Worktree-only row default | Does not resolve without opt-in | Held: `gh` answers `program-row-absent` and refusal |
| Explicit opt-in flag | Named build-tree table answers when asked | Held: flag resolves `gh` and misses `curl.exe` |
| Rebuild | Small Rust profile, stripped, no incremental | Held: candidate bytes and digest in table |
| Real-world sanity | Rebuilt binary resolves an office program row | Held: `curl 8.18.0 (Windows)` stdout |
| Swap runbook | Written through the door with lock stop rule | Held: written before swap and stop recorded |
| Live swap | Swap if no process holds old binary | Stopped at runbook because a process holds the binary |
| Selftest | Full selftest passes and count recorded | Held: candidate selftest `458/458 held` |
| Debian report | Read through the door | Held: Debian GNU/Linux 13 trixie, host `192.168.0.15` |
| Lifestream | Signed in or refusal recorded with no pass | Held: TLS post accepted |
| Prose writer and gate | Run through devkit stream | Pass: gate state pass, findings 0 |

## Three: clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-RUAN-0043`. `F:/Documents/systems_orchestration_manager`. Subject repository `F:/Documents/civilians` |
| 2. Owner instruction | Buffy gave the office register default, failing test, fix, rebuild, proof and runbook |
| 3. Governing clause | Contract revision 1.2 digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`. Office digest `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059` |
| 4. Exact objective | Make the live door read the office register by default and keep opt-in for a build-tree table |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals` |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager/lives/ruan/build/t43-prep`, `F:/Documents/systems_orchestration_manager/lives/ruan/build/t43-build` |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager/lives/ruan/build/t43-work`, `F:/Documents/systems_orchestration_manager/tickets` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `run`, `status`, `ticket`, `issue`, `envelope` |
| 6. Permitted tools | `prove-write`, `write`, `worktree`, `worktree-remove`, `remove-tree`, `commit`, `push` |
| 6. Permitted tools | `script`, `selftest`, `index-add`, `drift`, `agents-mark`, `debian-read`, `lifestream` |
| 7. Source material | `orchestration-devkit/src/main.rs`, `orchestration-devkit/src/act.rs`, `orchestration-devkit/src/worktree_remove.rs`, `F:/Documents/civilians/contracts/development_contract.md` |
| 8. Dependencies | Door binary, release keys, cargo, rustc and git |
| 9. Expected changes | Branch adds the table fix, failing and passing tests, ticket, record, runbook, evidence and gate copies |
| 10. Acceptance criteria | Office register answers by default and the worktree-only row stays out. The opt-in flag works. Rebuilt binary proves both answers |
| 11. Tests and probes | Failing selftest row before fix. Passing selftest after fix. Binary answers for both tables |
| 12. Evidence requirements | Source digest, failing and passing answers, binary bytes and digest, register digest, selftest log and gate copies |
| 13. External side effects | Branch commits and branch push. Ticket write and GitHub issue. Lifestream post |
| 14. Human approvals | Buffy direction of 2026-12-23 |
| 15. Delegation | None |
| 16. Risks | A rebuilt door can change route behaviour. The selftest and real row proof check the change. A running desk stream process blocks the live swap |
| 17. Completion and refusal | Finish on branch with ticket, record, evidence, commit and push. Never use `main`, Codex or Claude Code, or route past a refusal |

## Four: fault and root cause

The door chose its program table with a compile-time source path.

That path came from `CARGO_MANIFEST_DIR`.

A build inside a worktree baked that worktree path into the binary.

The worktree later went away.

The binary kept reading its dead table.

The fix resolves the office register at run time through `office()`.

I added an explicit `--program-table` flag for a build-tree table.

The default table is the office register.

A worktree table never serves as the default.

The sparse worktree leaves out `projects`, `artifacts`, `logs`, `legacy-devkit`, `evidence`, `lives`, `devkit`, `docs` and `runlogs`.

## Five: test first and proof

The failing row is `the-default-program-table-is-the-office-register`.

It pins the path the default resolves to.

The failing binary came from the worktree before the fix.

The failing detail named the worktree table as the default.

The passing rows after the fix pin the default path, the opt-in path and both answers.

| Check | Answer |
|---|---|
| Failing binary bytes | `7845376` |
| Failing selftest | `453/455 held, 2 refused` |
| Passing selftest | `458/458 held` |
| Source commit | `a29e18d24f650274d77309ae15127966d720e8b7` |
| Live old `program-refresh --program curl.exe` | `program-row-absent` |
| Candidate default `program-refresh --program curl.exe` | Held, `program-digest-current`, `C:/Windows/System32/curl.exe` |
| Candidate default `run --program curl.exe -- --version` | Held, exit `0`, `curl 8.18.0 (Windows) libcurl/8.18.0 Schannel zlib/1.3.1 WinIDN WinLDAP` |
| Candidate default `program-refresh --program gh` | `program-row-absent` |
| Candidate default `run --program gh -- --version` | `run-script-program-refused` |
| Candidate opt-in `program-refresh --program gh --program-table <worktree table>` | Held, `program-digest-current`, `C:/Program Files/GitHub CLI/gh.exe` |
| Candidate opt-in `run --program gh --program-table <worktree table> -- --version` | Held, exit `0`, `gh version 2.100.0 (2026-09-03)` |
| Candidate opt-in `program-refresh --program curl.exe --program-table <worktree table>` | `program-row-absent` |

## Six: rebuild and readings

I built the candidate through door `run --program cargo` from the worktree manifest.

The small Rust profile used `debug = false`, `strip = "symbols"`, `incremental = false` and one target folder.

| Item | Value |
|---|---|
| Live binary before | `7838720` bytes, `blake3:075801cdcc2073a14fd8d88cbf85eb35ce0bb059c74e62a6a95795bd45a41498` |
| Candidate binary | `7873536` bytes, `blake3:b13c7a084d514d3eb975f12e774ac842188fb1e8c1a705c1bfdf789f0ac68c4a` |
| Office register | `26` rows, `blake3:e3a7b6e80cc6cb5e274658085f2b0ab9046cc7604d0f24047885477e7bfb5508` |
| Worktree table | `10` rows, `blake3:a58346d7786112b63bc77ba76af358a263bd614c57dab6c78aae925c7aee039a` |
| Dead table | `0` rows, `blake3:06ccc08f0291bf158c8b8cdab1fca8df55b8866d16c8ba5b0a7237777b8a1d9d` |

The live binary was not swapped.

The candidate binary proved both answers above.

The live binary still reads the dead table and still misses office rows.

## Seven: swap runbook and live state

The runbook sits in the gate folder.

It states what stops a swap: a running process or an open handle on the live binary.

The first holder check matched zero processes.

The repeat check matched one process.

| Holder | Value |
|---|---|
| Process ID | `21456` |
| Name | `devkit-example.exe` |
| Command line | `... devkit-example.exe stream 8742 30000` |
| Executable path | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe` |
| Parent | `18468` `cmd.exe` `lives/ruan/marlowe-watch/probes/marlowe-watch/desk-stream-task.cmd` |
| Listeners | `127.0.0.1:8742` and `192.168.0.2:8842` |
| Handle | Open executable image handle on the live binary path |

The swap stopped before the signed write.

The live binary digest stays in the table below.

Ala needs to close the desk stream process or name a safe window.

Then rerun `lives/ruan/build/t43-prep/t43-swap.js`.

| Live state after the stop | Value |
|---|---|
| Live binary digest | `blake3:075801cdcc2073a14fd8d88cbf85eb35ce0bb059c74e62a6a95795bd45a41498` |
| Office register digest | `blake3:e3a7b6e80cc6cb5e274658085f2b0ab9046cc7604d0f24047885477e7bfb5508` |

## Eight: prose, gate, evidence and breaches

The family prose writer ran through the devkit stream on the ticket, record and runbook.

The pinned gate ran through the devkit stream and answered pass with zero findings.

The prose gate tool digest sits in the governing words table.

The gate output sits in the gate folder.

| Gate item | Value |
|---|---|
| State | `pass` |
| Findings | `0` |
| Output | `probes/T-RUAN-0043/gate/gate-output.txt` |

The evidence folder holds selftest logs, proof receipts, build receipts and holder checks.

It also holds register hashes, lifestream readings, Debian readings and the swap stop receipt.

The gate folder holds copies of the ticket, record, runbook and gate output.

The lifestream signed in over TLS and accepted the post.

The Debian read held true.

| Debian item | Value |
|---|---|
| Host | `192.168.0.15` |
| Name | `Debian GNU/Linux 13 (trixie)` |
| Digest | `blake3:d23b2bc9b14f1e18b5fa208ae2a145dfc7e09bacd1edb9063e6a6277eadc36d9` |

## Nine: handoff

The branch holds the fix, tests, ticket, record, runbook, evidence and gate copies.

I committed the source and the docs with author `Ruan <ruan@family>`.

I pushed the branch and read the remote ref back.

The remote ref matches the delivery commit.

The live binary remains the old build because the desk stream process holds it.

Ala needs to close that process or give a safe window for the close.

After the close, rerun the holder check and `t43-swap.js`.

The swap script installs the candidate, emits the official marker and checks both digests and the live selftest.

| Delivery item | Value |
|---|---|
| Branch | `ruan/door-office-register` |
| Base | `b831f642a05c49c7045295021a63196e051f40cd` |
| Source commit | `a29e18d24f650274d77309ae15127966d720e8b7` |
| Delivery commit | `31587ee8a3794a5317bd7b86974725de73c41245` |
| Push head | `31587ee8a3794a5317bd7b86974725de73c41245` |
| Remote ref read | `31587ee8a3794a5317bd7b86974725de73c41245` |
| Remote branch | `refs/heads/ruan/door-office-register` |

## Ten: handback

The final reply carries handback questions and needs from Ala.

The office register does not answer by default yet on the live door.

The rebuilt candidate binary answers from the office register by default.

The live swap waits on Ala and the desk stream process.
