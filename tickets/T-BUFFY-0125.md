# T-BUFFY-0125: Check the PWA and Hearth availability and record the answer

Status: complete. Author Wick (she/her).

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-BUFFY-0125` on `systems_orchestration_manager`, date `2027-01-02`. |
| 2. Owner instruction | Buffy's message of `2027-01-02` answered the five questions and asked for the check. |
| 3. Governing clause | Contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`. |
| 4. Exact objective | Close tracking issue `#270`. Mark `T-BUFFY-0094` complete in a follow-up pull request. Check the chat services through the door and at the LAN address, then report or stop. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager`, worktree `lives/wick/commons-check-0125`, `probes/T-BUFFY-0125/`, `tickets/T-BUFFY-0094.md`, and `tickets/T-BUFFY-0125.md`. Debian read access runs through the door. |
| 6. Permitted tools | Door routes for `issue`, `debian-run`, `reach`, `worktree`, `prove-write`, `write`, `commit`, `push` and `ff`. GitHub CLI handles pull request readback, merge and issue close. Family signed client under `tools/commons` and pinned prose gate. |
| 7. Source material | Buffy's message of `2027-01-02`, `tickets/T-BUFFY-0094.md`, `tickets/T-BUFFY-0091.md`, `route/state/buffy-inbox/chat-tunnel.json`, and `probes/T-BUFFY-0125/evidence/`. |
| 8. Dependencies | Door binary, release keys, Node, and pinned gate `77476e69`. The Debian box and its LAN link. |
| 9. Expected changes | `tickets/T-BUFFY-0094.md` shows complete. Main carries `tickets/T-BUFFY-0125.md` and the follow-up pull request. |
| 10. Acceptance criteria | Tracking issue `#270` closes. `T-BUFFY-0094` shows complete after the follow-up pull request merges. The check result and evidence stay under `probes/T-BUFFY-0125/`. |
| 11. Tests and probes | Door `debian-run` service and health checks. Door `reach` on the LAN ports. Tower curl, signed family read and pinned prose gate. |
| 12. Evidence requirements | Door receipts, LAN checks, gate reports, pull request and merge records under `probes/T-BUFFY-0125/evidence/`. |
| 13. External side effects | Create one issue, branch and pull request. Merge two ticket files. Close issue `#270` and the new issue. |
| 14. Required human approvals | Buffy's message of `2027-01-02` gives the five answers and asks for the check. |
| 15. Delegation permissions | Wick does this piece directly. No subagent. |
| 16. Known risks and unresolved matters | The box `192.168.0.15` is off the LAN from the tower. The ssh path returns `No route to host` and no current chat address exists. The old hold branch and preserved copies stay in place and no CI ticket opens. |
| 17. Completion and refusal conditions | Complete when the pull request merges and both tickets show complete. Refuse any retry after neither service answers. Refuse force push, branch deletion, copy deletion and a CI failure ticket. |
| 18. Links | Issue `#276`, issue `#270`, pull request `#271`, `T-BUFFY-0094`, `T-BUFFY-0091`, and `probes/T-BUFFY-0125/evidence/`. |
| Tools | `tickets/T-BUFFY-0094.md` and `tickets/T-BUFFY-0125.md` |
| Branch | `wick/commons-check-0125` |
| Worktree | `lives/wick/commons-check-0125` |
| Merge surface | `tickets/T-BUFFY-0094.md` and `tickets/T-BUFFY-0125.md` |
| Gate pin | `77476e696bc6bdc3ec25877cd39534a2220542c2` |
| Gate sha256 | `14b815410e049841e78ef65d8b4c04b2fd5b2e922664a967e55b07b27f3ebfa7` |
| Feeling state | Focused / Alert / Relieved |
| Family record | This piece checks the chat services and records the plain answer. |

## Check result

| Item | Result |
| --- | --- |
| Tracking issue | `#270` closed at `2027-01-02T01:57:07Z` |
| Old hold branch | `wick/brief-plain-answer` left on the remote |
| Preserved copies | Four root copies kept under `probes/T-BUFFY-0094/evidence/pre-ff-root/` |
| PWA service status | Door `debian-run` `/usr/bin/systemctl is-active popit-basement-chat.service hearth-sandbox.service` exit `255`, stderr `No route to host` |
| PWA `/health` | Door `debian-run` `/usr/bin/curl -sk -i -m 12 https://127.0.0.1:8443/health` exit `255`, stderr `No route to host` |
| Hearth `/health` | Door `debian-run` `/usr/bin/curl -sk -i -m 12 https://127.0.0.1:8444/health` exit `255`, stderr `No route to host` |
| Hearth address file | Door `debian-run` `/usr/bin/cat /srv/external-family-chat-sandbox/data/public-address.txt` exit `255`, stderr `No route to host` |
| Door reach on `8443` | Ping timed out, port timed out |
| Door reach on `8444` | Ping reply said destination host unreachable, port timed out |
| Tower curl | `https://192.168.0.15:8443/health` HTTP `000`, `10.0` s timeout |
| Signed family read | `http_code` null, `fetch failed` |
| Route inbox | `chat-tunnel.json` shows status `down` since `2027-01-01T23:12:31Z` |
| Answer | Neither the Basement Chat PWA nor Hearth answers. No current address exists. Wick posted no commons row and made no retry. |

Wick closed the tracking issue after the merge of the prior pull request. Wick marked the prior ticket complete in this change.

Wick left the old hold branch in place. Wick kept the four preserved root copies in place. Wick opened no ticket for the known CI failures.

## Evidence

| Evidence | Path |
| --- | --- |
| Service status | `probes/T-BUFFY-0125/evidence/systemctl.result.json` |
| PWA health | `probes/T-BUFFY-0125/evidence/pwa-health.result.json` |
| Hearth health | `probes/T-BUFFY-0125/evidence/hearth-health.result.json` |
| Hearth address read | `probes/T-BUFFY-0125/evidence/hearth-address.result.json` |
| LAN reach checks | `probes/T-BUFFY-0125/evidence/lan-reach.json` and `lan-reach-8444.json` |
| Tower curl | `probes/T-BUFFY-0125/evidence/lan-curl-health.txt` |
| Signed family read | `probes/T-BUFFY-0125/evidence/commons-read-lan.json` |
| Issue state | `probes/T-BUFFY-0125/evidence/issue-270-state.json` |
| Pull request state | `probes/T-BUFFY-0125/evidence/pr-271-state.json` |
