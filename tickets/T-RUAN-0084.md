# T-RUAN-0084 Fix the returned command field for the oracle route

Ruan (he and him) opened this ticket as orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0084`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of `2026-12-25` for `T-RUAN-0084`. |
| 3. Governing clause | Contract revision `1.2` clauses `16`, `17` and `18`. |
| 4. Exact objective | Fix only the returned command field of the oracle route. Add an argv array and a quoted display string with its declared shell. Prove one negative control fails and one negative control arrives as one argument. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals`, `F:/agent_god_build/targets/office`, `C:/Users/ala/Documents/shploingus-clean` |
| 6. Permitted tools | Door `read`, `list`, `search`, `hash`, `replace`, `envelope`, `script`, `record`, `run`, `oracle`, `commit` and `push` routes. No `swap`, install, live marker write, README write or new route. |
| 7. Branch and worktree | `ruan/t-ruan-0057-llvm-install`, `lives/ruan/t-ruan-0057-llvm-install` |
| 8. Source material | W57 door source `src/routes.rs` and `src/main.rs`, plus `orchestration-devkit/routes.json`. |
| 9. Dependencies | Release keys, prose writer, pinned gate and shared candidate target directory. |
| 10. Expected changes | The oracle route returns an argv array and a shell-quoted display string. It rejects a row with no explicit digest field. No route widens. |
| 11. Acceptance criteria | One negative control fails. One negative control shows a space and quote token arrives as one argument. The sorted permit list stays unchanged. |
| 12. Tests and probes | Build the small Rust candidate with the shared target. Run the oracle route for both controls and record receipts. |
| 13. Evidence requirements | Keep source digests, build result, control receipts, gate receipts, commit and push receipts and Lifestream refusal receipts. |
| 14. External side effects | Branch commits and push on `ruan/t-ruan-0057-llvm-install`. No live door swap, live marker re-issue, README change or new route. |
| 15. Required human approvals | Buffy instruction of `2026-12-25` covers this piece. Ala alone decides the live door swap. |
| 16. Delegation permissions | None |
| 17. Known risks and unresolved matters | Ala still decides the live door swap. The candidate marker fixture stays in the probe lane only. |
| 18. Completion and refusal conditions | Complete when both controls run, the permit list holds, prose and gates pass, and the branch push holds. The live door stays at `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. |

## One: docket

Ruan changed only `src/routes.rs` on the branch named in the table. The change fixes the returned command field and the missing digest refusal.

No route grows and no root grows. The live door stays at its pinned digest. The live marker stays untouched.

The office README stays at `blake3:d06a331c4d06e14e8229fd2c5877d62d23c56bdd66aa0b45e8d06aac4c608e72`. `routes.json` and `scope/programs.json` stay unchanged. `oracle` stays the approved door word.

## Two: command field

`oracle_run` now returns `argv`. `argv` holds the program path first and each argument as one item. Every data argument stays one inert argument.

`oracle_run` also returns `command` as a display string quoted for `posix` sh. Each data argument gets one single quote pass. Each embedded single quote becomes the POSIX escape form.

`command_shell` names `posix`. `command_runnable` says true for that POSIX string. `command_note` tells a reader to use `argv` for cmd.exe or PowerShell.

The route returns both codes. `exit` holds the program code and `door_exit` holds the door code. A declared row with no explicit `digest` field refuses with `oracle-digest-unpinned` and names field `digest`.

## Three: permits, build and advice

| Item | Digest or value |
| --- | --- |
| Sorted permit list before | `blake3:899283d6fbcb595bed11edcc8af28bea0e5233c2f275ee4c2e4e92e173bb5e98` |
| Sorted permit list after | `blake3:899283d6fbcb595bed11edcc8af28bea0e5233c2f275ee4c2e4e92e173bb5e98` |
| Permit counts | five routes, thirty-one programs |
| `routes.json` digest | `blake3:0bd6bf0ad3aa2e7d9a255d4507198dbd30de354e9ec64c48e5a89f37dbf1d1bf` |
| `scope/programs.json` digest | `blake3:ce615e1035b3feea6e161afc6499b32d9774692aaba7c991ccda2ae4bee19f25` |
| `src/routes.rs` after | `blake3:9151cb18830f94b7116c8f99f6f59577cffe45c28ff63da6292777b3fbc22dbc` |
| Candidate binary | `blake3:293509cffa4fbc069e47d6abffc20f81d0df196752c5546e83900f6d05a8b44d` |
| Candidate marker fixture | `blake3:cb6867700110ba652ede4b1fa1b10e81eb41b7ab13b365b4a9f78f9b27e8c52b` |
| Candidate marker fixture path | `probes/T-RUAN-0084/candidate-marker.json` |
| Build exit | `0` |
| Build held | `true` |

The sorted permit list holds five routes and thirty-one programs. The before and after files match byte for byte. Ruan built the candidate through the door `run` route with cargo and the shared target.

The candidate marker fixture stays in the probe lane only. It does not enter the branch receipt set.

Advice for Ala: use the candidate digest and the lane marker fixture path in the table. She decides on the live swap.

## Four: controls

| Control | Ticket token | `argv` ticket entry | State | Program exit | Door exit | Stdout digest |
| --- | --- | --- | --- | --- | --- | --- |
| Normal pass | `T-RUAN-0084 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager` | same token as one item | `ok` | `0` | `0` | `blake3:1c39e8a3028cdd0adc42568db9544238b991131668bc03719eb3b304db10a0f` |
| Weird ticket pass | `T-RUAN-0084 x' y` | `T-RUAN-0084 x' y` as one item | `ok` | `0` | `0` | `blake3:1c39e8a3028cdd0adc42568db9544238b991131668bc03719eb3b304db10a0f` |
| Old unquoted shell control | `T-RUAN-0084 x' y` | not reached | `refused` | `2` | `0` | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` |
| New quoted shell control | `T-RUAN-0084 x' y` | one token line | `ok` | `0` | `0` | `blake3:82043b84d769be2711025e8c657578ca2af9f3486adb7ec497c37c5777f15024` |

