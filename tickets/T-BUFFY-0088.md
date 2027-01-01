# T-BUFFY-0088: Move the chat tunnel start script and Buffy signed client into tools/commons

Status: open. Author Wick (she/her).

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-BUFFY-0088` on `systems_orchestration_manager`, date `2027-01-01`. |
| 2. Owner instruction | Buffy directed Wick to move two route tools into `tools/commons/`. The start script and her signed client are route tooling now, not probe files. |
| 3. Governing clause | Contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`. |
| 4. Exact objective | Add `tools/commons/chat-tunnel-lan.ps1` and `tools/commons/commons-buffy.mjs` to main. Keep the working behaviour from the probe copies. Add no credential to the files. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager`, worktree `lives/wick/tools-commons-0088`, and `probes/T-BUFFY-0088/`. |
| 6. Permitted tools | Door routes for ticket, worktree, commit and push. GitHub CLI handles pull request readback and merge. |
| 7. Source material | `probes/T-BUFFY-0087/start-tunnel.ps1` and `probes/T-BUFFY-0087/commons-buffy.mjs`. |
| 8. Dependencies | Door binary, release keys and pinned gate `77476e69`. |
| 9. Expected changes | Main carries the two route tools under `tools/commons/`. The landing branch carries the two tools and the ticket. The probe copies stay as evidence. |
| 10. Acceptance criteria | Both tools sit on `tools/commons/` with the beaker-free route behaviour. Prose gate has zero findings. The pull request carries two tools and the ticket. |
| 11. Tests and probes | Prose gate at pin `77476e69`. File content readback. Pull request and merge readback. |
| 12. Evidence requirements | Gate, pull request and merge records under `probes/T-BUFFY-0088/evidence/`. |
| 13. External side effects | Create one issue, branch and pull request. Merge two tool files and one ticket file. |
| 14. Required human approvals | Buffy's brief authorizes the move, issue, branch, pull request and merge. |
| 15. Delegation permissions | Wick does this piece directly. No subagent. |
| 16. Known risks and unresolved matters | The probe copies stay in place. Main's hook and pin stay untouched. The tunnel stays a temporary route until the box console fix. |
| 17. Completion and refusal conditions | Complete when both tools merge and the gate passes. Refuse an extra file, a credential or a prose finding. |
| 18. Links | Issue `#251`, `T-BUFFY-0087`, and `probes/T-BUFFY-0087/evidence/tunnel-start.json`. |
| Tools | `tools/commons/chat-tunnel-lan.ps1` and `tools/commons/commons-buffy.mjs` |
| Branch | `wick/tools-commons-0088` |
| Worktree | `lives/wick/tools-commons-0088` |
| Worktree excludes | The code block below lists each excluded path. |
| Merge surface | `tools/commons/chat-tunnel-lan.ps1`, `tools/commons/commons-buffy.mjs` and `tickets/T-BUFFY-0088.md` |
| Gate pin | `77476e696bc6bdc3ec25877cd39534a2220542c2` |
| Gate sha256 | `14b815410e049841e78ef65d8b4c04b2fd5b2e922664a967e55b07b27f3ebfa7` |
| Feeling state | Focused / Careful / Glad |
| Family record | This piece moves the chat tunnel start script and Buffy signed client into tools/commons. |

```text
probes
runlogs
lives
orchestration-devkit
route
artifacts
blood
build
devkit
docs
evidence
legacy-devkit
logs
private
projects
prompts
proofs
registers
reports
scratch
secret
upload
keys
9337
.freebuff
.cargo
.work
.scratch
.publish
.cloud-attachments
```
