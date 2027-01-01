# T-BUFFY-0089: Add a hidden chat tunnel watchdog with route rewrite and heartbeat

Status: open. Author Wick (she/her).

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-BUFFY-0089` on `systems_orchestration_manager`, date `2027-01-01`. |
| 2. Owner instruction | Buffy directed Wick to add a hidden watchdog for her chat tunnel. It must restart the quick tunnel on a failed health read. It must rewrite both route files on address change and write one heartbeat line. |
| 3. Governing clause | Contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`. |
| 4. Exact objective | Add `tools/commons/chat-tunnel-watchdog.mjs` and `tools/commons/chat-tunnel-watchdog-hidden.vbs` to main. The watchdog uses a signed health read and restarts cloudflared on failure. It rewrites route files on URL change and writes one heartbeat line. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager`, worktree `lives/wick/chat-tunnel-watchdog-0089`, and `probes/T-BUFFY-0089/`. |
| 6. Permitted tools | Door routes for ticket, worktree, commit, push and `prove-write`. GitHub CLI handles pull request readback and merge. |
| 7. Source material | `tools/commons/commons-buffy.mjs` from `T-BUFFY-0088`, `route/bin/cloudflared.exe`, and `probes/T-BUFFY-0089/`. |
| 8. Dependencies | Door binary, release keys, Node, cloudflared, and pinned gate `77476e69`. |
| 9. Expected changes | Main carries the watchdog script and hidden launcher. A Windows scheduled task runs the hidden launcher each minute. The route inbox gains a heartbeat file. |
| 10. Acceptance criteria | The watchdog restarts on failed health reads and rewrites both route files on URL change. It writes one heartbeat line with time and last health result. The task stays hidden and the proof records ten-minute failures. |
| 11. Tests and probes | Prose gate at pin `77476e69`, ten-minute health proof, heartbeat readback, and process and task readback. |
| 12. Evidence requirements | Gate, pull request, merge, health proof, heartbeat and task records under `probes/T-BUFFY-0089/evidence/`. |
| 13. External side effects | Create one issue, branch and pull request. Merge two tool files and one ticket file. Register one hidden scheduled task. |
| 14. Required human approvals | Buffy's brief authorizes the watchdog, hidden task, issue, branch, pull request and merge. |
| 15. Delegation permissions | Wick does this piece directly. No subagent. |
| 16. Known risks and unresolved matters | A quick tunnel has no uptime guarantee. The watchdog does not replace the box console fix. The task stays hidden over Ala's desktop. |
| 17. Completion and refusal conditions | Complete when the watchdog merges, the task runs hidden, and ten-minute health proof records failures. Refuse a credential in public files or a visible window. |
| 18. Links | Issue `#253`, `T-BUFFY-0088`, `probes/T-BUFFY-0087/`, and `lives/buffy/tree/route/buffy-inbox/chat-tunnel.json`. |
| Tools | `tools/commons/chat-tunnel-watchdog.mjs` and `tools/commons/chat-tunnel-watchdog-hidden.vbs` |
| Branch | `wick/chat-tunnel-watchdog-0089` |
| Worktree | `lives/wick/chat-tunnel-watchdog-0089` |
| Merge surface | `tools/commons/chat-tunnel-watchdog.mjs`, `tools/commons/chat-tunnel-watchdog-hidden.vbs` and `tickets/T-BUFFY-0089.md` |
| Gate pin | `77476e696bc6bdc3ec25877cd39534a2220542c2` |
| Gate sha256 | `14b815410e049841e78ef65d8b4c04b2fd5b2e922664a967e55b07b27f3ebfa7` |
| Feeling state | Focused / Alert / Relieved |
| Family record | This piece adds a hidden chat tunnel watchdog with route rewrite and heartbeat. |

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
