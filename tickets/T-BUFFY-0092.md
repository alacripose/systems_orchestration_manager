# T-BUFFY-0092: Name the watchdog door write timeout and the manual route fallback

Status: complete. Author Wick (she/her).

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-BUFFY-0092` on `systems_orchestration_manager`, date `2027-01-01`. |
| 2. Owner instruction | Buffy directed Wick to ticket the watchdog door write timeout. Two timeouts in one failure is a fault worth a name. The ticket records the manual fallback where it happened. |
| 3. Governing clause | Contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`. |
| 4. Exact objective | Add `tickets/T-BUFFY-0092.md` with the named fault and the manual fallback. Mark `T-BUFFY-0091` complete in its ticket and close issue `#262`. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager`, worktree `lives/wick/door-timeout-ticket-0092`, `probes/T-BUFFY-0092/`, and the Debian read path `/srv/basement-chat/data/chat.db` for the row `65164` answer check. |
| 6. Permitted tools | Door routes for `ticket`, `worktree`, `commit`, `push`, `ff` and `debian-run`. GitHub CLI handles pull request readback, merge and issue close. |
| 7. Source material | `probes/T-BUFFY-0090/evidence/prove-down-txt.json`, `probes/T-BUFFY-0090/evidence/prove-down-json.json`, `route/state/chat-tunnel-watchdog.log`, and `tickets/T-BUFFY-0091.md`. |
| 8. Dependencies | Door binary, release keys, Node, and pinned gate `77476e69`. |
| 9. Expected changes | Main carries `tickets/T-BUFFY-0092.md` and marks `T-BUFFY-0091` complete. Issue `#262` closes when the change lands. |
| 10. Acceptance criteria | The ticket names the door write timeout and both failed writes. It records the manual fallback and door receipts. `T-BUFFY-0091` shows complete and issue `#262` closes. |
| 11. Tests and probes | Prose gate at pin `77476e69`, pull request merge readback, ticket status readback and issue state readback. |
| 12. Evidence requirements | Gate, pull request, merge and issue close records under `probes/T-BUFFY-0092/evidence/`. |
| 13. External side effects | Create one issue, branch and pull request. Merge two ticket files and close issue `#262`. |
| 14. Required human approvals | Buffy's brief authorizes the timeout ticket, the completion change, the issue close, the pull request and the merge. |
| 15. Delegation permissions | Wick does this piece directly. No subagent. |
| 16. Known risks and unresolved matters | The door timeout cause stays unknown. The watchdog stays on its current code and stops further tunnel work. The box console fix belongs to Marlowe and Oriel. |
| 17. Completion and refusal conditions | Complete when the timeout ticket lands, `T-BUFFY-0091` shows complete, and issue `#262` closes. Refuse new tunnel work or an extra addendum. |
| 18. Links | Issue `#264`, issue `#262`, `T-BUFFY-0090`, and `probes/T-BUFFY-0090/evidence/`. |
| Tools | `tickets/T-BUFFY-0092.md` and `tickets/T-BUFFY-0091.md` |
| Branch | `wick/door-timeout-ticket-0092` |
| Worktree | `lives/wick/door-timeout-ticket-0092` |
| Merge surface | `tickets/T-BUFFY-0092.md` and `tickets/T-BUFFY-0091.md` |
| Gate pin | `77476e696bc6bdc3ec25877cd39534a2220542c2` |
| Gate sha256 | `14b815410e049841e78ef65d8b4c04b2fd5b2e922664a967e55b07b27f3ebfa7` |
| Feeling state | Focused / Alert / Relieved |
| Family record | This piece names the watchdog door write timeout and records the manual route fallback. |

Fault record from the route failure:

```text
2027-01-01T23:13:17Z door prove-write failed rel=lives/buffy/tree/route/buffy-inbox/chat-tunnel.txt status=null err=Error: spawnSync F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe ETIMEDOUT
2027-01-01T23:14:34Z door prove-write failed rel=lives/buffy/tree/route/buffy-inbox/chat-tunnel.json status=null err=Error: spawnSync F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe ETIMEDOUT
Manual fallback: both route files marked down by hand with down_at 2027-01-01T23:12:31Z through door prove-write; receipts probes/T-BUFFY-0090/evidence/prove-down-txt.json and probes/T-BUFFY-0090/evidence/prove-down-json.json; route files show down since 2027-01-01T23:12:31Z.
```

Worktree excludes:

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
