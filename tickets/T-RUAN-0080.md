# T-RUAN-0080 One floor in one place, checked by the door suite

Opened by Ruan (he and him), orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0080`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of `2026-12-25`, eighth piece. Make the ticket route floor one source and add the floor cases to the door selftest. |
| 3. Governing clause | Contract revision `1.2` clauses `16`, `17` and `18` |
| 4. Exact objective | Define one function that returns permitted routes for a ticket table joined with the floor. Every reader of a permitted list calls that function. Add selftest rows for the five floor cases. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/prose-fundamentals`, `F:/agent_god_build/targets/office`, `F:/Documents/civilians` and `C:/Users/ala/Documents/shploingus-clean` |
| 6. Permitted tools | Door `read`, `list`, `search`, `hash`, `prove-write`, `write`, `replace`, `envelope` and `script` routes. Door `gate`, `run`, `drift`, `record`, `install`, `recover`, `remove`, `commit`, `push`, `swap` and `doctor` routes. Use candidate binary route proof and no GitHub connection. |
| 7. Branch and worktree | `ruan/t-ruan-0057-llvm-install`, `lives/ruan/t-ruan-0057-llvm-install` |
| 8. Source material | W57 door source, `T-RUAN-0079` ticket and the five prior probe cases |
| 9. Dependencies | Release keys, prose writer, pinned gate and shared candidate target directory |
| 10. Expected changes | Add one route-floor function and route every permitted list reader through it. Add five selftest rows and probes under the office and W57 folders. |
| 11. Acceptance criteria | One function owns the floor and every permitted list reader calls it. The selftest count rises by five and every row holds. The live door stays at `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. |
| 12. Tests and probes | Build the candidate with the small Rust profile. Record the selftest count before and after. Show the floor rows in the suite output and replay the prior bad text once more. |
| 13. Evidence requirements | Keep source digests, reader list and selftest counts. Keep suite output, replay result, gate, commit, push and Lifestream receipts. The breach row `logs/authority/2026-12-25-ruan-breach-case-file-test.jsonl` is the separate record. |
| 14. External side effects | Branch commits and push on `ruan/t-ruan-0057-llvm-install`. No GitHub write, no live door swap and no marker re-issue. |
| 15. Required human approvals | Buffy instruction of `2026-12-25` covers this piece. Ala alone decides the live door swap. |
| 16. Delegation permissions | None |
| 17. Known risks and unresolved matters | The live door stays at `blake3:d96e3afe` until Ala gives the swap word under defect `167`. The `T-RUAN-0079` office folder keeps raw `.txt` and `.md` copies. The branch keeps JSON wrappers because the commit gate reads those extensions as prose. |
| 18. Completion and refusal conditions | Complete when the selftest count rises by five with every row held and the ticket gate passes. Stop on any failed gate. |

## One: docket

The prior ticket office folder keeps raw `.txt` and `.md` copies. The branch keeps JSON wrappers because the commit gate reads those extensions as prose.

The prior ticket gave the door a route floor. Probes prove the floor, not the door selftest. This piece makes one function own the floor and adds five cases to the door selftest.

The marker sits beside the binary, not inside it. A rebuild changes the binary, so the operator re-issues the marker from outside. The door keeps the digest outside the bytes it covers.

## Two: source readers

The ticket table reader and the write note reader both parse the tool row. Both must call one function that joins the floor.

| Reader | Where | Change |
| --- | --- | --- |
| `raw_table_tools` | `ratchet.rs` tool row parser | Parses the row and feeds `permitted_routes`. |
| `Window::from_value` | `ratchet.rs` window load | Calls `permitted_routes` on the window tools. |
| `window_from_ticket_text` | `ratchet.rs` ticket table read | Calls `permitted_routes` on `raw_table_tools`. |
| `ticket_route_info` | `ratchet.rs` ticket write note | Calls `permitted_routes` on `raw_table_tools`. |
| `measure` and `widening` | `ratchet.rs` permission check | Read the one permitted set from `Window`. |
| `main.rs` ticket window branches | Loads ticket text for the window | Uses `window_from_ticket_text` and the one function. |
| `act.rs` ticket write answer | Builds the write answer note | Uses `ticket_route_info` and the one function. |

## Three: selftest cases

The selftest adds five rows: exact bad text, read-only table, no table, full table and unknown route. Each row checks the permitted set and the dropped floor routes. The baseline count must rise by exactly five.

## Four: result

The code lands in the W57 door source and a rebuilt candidate on the shared target. The probes use the candidate binary and save answers under the probe folder. The live door stays at `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` and the swap waits for Ala.

The prior ticket replay uses a copy of the prior ticket text with the broken tool row. The door still permits `prove-write`. The answer note names the dropped routes and the full permitted set.

## Five: acceptance

The ticket gate must pass with zero findings before the commit. Commit as `Ruan <ruan@family>` on the branch named in the table. Push the branch and keep every gate, commit, push and check-in receipt.