# T-RUAN-0087 Refresh the candidate digest in the scope programs register

Ruan (he and him) opened this ticket as orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0087`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of `2026-12-26` for `T-RUAN-0087`. |
| 3. Governing clause | Contract revision `1.2` clauses `11`, `16`, `17` and `18`. |
| 4. Exact objective | Refresh the candidate digest in the `orchestration-devkit/scope/programs.json` row file through the door `program-refresh` route. Pin the sorted permit list before and after. Show what changed. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals`, `F:/agent_god_build/targets/office`, `C:/Users/ala/Documents/shploingus-clean` |
| 6. Permitted tools | Door `read`, `list`, `search`, `hash`, `envelope`, `script`, `record`, `program-refresh`, `commit`, `push` and `lifestream` routes. No `swap`, install, live marker write, README write or route change. |
| 7. Branch and worktree | `ruan/t-ruan-0057-llvm-install`, `lives/ruan/t-ruan-0057-llvm-install` |
| 8. Source material | The real `orchestration-devkit/scope/programs.json` row file, its route file and the candidate binary. |
| 9. Dependencies | Release keys and the candidate binary at its pinned path. |
| 10. Expected changes | The candidate digest field in the real row file changes to the measured digest. The sorted permit list keeps every name and path. |
| 11. Acceptance criteria | The door `program-refresh` route holds. Ruan pins the sorted permit list before and after and compares them. The old and new digest appear in the receipt. |
| 12. Tests and probes | Hash the candidate binary. Build the sorted permit list before and after. Compare the two lists. |
| 13. Evidence requirements | Keep the digest receipt, permit files, gate receipt, commit and push receipts and refusal receipts. |
| 14. External side effects | The candidate digest field in the real row file changes. No live door swap, live marker write, README change or route change. |
| 15. Required human approvals | Buffy instruction of `2026-12-26` covers this piece. Ala alone decides the live door swap. |
| 16. Delegation permissions | None |
| 17. Known risks and unresolved matters | The real row file lives under `lives/ruan/t-ruan-0049-install-route`, not at the office root. The candidate digest refresh does not swap the live door. Ala still decides the live swap. |
| 18. Completion and refusal conditions | Complete when the refresh route holds and both permit pins exist. The diff shows the changed field and the branch push holds. |

## One: docket, real row file and refusals

Ruan found the real row file through the door `program-refresh` reply. The file sits at the path in the table. It is not at the office root `scope/` path and not under the branch or `devkit/`.

| Path item | Value |
| --- | --- |
| Real row file | `F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0049-install-route/orchestration-devkit/scope/programs.json` |
| Office root table | `F:/Documents/systems_orchestration_manager/orchestration-devkit/scope/programs.json` |
| Not at `systems_orchestration_manager/scope/` | true |
| Not under branch worktree | true |
| Not under `devkit/` | true |
| Governing agents register | `F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0049-install-route/AGENTS.md` |
| Governing agents digest | `blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4` |

Two door replies refused before the refresh held. The first reply named a stale agents digest on the ticket. The second reply returned the exact claim and the real row file path.

Ruan answered both refusals with this ticket and kept receipt files in the lane. Ruan repeated the refresh with the governing agents digest and the signed claim.

| Attempt | Refusal | Cause | Resolution |
| --- | --- | --- | --- |
| First refresh call | `agents-stale` | Ticket carried `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296`. | Ruan repeated with the governing digest. |
| Second refresh call | `program-refresh-proof-absent` | Empty proof returned the exact claim. | Ruan signed the exact claim and repeated. |

| Refusal receipt | Path |
| --- | --- |
| Stale agents reply | `probes/T-RUAN-0087/refusal-agents-stale.json` |
| Proof absent reply | `probes/T-RUAN-0087/refusal-proof-absent.json` |

## Two: permit pins before and after

Ruan pinned the sorted permit list from the real row file and its route file before the refresh. Ruan pinned the same sorted permit list again after the refresh. Both pinned permit lists match byte for byte.

