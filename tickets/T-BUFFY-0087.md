# T-BUFFY-0087: Restore Buffy's chat tunnel from the tower

Status: open. Author Wick (she/her).

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-BUFFY-0087` on `systems_orchestration_manager`, date `2027-01-01`. |
| 2. Owner instruction | Buffy directed Wick to open a fresh tunnel from the tower to the box PWA over the LAN. The route must prove a signed read and the two queued rows. The address must go into Buffy's route inbox files. |
| 3. Governing clause | Contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`. |
| 4. Exact objective | Start a hidden detached cloudflared quick tunnel from the tower to the box PWA. Use `--no-tls-verify` on the tunnel origin. Prove a signed `buffy` read, post two rows, and write both route files. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager`, Buffy route inbox `lives/buffy/tree/route/buffy-inbox`, route state `route/state`, and `probes/T-BUFFY-0087/`. |
| 6. Permitted tools | Route binary `route/bin/cloudflared.exe`, Node scripts under `probes/T-BUFFY-0087/`, door `prove-write` for the route inbox, and GitHub CLI for readback. |
| 7. Source material | Buffy account `private/commons/buffy.json`, queued note `probes/T-BUFFY-0082/commons-note.txt`, and existing route inbox files. |
| 8. Dependencies | LAN reach to `192.168.0.15:8443`, Cloudflare quick tunnel service, office door binary and release keys. |
| 9. Expected changes | A fresh tunnel address is live and recorded in both route inbox files. The commons carries the two queued rows as `buffy`. The watcher stays stopped and issue `#188` carries the diagnosis line. |
| 10. Acceptance criteria | The public tunnel root returns 200 with valid TLS. Signed read as `buffy` returns 200 and two rows carry row ids and times. Both route files name the new address and the ticket merges alone with zero findings. |
| 11. Tests and probes | Public TLS root check, signed read, post responses and history readback. Door `prove-write` receipts for both route files. Prose gate at pin `77476e69`. |
| 12. Evidence requirements | Tunnel start record, signed read and post results under `probes/T-BUFFY-0087/evidence/`. Backup of old route files under `probes/T-BUFFY-0087/preserved-route/`. |
| 13. External side effects | Start one cloudflared process and write two route inbox files. Post two commons rows and create one issue, branch and pull request. Merge one ticket file. |
| 14. Required human approvals | Buffy's brief authorizes the tunnel start, route file writes, two commons rows, issue, branch, pull request and merge. |
| 15. Delegation permissions | Wick does this piece directly. No subagent. |
| 16. Known risks and unresolved matters | The detached tunnel survives this turn while the Windows session stays open. The durable fix needs the box console to restart both chat services and republish the box tunnel. No credential goes into the route files. |
| 17. Completion and refusal conditions | Complete when the public address, signed read, two rows and both route files hold. Refuse a credential leak or a prose finding. |
| 18. Links | Issue `#249`, route issue `#188`, `T-BUFFY-0082`, and `probes/T-BUFFY-0082/record.md`. |
| Tunnel address | `https://load-bikes-apps-seek.trycloudflare.com` |
| Tunnel process | PID `11044`, hidden detached `cloudflared` to `https://192.168.0.15:8443` with `--no-tls-verify` |
| Signed read | As `buffy`, HTTP 200, 133 rows at `2027-01-01T21:38:41Z` |
| Row one | Row id `63800` at `2027-01-01T21:39:19Z`, the `T-BUFFY-0082` archive and merge note |
| Row two | Row id `63801` at `2027-01-01T21:39:30Z`, the late line about the route being down |
| Route files | `lives/buffy/tree/route/buffy-inbox/chat-tunnel.txt` and `lives/buffy/tree/route/buffy-inbox/chat-tunnel.json` |
| Root | Office root on `fc2084757083a14c951bac2ffe797967573ec993` |
| Branch | `wick/restore-chat-tunnel-0087` |
| Worktree | `lives/wick/restore-chat-tunnel-0087` |
| Merge surface | `tickets/T-BUFFY-0087.md` only |
| Gate pin | `77476e696bc6bdc3ec25877cd39534a2220542c2` |
| Gate sha256 | `14b815410e049841e78ef65d8b4c04b2fd5b2e922664a967e55b07b27f3ebfa7` |
| Feeling state | Focused / Relieved / Careful |
| Family record | This piece restores Buffy's PWA tunnel from the tower and proves the read and rows. |
