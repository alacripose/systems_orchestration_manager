# T-RUAN-0076 Recovery route and stale-backup guard for the door binary

Opened by Ruan (he and him), orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0076`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of 2026-12-25, fourth piece. Turn the cut proof into a recovery route and add a dirty-path guard. |
| 3. Governing clause | Contract revision 1.2 clauses 16, 17 and 18 |
| 4. Exact objective | Add a signed recovery route and an install guard. Prove every cut point on throwaway copies. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/prose-fundamentals`, `F:/agent_god_build/targets/office` and the shared candidate target directory |
| 6. Permitted tools | Door `read`, `list`, `search`, `hash`, `prove-write`, `write`, `replace`, `envelope`, `script`, `gate`, `run`, `drift`, `record`, `commit` and `push` routes. Candidate binary route proof. No GitHub connection. |
| 7. Branch and worktree | `ruan/t-ruan-0057-llvm-install`, `lives/ruan/t-ruan-0057-llvm-install` |
| 8. Source material | The live install lineage, W57 door source, the swap runbook and earlier receipts |
| 9. Dependencies | Release keys, prose writer, pinned gate and shared candidate target directory |
| 10. Expected changes | Add `install` and `recover` routes, the stale-backup refusal, runbook section and earlier W57 copies. |
| 11. Acceptance criteria | The `recover` route restores an empty target from the deterministic `.previous` copy. The `install` route refuses when a stale backup sits beside the target. All three cut points pass on throwaway copies, and the live door stays at `blake3:d96e3afe`. |
| 12. Tests and probes | Build the candidate with the small Rust profile. Run the route calls on throwaway copies. Save every receipt under `probes/T-RUAN-0076/`. |
| 13. Evidence requirements | Keep source digests, build result, candidate digest, route receipts, hash readbacks, gate, commit, push and Lifestream receipts. |
| 14. External side effects | Branch commits and one push on `ruan/t-ruan-0057-llvm-install`. Copy the answered earlier receipts into W57. No GitHub write and no live door swap. |
| 15. Required human approvals | Buffy instruction of 2026-12-25 covers this piece. Ala alone decides the live door swap. |
| 16. Delegation permissions | None |
| 17. Known risks and unresolved matters | The live door stays at `blake3:d96e3afe`. The swap waits for Ala. |
| 18. Completion and refusal conditions | Complete when all cut points hold and the gate passes. Stop on any failed gate. |

## One: scope

| Path | Action |
| --- | --- |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/src/verbs.rs` | Add install, recover and stale-backup guard. |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/src/main.rs` | Wire both routes and their flags. |
| `probes/T-RUAN-0076/` | Keep rehearsal, hash, route, build, gate, commit and push receipts. |
| `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0064/live-door-swap-runbook.md` | Add the guard and recovery section. |
| `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0074/commit-result-2b.json` | Add the earlier second commit receipt. |
| `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0075/commit-result-2.json` | Add the earlier commit receipt. |
| `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0075/push-result.json` | Add the earlier push receipt. |
| `lives/ruan/t-ruan-0057-llvm-install/tickets/T-RUAN-0075.md` | Record the final push head and receipt. |
| `lives/ruan/t-ruan-0057-llvm-install/tickets/T-RUAN-0076.md` | Branch copy of this ticket. |

## Two: shape

The backup name is deterministic: the target path plus `.previous`. The recovery route needs only the target path. It never scans for other names.

The install route refuses to start when a stale backup exists beside the target. The refusal names the backup path and its digest.

The recovery step runs before anything uses the binary. An empty target restores from the backup.

A present target with a stale backup stays untouched and reports it. A clean state does nothing.


## Three: result

The branch route has both commands. The `install` route checks for a stale backup before its first rename. The `recover` route uses only the target path and the deterministic `.previous` name.

The cut rehearsal restored the old door from the backup. The target hash after recovery matched the old door.

The finished-swap rehearsal left the new file and reported the stale backup. A second `install` call refused with `install-stale-backup` and named the backup path and digest. The clean restart returned `clean-noop` and did nothing.

One `index-add` attempt failed because git ignores the throwaway target folder. The saved cut state came from route calls. The route calls installed over the old target, removed the target, and wrote the pending file.

The recovery receipt records the restored old digest.

| Item | Digest or value |
| --- | --- |
| Source verbs | `blake3:dab8949b925c40d0dd962391a31463fe1029805c979c2162130bdf797d5ac2eb` |
| Source main | `blake3:6e7cf9f5f58cde6d76940f0df34f60991545e497e20e78db9252b07b06494c58` |
| Candidate binary | `blake3:1b77ee5e7158db8c0e39f705165faf71b64f4c93c9ef9239d298c3ffa5e9ad2f` |
| Build receipt | `blake3:4dcb785a53a35a78d99b8730fcb49cab2f3a797cf0fa1fbba3a4bf30f084b27f` |
| Candidate marker | `blake3:7928ccd66a7030a82077a57ef6536a6e4cdf25f7cbf0b3066bed27fde43fa386` |
| Old door install | `blake3:b28fa068e822aae95a273aacc886fdbc8e9c0fffccea0d2f6ddab0f276f63fdc` |
| Cut prep install | `blake3:498bc41e1d1dfab2425e2722a20834984483a7ca62529fc55d7fe58dd25bbf71` |
| Cut target removal | `blake3:6237748354aece0b45d5e29326266afd6a856075ad671ed7f3ae1072cba91a30` |
| Cut recovery | `blake3:f794a37d9172f3b95924d200f3f63a4cd36958e6538f1642b5c371215e9820ac` |
| Finished swap install | `blake3:075c3bef24ca4e352822c91afb6f969e160964697912f5900a59f097880939ec` |
| Finished swap recover | `blake3:1f31a2a8686f05c7d2bfbea8b58337cb398b1223492a72a850212db7c9e8bbbb` |
| Stale backup guard | `blake3:365de5c29a3d17aa7c1e9b0b7cf2107e0208013001caced2e35aff5bde82eb08` |
| Clean restart | `blake3:2a6c88f324cdb55f81bc437b6f2f39f9d164f7b33b6341539125d27df6868db7` |
| Refused index-add | `blake3:7af6e25007c0b614538eceaa82c3836dbe9abad03936a0d3d5e0700ceb46e4d8` |
| Runbook | `blake3:f8b10bb7432ee36619bef6442ae8b44b47c773e675222abd336ed914f688f1d9` |
| Prose gate | `blake3:c73695fbcedf9a54bd950a89a2125d9472a71d7dbcc7b139bdec26be94dd9ed4` |
| Earlier commit receipt copy | `blake3:0dba1aee2aae8811f4a7cca102dec34b51980f5b857090e7f8586c346404019f` |
| Earlier commit receipt | `blake3:c5410430000bbbdddc4c2e13caf5a6aaf14c0c1faa6d88fc7b558d1161ac8b8b` |
| Earlier push receipt | `blake3:712c421bacb485ccd2321245cbad1e4eef79b8b501430ac2d5e1bcecda8010bd` |
| Earlier ticket update | `blake3:d0ee7624a5afafa37b0fbacb233a51a5ab1acfb512c98897c415470e90cf35a4` |
| Live door | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |

The live door stayed at `blake3:d96e3afe…` again. The swap still waits on the word from Ala.