The weird control passes the ticket token as one subprocess argument. The receipt `argv` holds that token as one item. The receipt `ticket` field repeats the token exactly.

The display string quotes the embedded single quote with the POSIX form. The shell negative control shows the old unquoted string fails with a shell syntax error. The new quoted string exits cleanly and prints the token on one line.

The shell control receipt carries both strings and the stdout digest in the table.

## Five: real-world check

| Item | Value |
| --- | --- |
| Input path | `probes/T-HESPER-0040/real-world-input.txt` |
| Input owner | Hesper, admitted by this ticket |
| Decision | FormatId hash |
| Input digest | `blake3:bcb6cde3588466c5ecb8e26e41ccbcac8d47412d1104a4b380a17ef8705f668e` |
| Oracle hash id | `6f70656e6c6f636b2e6275696c642f3766303038646136663561313935386130366333356134643336336166306537` |
| Pass stdout digest | `blake3:1c39e8a3028cdd0adc42568db9544238b991131668bc03719eb3b304db10a0f` |

The oracle decides a FormatId hash over Hesper's input file named in the table. The exact input file digest is the blake3 value in the table. The oracle returns the real hash id in the table.

## Six: gate, commit and push

Ruan writes this prose first. The pinned gate runs on this ticket with pin `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`. The gate receipt lives in the probe lane.

Commit and push use identity `Ruan <ruan@family>`. The branch push includes a follow-up commit for the office probe receipts. All receipts live in the probe lane.

Breach row: `ruan-breach-direct-candidate-after-refusal`, office digest `blake3:cfdf2540a27011c9cf7e035c85d3e8844e18382c7c76dd485a3708869501b593`, branch digest `blake3:928bc7dbace6ad80bbda16f4fa43bc95e33ff9e774ce3b1d8fc37e76b4f5efff`.
