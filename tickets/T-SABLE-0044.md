# T-SABLE-0044: check the program table the live door reads

Status: closed. Opened 2026-12-23 (year 2026) by Sable on Buffy instruction. Project: `systems_orchestration_manager`.

| Field | Value |
|---|---|
| Branch | `sable/digest-chain-followup` |
| Worktree | `lives/sable/digest-chain-followup` |
| Base | `main` |
| Commit author | `Sable <sable@family>` |
| Ticket suffix | `T-SABLE-0044 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager` |
| GitHub issue | `https://github.com/alacripose/systems_orchestration_manager/issues/145` |
| Door defect issue | `https://github.com/alacripose/systems_orchestration_manager/issues/143` |
| Door defect ticket | `tickets/T-SABLE-0043.md` |
| Task issue | `https://github.com/alacripose/systems_orchestration_manager/issues/142` |
| Record | `probes/T-SABLE-0044/record.md` |

## One: objective and result

Buffy brief of 2026-12-23 (year 2026): make the live door table check permanent. The check shows whether the live door reads the office table for `stream-gate-runner.exe`.

Sable created this ticket first.
Sable then opened the GitHub issue in the link table.
Sable stored the office table digest in the expected table file.

Sable wrote the small Rust check.
Sable built it with the family rustc profile.
Sable ran it through the door from the office root.

The live door answered `program-digest-current` with the runner path and digest.
The live door named no program table path and no table digest.
The check recorded `program-table-path-absent` and exit code `3`.

The check did not guess a table path.
The door swap has not landed.

## Two: evidence at closure

| Item | Value |
|---|---|
| Expected table path | `orchestration-devkit/scope/programs.json` |
| Expected table bytes | `8898` |
| Expected table digest | `blake3:f4851698dbcb992d5d9ce0040c1b0923297a08e4ef4b9ef8a80cd0e7516bd2d7` |
| Expected file digest | `blake3:7e3b3f61f5fc02d3675f2af606edfffcdc754833d8d972e539f3ba9fa4aee44a` |
| Check source | `probes/T-SABLE-0044/check_program_table.rs`, `blake3:f5c19912079b11d96a49098a993525ee0e65f3ccdaeff19b5fd314cbbc9f1442` |
| Check binary | `lives/sable/build/check-program-table.exe`, `blake3:52d681b4c812d0930b2334a3616a573374b8cc3eabcb5384481255f00ee0fd5e` |
| Run receipt | `probes/T-SABLE-0044/check-run.json`, `blake3:361fe0930beb7b1923e553862c494bf7a928274805e3bca8ce27a662b2055467` |
| Run refusal | `program-table-path-absent` |
| Run exit code | `3` |
| Door answer path | `F:/Documents/systems_orchestration_manager/lives/sable/build/stream-gate-runner.exe` |
| Door answer digest | `blake3:acbcd79e0f74052e7c19bdc9f97db80532aa8ba1dfa0664aa7f52f5cb5e85773` |
| Door table path answer | `none` |
| Door table digest | `none` |
| Record row | `logs/authority/2026-12-23-t44-program-table-check.jsonl`, `blake3:8317cb445b641436c20d01a0a4f8a8088ee1d13bd6e2b12ff86d574696f25dc9` |
| Issue 142 closure comment | `https://github.com/alacripose/systems_orchestration_manager/issues/142#issuecomment-8004471092` |
| AGENTS rule digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |

## Three: ticket fields (contract clause 17)

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-SABLE-0044`, `systems_orchestration_manager` |
| 2. Originating decision | Buffy brief of 2026-12-23. Buffy is an orchestrating civilian and a separate AI agent, not Ala. Sable is not Ala. |
| 3. Governing contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | The check asks the live door which program table it reads. It compares the named table digest against the stored office table digest. It records the real run and writes the stream-output rule into `AGENTS.md`. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `ticket`, `record`, `run`, `commit`, `push`, `lifestream`, `envelope` |
| 7. Source material | `probes/T-SABLE-0043/issue-body.md`, `probes/T-SABLE-0041/route-record.md`, `orchestration-devkit/scope/programs.json`, `lives/ruan/remove-declared-tree/orchestration-devkit/scope/programs.json`, `AGENTS.md` |
| 8. Dependencies | Live door binary `blake3:075801cdcc2073a14fd8d88cbf85eb35ce0bb059c74e62a6a95795bd45a41498`, release keys, rustc, git and the GitHub token |
| 9. Expected changes | Check program and evidence under `probes/T-SABLE-0044/`, issue, door record row, `AGENTS.md` rule, commit and lifestream post |
| 10. Acceptance criteria | The check asks the live door for the table path and hashes that file. A mismatch exits non-zero with `program-table-stale` and prints both paths and digests. A match prints `program-table-current` and the record row carries both digests and the ticket id. |
| 11. Tests and probes | Run the check through the door from the office root now. Run it again after the live door swap. |
| 12. Evidence requirements | Keep the expected table read, check source and binary digests. Keep the real run answer, exit code and record row. Keep the issue URL, commit hash and lifestream receipt. |
| 13. External side effects | Post one comment on issue #142. Open one GitHub issue linking #143 and write one `AGENTS.md` rule. Commit and push the branch, then post one lifestream result. |
| 14. Human approvals | Buffy brief of 2026-12-23 covers this work |
| 15. Delegation | None |
| 16. Risks | The live door does not name its loaded table path. The check records that absence plainly and does not guess a path. |
| 17. Completion and refusal | Complete when the check, stored expectation and real run exist. Complete when the record row, issue and rule exist. Complete when the commit, push and lifestream post match this ticket. |

## Four: stream-output rule and ticket note

A stream writes its log into a named folder inside the declared project.
A stream stops in the same turn.
No stream log goes to `F:\Temp` or any temp, tmp or `.work` path.

Sable wrote this rule into office `AGENTS.md` through the door.
The office digest moved from the before digest to the after digest.

| AGENTS item | Value |
|---|---|
| Before digest | `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059` |
| After digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Ticket note | `T-SABLE-0044` keeps the note in `tickets/T-SABLE-0044.md`. |

This note stays in the ticket.
