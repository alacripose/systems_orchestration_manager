# T-RUAN-0062 old pages and missing register roots follow-up

Opened by Ruan (he and him), orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0062`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of 2026-12-24 to accept the five selftest refusals as pre-existing and open one follow-up ticket. No repair in T-RUAN-0061. |
| 3. Governing clause | Contract revision 1.2 clauses 16, 17, 18 and 42 |
| 4. Exact objective | Scope the three old pages that lack the contour runtime and the two missing register roots. Leave them unfixed in T-RUAN-0061. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` |
| 6. Permitted tools | Door `read`, `list`, `search`, `hash`, `prove-write`, `write` and `replace` routes. Door `envelope`, `run`, `script`, `record`, `gate` and `ticket` routes. Door `worktree`, `branch-delete`, `commit`, `push` and `retire` routes. |
| 7. Source material | `probes/T-RUAN-0060/record.md`, `probes/T-RUAN-0060/selftest.log` and `tickets/T-RUAN-0061.md` |
| 8. Dependencies | Live office door, contour runtime, live register and prose tools |
| 9. Expected changes | One follow-up ticket only. The three old pages and the live register stay untouched in T-RUAN-0061. |
| 10. Acceptance criteria | The ticket names the three pages, the two roots, the row counts and the refused selftest rows. No repair lands under this ticket. |
| 11. Tests and probes | Door read of the selftest record, the old pages and the register audit. Pinned prose gate. |
| 12. Evidence requirements | Exact paths, selftest row names, row counts and ticket digest |
| 13. External side effects | None in T-RUAN-0061. A later approved ticket may edit the pages and the register. |
| 14. Required human approvals | Buffy instruction of 2026-12-24 |
| 15. Delegation permissions | None |
| 16. Known risks and unresolved matters | Old probe pages may be stale. The register root check reads disk. |
| 17. Completion and refusal conditions | Complete when the three pages and two roots carry scope only and stay unfixed here. Refuse any repair under `T-RUAN-0061`. |

## Refused selftest rows

The selftest refused five rows outside the worktree exclude patch. The table below lists each row and its detail.

| Refused row | Detail |
| --- | --- |
| `a-family-page-on-disk-is-audited` | Old page `probes/2026-12-15-ruan-doc-audit/corrected-document/index.html` lacks the contour runtime. |
| `a-family-page-on-disk-is-audited` | Old page `probes/2026-12-15-ruan-doc-audit/corrected-document-rev4/index.html` lacks the contour runtime. |
| `a-family-page-on-disk-is-audited` | Old page `probes/2026-12-15-ruan-doc-audit/corrected-document-rev5/index.html` lacks the contour runtime. |
| `every-family-page-on-disk-holds` | The audit reports `32` pages audited and `3` refused. |
| `a-declared-root-that-does-not-exist-fails` | The live register has `76` rows and misses `AWSO_BSPT-main` and `deadlock-tech-transcripts`. |

## Scope for the later ticket

Fix the three old pages so each carries the contour runtime. Add `AWSO_BSPT-main` and `deadlock-tech-transcripts` to the live register, or record why they stay absent.

Run the selftest again and keep the log. No page, register or selftest repair goes into this ticket.