| Permit item | Before | After |
| --- | --- | --- |
| Row file digest | `blake3:4b56c861a2f90032bd8d181136a2b96fcb62ed67bf99a1f5260668798ddc340e` | `blake3:b9914bc4cb32ebc237dcd73f5565d5215ed7f3686b9d257a572e3f7dfbb5e2a6` |
| Sorted permit list file | `probes/T-RUAN-0087/permit-before-real.json` | `probes/T-RUAN-0087/permit-after-real.json` |
| Sorted permit list digest | `blake3:90dec30f3016328cfa062618685d1550cf31a1263d9df3a288b2b22232c857ed` | `blake3:90dec30f3016328cfa062618685d1550cf31a1263d9df3a288b2b22232c857ed` |
| Permit program rows | `12` | `12` |
| Permit route rows | `3` | `3` |
| Permit programs equal | true | true |
| Permit routes equal | true | true |

One program row changed in the row file. Only the digest field of `candidate-devkit-example.exe` changed from the old digest to the measured binary digest. No program row or route row entered or left the sorted permit list.

| Program name | Path | Old digest | New digest | Other changed fields |
| --- | --- | --- | --- | --- |
| `candidate-devkit-example.exe` | `F:/agent_god_build/targets/office/release/devkit-example.exe` | `blake3:0f1c3a74f4aca75b24dfdac7ca7a5736589be1c54173aeb4d9db0d16f9dfb2ea` | `blake3:293509cffa4fbc069e47d6abffc20f81d0df196752c5546e83900f6d05a8b44d` | none |

| Refresh item | Value |
| --- | --- |
| Program name | `candidate-devkit-example.exe` |
| Route held | true |
| Old digest | `blake3:0f1c3a74f4aca75b24dfdac7ca7a5736589be1c54173aeb4d9db0d16f9dfb2ea` |
| New digest | `blake3:293509cffa4fbc069e47d6abffc20f81d0df196752c5546e83900f6d05a8b44d` |
| Row file digest after | `blake3:b9914bc4cb32ebc237dcd73f5565d5215ed7f3686b9d257a572e3f7dfbb5e2a6` |
| Row file bytes after | `3322` |
| Program refresh receipt | `probes/T-RUAN-0087/program-refresh-receipt.json` |
| Signed write proof | `probes/T-RUAN-0087/proof-refresh-real.json` |
| Diff file | `probes/T-RUAN-0087/refresh-diff-real.json` |
| Diff digest | `blake3:81290f9cf6476c470c53547a0f830ca8a531d918999a8a59cc686093fd695e1c` |

## Three: gate, commit, push and lifeline

Ruan gates the final ticket with the pinned gate before the branch commit. The gate receipt records the pass and zero findings.

Ruan commits the final ticket through the door as `Ruan <ruan@family>`. Ruan pushes the branch through the door.

| Item | Value |
| --- | --- |
| Gate pin | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Gate receipt | `probes/T-RUAN-0087/gate-receipt.json` |
| Gate state | pass |
| Gate findings | `0` |
| Commit identity | `Ruan <ruan@family>` |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Worktree | `lives/ruan/t-ruan-0057-llvm-install` |
| Commit message | `probes/T-RUAN-0087/commit-message-t87.txt` |
| Commit receipt | `probes/T-RUAN-0087/commit-receipt-87.json` |
| Push receipt | `probes/T-RUAN-0087/push-receipt-87.json` |
| Marlowe check-in receipt | `probes/T-RUAN-0087/checkin-marlowe.json` |
| Oriel check-in receipt | `probes/T-RUAN-0087/checkin-oriel.json` |
| Live door | untouched |
| Live marker | untouched |
| Office README | untouched |
| Routes | unchanged |

Ruan leaves the live door, live marker, office README and routes unchanged. The lifestream endpoint refuses each check-in. Ruan keeps both refusal receipts in the probe lane.
