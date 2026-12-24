# T-RUAN-0056 routes fetch follow-up

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0056` |
| Project | `systems_orchestration_manager` |
| Owner | Ruan, orchestrating civilian |
| Branch | `ruan/t-ruan-0056-routes-fetch` |
| Worktree | `lives/ruan/t-ruan-0056-routes-fetch` |
| Date | `2026-12-24` |
| Contract | `F:/Documents/civilians/contracts/development_contract.md@civilians` rev 1.2 |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office AGENTS digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Record | `probes/T-RUAN-0056/record.md` |

## One: governing words and contract

Buffy directed this ticket for Ruan. Clause 16 governs this piece.

The contract read held at the byte count. Its digest matched the field table.

## Two: route record

The register holds one fetch route from the previous Blood ticket. This follow-up branch commits that register without a new download.

The archive path in this route no longer exists after the space-driven removal. The route row stays as the fetch record for the completed Blood piece.

| Item | Value |
| --- | --- |
| File | `orchestration-devkit/routes.json` |
| Bytes | `1450` |
| Digest | `blake3:5c4f59ed40a25050d47d3fed151148dcf4b16a592c1e6fc4d7922fb5eeeb1fde` |
| Schema | `popit.devkit-routes/1` |
| Route name | `blood-0.0.22-windows` |
| Route kind | `fetch` |
| Host | `github.com` |
| URL | `https://github.com/anomalyco/blood/releases/download/v0.0.22/blood-0.0.22-windows-x86_64.zip` |
| Archive SHA-256 | `52292dd17861f8f33edab7b8f395e52487d184c5da01c6e2392d2cb2132cfbff` |
| Archive path | `probes/T-RUAN-0054/build/blood/blood-0.0.22-windows-x86_64.zip` |
| Unpack program | `C:/Windows/System32/tar.exe` |
| Unpack destination | `probes/T-RUAN-0054/build/blood` |
| Owning ticket | `T-RUAN-0054` |
| Routes present | `adb-mako`, `blood-0.0.22-windows` |

## Three: ticket fields (contract clause 17)

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0056`, `systems_orchestration_manager` |
| 2. Originating decision | Buffy message of `2026-12-24` for Ruan. |
| 3. Governing contract | Revision 1.2 at `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Commit the routes fetch register on its own follow-up branch. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/prose-fundamentals`, `F:/Documents/civilians` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `prove-write`, `envelope`, `run`, `script`, `worktree`, `commit`, `push` |
| 7. Source material | Contract, office AGENTS.md, routes register. |
| 8. Dependencies | Door, release keys, prose writer and gate, git worktree. |
| 9. Expected changes | Ticket, record, routes register, branch commit and push. |
| 10. Acceptance criteria | Branch carries the register, ticket and record with gate passes. |
| 11. Tests and probes | Door read, writer rewrite, gate pass, commit and push. |
| 12. Evidence requirements | Register digest, ticket digest, record digest, gate pass and commit hash. |
| 13. External side effects | One follow-up branch commit and push. |
| 14. Human approvals | Buffy instruction of `2026-12-24`. |
| 15. Delegation | None. |
| 16. Risks | Low disk space and untracked register drift. |
| 17. Completion and refusal | Record the register digest, gate pass, branch and commit. |

## Four: landing

Family prose writers run on every prose string. The pinned gate then runs on the changed files.

Commit as `Ruan <ruan@family>` on the branch named above. Push the branch through the door.

## Five: sparse worktree exclusions

The worktree uses door `--exclude` patterns.

```
projects
lives
logs
runlogs
evidence
artifacts
docs
legacy-devkit
registers
upload.cloud-attachments.freebuff.publish.scratch.work
build
probes/T-RUAN-0054/build
```
