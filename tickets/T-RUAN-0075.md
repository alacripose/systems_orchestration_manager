# T-RUAN-0075 Swap recovery rehearsal on throwaway copies of the door binary

Opened by Ruan (he and him), orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0075`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of 2026-12-25, third piece. Rehearse the swap recovery on throwaway copies. |
| 3. Governing clause | Contract revision 1.2 clauses 16, 17 and 18 |
| 4. Exact objective | Rehearse the swap on throwaway copies of the door binary. Prove the cut and recovery rows, and copy the earlier results into W57. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/prose-fundamentals`, and the shared target directory |
| 6. Permitted tools | Door `read`, `write`, `list`, `hash`, `prove-write`, `envelope`, `script`, `gate`, `install`, `rename`, `run`, `drift`, `record`, `commit` and `push` routes. Candidate binary route proof. No GitHub connection. |
| 7. Branch and worktree | `ruan/t-ruan-0057-llvm-install`, `lives/ruan/t-ruan-0057-llvm-install` |
| 8. Source material | W57 door source, the swap runbook, earlier rehearsal receipts and the newest candidate |
| 9. Dependencies | Release keys, prose writer, pinned gate and shared target directory |
| 10. Expected changes | Add this ticket, probe receipts, the recovery runbook section and the W57 copies of the earlier results. |
| 11. Acceptance criteria | The copy swap keeps the old digest in the set-aside file. A cut swap leaves the path empty. Recovery restores the old binary, one route answers, and the live door stays at `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. |
| 12. Tests and probes | Rehearse the swap on throwaway copies, cut after the first rename, run recovery, hash and run one route. Gate the prose, then commit and push. |
| 13. Evidence requirements | Keep source digests, rehearsal receipts, hash readbacks, route answer and gate, commit, push and Lifestream receipts. |
| 14. External side effects | One branch commit and push on `ruan/t-ruan-0057-llvm-install`. No GitHub write and no live door swap. |
| 15. Required human approvals | Buffy instruction of 2026-12-25 covers this piece. Ala alone decides the live door swap. |
| 16. Delegation permissions | None |
| 17. Known risks and unresolved matters | The live door stays at `blake3:d96e3afe`. The swap waits for Ala. |
| 18. Completion and refusal conditions | Complete when the copy swap, cut, recovery and route rows hold. Stop on any failed gate. |

## One: docket

The swap on Windows renames the running door aside before it places the new file. A power cut between the two renames leaves no binary at the path. This rehearsal proves the copy swap, the cut state and the recovery step on throwaway copies only.

The live door stays untouched at `blake3:d96e3afe`. Ala gives the word for the real swap.

## Two: scope

| Path | Action |
| --- | --- |
| `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0064/live-door-swap-runbook.md` | Add the recovery section without editing earlier lines. |
| `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0074/` | Carry the earlier commit and push result copies. |
| `probes/T-RUAN-0075/` | Keep rehearsal, hash, route, gate, commit and push receipts. |
| `tickets/T-RUAN-0075.md` | Office copy of this ticket. |
| `lives/ruan/t-ruan-0057-llvm-install/tickets/T-RUAN-0075.md` | Branch copy of this ticket. |

## Three: rehearsal shape

The rehearsal copies the live door binary to a throwaway path under the branch target folder. It swaps that copy for the newest candidate through the door install route. It reads both digests back and checks the set-aside copy keeps the old digest.

A second throwaway copy moves aside through the door rename route, so the target path stays empty. The recovery installs the set-aside copy back to the path.

The route check runs `hash` and one route answer on the recovered binary. The live door digest stays unchanged.

## Four: results

The rehearsal copied the live door bytes to throwaway paths under the branch target folder and `probes/T-RUAN-0075`. The copy swap installed `blake3:7a5188716ff5ef1df2f5b418a5b8cf63b5a306cbafe0d4d747a12b1236569001` at `orchestration-devkit/target/release/swap-rehearsal-0075.exe`. The set-aside `.previous` copy kept `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`.

| Row | Result | Receipt digest |
| --- | --- | --- |
| Copy swap target | `blake3:7a5188716ff5ef1df2f5b418a5b8cf63b5a306cbafe0d4d747a12b1236569001` | `blake3:a35499d4e1bb843590b37e84ccf1b27270978f20b0a06fbd81395631d3c1b68b` |
| Copy swap set-aside | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | `blake3:c732e0d4e1ff4c57fce59939159b04b76bb3605e1c9743883443dd9c5a40b087` |
| Cut after first rename | `hash-unreadable` at the target path, `old_in_index` false, `new_in_index` true | `blake3:8f3cbd843bdab5c8f92e74a40647c36c6442d6c50019ce24c7649e6f50c40a28` |
| Set-aside after cut | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | `blake3:3758b9983b6a8dc18abd4fcc2a99b3c94ee1b077180ca5c8315323b25fb8df38` |
| Recovery rename | `held` true and old digest restored | `blake3:4e45e1c8f28d4742f8e6ed08ede0a93d8e2eaa3b9175dffffefddf697b727304` |
| Recovery target hash | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | `blake3:011b39d9dd1bd2a40339037e620aeee87bbfcbec7019539e585c64e7a26ebad7` |
| Recovered binary route | `hash` answered `blake3:7addd896adec10339f6e163c55975836039d294c523aefa8f9f3247316685b88` | `blake3:6fb9e78ddd50324df0f489f8678dbdd57a8142d68bf11e79eb6e63a4614a97c3` |
| Live door untouched | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | `blake3:80df86aa17686806730bfb0b9d0422da931154a445f7c7cd39254dde1ff4198e` |
| Earlier result copies | One follow-up commit `329704c82f58057f3c9425ef75c8ee45205bc661` | `blake3:fd728ba77bfde944db9178060c6da37669efbc591acef0eb4be19969a582310f` |

The runbook gained section Seven with the recovery move and two check commands. The earlier lines stayed untouched, and the final digest is `blake3:f85a1d5c5cf4d990a59b3058ec7e9308c753da09a2fb87f1774e1a968ac2aaab`. The prose gate passed both changed prose files with receipt `blake3:bf60719fa18525388d377ff60df061a573a90ddeb1f19bc523c340898f0e9105`.

An `install` attempt from a set-aside copy to an empty target failed with `install-rename-refused`. That route removed both throwaway copies. The runbook now warns against that route while the path stays empty.


## Final push record

The later commit pushed the branch head to `df9af6e1dd23a04474d37ae16ccd10f84f9f7ab2`. The commit receipt is `probes/T-RUAN-0075/commit-result-2.json` with digest `blake3:c5410430000bbbdddc4c2e13caf5a6aaf14c0c1faa6d88fc7b558d1161ac8b8b`. The push receipt is `probes/T-RUAN-0075/push-result.json` with digest `blake3:712c421bacb485ccd2321245cbad1e4eef79b8b501430ac2d5e1bcecda8010bd`.

Buffy later answered both copy questions in the next handback. The follow-up copies now sit in the branch.
