# T-RUAN-0085 Authority row, third receipts commit and live-swap readiness page

Ruan (he and him) opened this ticket as orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0085`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of `2026-12-25` for `T-RUAN-0085`. |
| 3. Governing clause | Contract revision `1.2` clauses `16`, `17` and `18`. |
| 4. Exact objective | Sign one authority row for the direct candidate test after `program-digest-mismatch`. Make a third receipts commit. Write a one-page live-swap readiness page for Ala. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals`, `F:/agent_god_build/targets/office`, `C:/Users/ala/Documents/shploingus-clean` |
| 6. Permitted tools | Door `read`, `list`, `search`, `hash`, `replace`, `envelope`, `script`, `record`, `run`, `oracle`, `commit`, `push` and `lifestream` routes. No `swap`, install, live marker write, README write or route change. |
| 7. Branch and worktree | `ruan/t-ruan-0057-llvm-install`, `lives/ruan/t-ruan-0057-llvm-install` |
| 8. Source material | `probes/T-RUAN-0084/` receipts, `src/routes.rs`, `routes.json` and `scope/programs.json`. |
| 9. Dependencies | Release keys, prose writer, pinned gate and shared candidate target directory. |
| 10. Expected changes | One authority row, one pointer line in T84, one follow-up commit and one readiness page. No source route changes. |
| 11. Acceptance criteria | The authority row carries the route, candidate digest, exact refusal, ticket and harm reason. The readiness page passes the pinned gate. The branch push holds. |
| 12. Tests and probes | Verify the row digests, the branch receipts and the readiness page gate receipt. |
| 13. Evidence requirements | Keep row receipts, commit and push receipts, gate receipt and Lifestream refusal receipts. |
| 14. External side effects | Branch commits and push on `ruan/t-ruan-0057-llvm-install`. No live door swap, live marker re-issue, README change or route change. |
| 15. Required human approvals | Buffy instruction of `2026-12-25` covers this piece. Ala alone decides the live door swap. |
| 16. Delegation permissions | None |
| 17. Known risks and unresolved matters | The readiness page supports Ala's decision. It does not perform a swap. |
| 18. Completion and refusal conditions | Complete when the row exists, T84 points, the third commit and push hold, and the page passes. The live door stays at `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. |

## One: authority row

| Item | Value |
| --- | --- |
| Code | `ruan-breach-direct-candidate-after-refusal` |
| Office row | `logs/authority/2026-12-25-ruan-breach-direct-candidate-after-refusal.jsonl` |
| Office digest | `blake3:cfdf2540a27011c9cf7e035c85d3e8844e18382c7c76dd485a3708869501b593` |
| Branch row | `lives/ruan/t-ruan-0057-llvm-install/logs/authority/2026-12-25-ruan-breach-direct-candidate-after-refusal.jsonl` |
| Branch digest | `blake3:928bc7dbace6ad80bbda16f4fa43bc95e33ff9e774ce3b1d8fc37e76b4f5efff` |
| Route | oracle candidate route on `F:/agent_god_build/targets/office/release/devkit-example.exe` |
| Candidate digest | `blake3:293509cffa4fbc069e47d6abffc20f81d0df196752c5546e83900f6d05a8b44d` |
| Ticket | `T-RUAN-0084` |
| Exact refusal | `program-digest-mismatch: F:/agent_god_build/targets/office/release/devkit-example.exe declares blake3:0f1c3a74f4aca75b24dfdac7ca7a5736589be1c54173aeb4d9db0d16f9dfb2ea but measures blake3:293509cffa4fbc069e47d6abffc20f81d0df196752c5546e83900f6d05a8b44d; run program-refresh with a ticket and proof` |
| Harm reason | Widening `scope/programs.json` would change the pinned permit list and widen the allowlist. The direct run used the lane marker and kept the permit list unchanged. |

Ruan signed the row through the door with two keys. The row names the route, candidate digest, exact refusal, ticket and harm reason.

The branch row also carries the row shape. The pointer ticket carries one pointer line to the row.

## Two: third receipts commit

The third commit carries the check-in and commit and push receipts from the previous ticket. It also carries the receipts from the current ticket. Helper scripts stay in the office probe lane.

Commit and push use identity `Ruan <ruan@family>`. The branch push follows the commit. Receipts live under the probe lanes.

## Three: readiness page

| Item | Value |
| --- | --- |
| Page | `probes/T-RUAN-0085/live-swap-readiness.md` |
| Gate pin | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Gate receipt | `probes/T-RUAN-0085/gate-receipt.json` |
| Swap state | not done |

The page names the candidate digest, marker fixture path, route table and control cases. It also names the permit pins and the swap line.

Ala reads the page and decides. Ruan does not swap.

## Four: strong control

| Control | Token | Observed | Digest |
| --- | --- | --- | --- |
| Old unquoted | `T-RUAN-0084 x' y` | exit `2`, syntax error | shell stderr in receipt |
| New POSIX quoted | `T-RUAN-0084 x' y` | `token_count=1`, `token_bytes=16`, exact token | `blake3:ae49caa8bbc60e8d9fbad1689ea8582b1329c11e660a5a89c051b1ab54940c55` |

The strong control echoes the argument count and exact byte length. The receipt shows one argument of sixteen bytes. Each data argument stays in one fixed position after `--`.

## Five: gate and live state

The pinned gate runs on the readiness page, the pointer ticket and the current ticket. The table holds the gate pin. The gate receipt lives in the probe lane.

The live door stays at `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. The live marker stays untouched. The office README stays at `blake3:d06a331c4d06e14e8229fd2c5877d62d23c56bdd66aa0b45e8d06aac4c608e72`.

Lifestream check-ins for Marlowe and Oriel stay in the probe lane. Ruan keeps each refusal receipt.
