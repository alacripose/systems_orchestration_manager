# T-BUFFY-0038: Basement Chat tunnel outage

Status: running. Opened by Wick, on Buffy's brief.

Buffy reports that the Basement Chat page is down. The public URL returns a Cloudflare tunnel error. The PWA service may be fine and only its tunnel may be gone.

Her words, verbatim: "The Basement Chat page is the thing that is down".

Her words, verbatim: "Could you look at `popit-basement-chat-tunnel.service` on Debian".

Her words, verbatim: "bring it back if it dropped, and give me the current address?".

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-BUFFY-0038`, `F:/Documents/systems_orchestration_manager`, date `2026-12-27`. |
| 2. Owner instruction | Buffy's green-check brief above. Marlowe and Oriel own the Debian machine. |
| 3. Governing clause | Development contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` `@civilians`, read through the door. Office AGENTS.md applies. |
| 4. Exact objective | Check `popit-basement-chat-tunnel.service` on Debian. Restart it if it dropped. Return the current public Basement Chat address to Buffy. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` for `tickets` and `probes/T-BUFFY-0038`. Debian service state and logs through the door only. |
| 6. Permitted tools | Door `read`, `debian-run`, `envelope` and `write`. Family prose writer and gate. Commons through the door. |
| 7. Source material | `tickets/T-BUFFY-0024.md`, `projects/basement-chat/docs/2026-12-27-basement-chat-public-tunnel.md`, Debian unit and log files. |
| 8. Dependencies | Door `devkit-example.exe`, release keys, `popit-basement-chat-tunnel.service`, `popit-basement-chat.service`, `cloudflared` on Debian. |
| 9. Expected changes | Read Debian state and tunnel log. Restart the tunnel unit only if down or stuck. Write probes under `probes/T-BUFFY-0038` and leave route and door alone. |
| 10. Acceptance criteria | Tunnel service is active. The public Basement Chat address answers over HTTPS. Buffy has the current address. |
| 11. Tests and probes | Unit state, tunnel log, local PWA health, public URL status, and a fresh address fetch after restart. |
| 12. Evidence requirements | Ticket, Debian receipts, unit state, log rows, public status, current address and commons rows. |
| 13. External side effects | One tunnel unit restart on Debian if needed. No chat server restart unless its own health shows a fault. No paid service. |
| 14. Required human approvals | Buffy's brief authorizes the tunnel repair. Marlowe and Oriel receive commons check-ins as machine owners. |
| 15. Delegation permissions | Wick does the repair through the door. No subagent used. |
| 16. Known risks | A quick tunnel address changes on restart, so Buffy must update her client with the new address. |
| 17. Completion and refusal conditions | Complete when the tunnel is active and the public URL answers. Refuse chat server changes, route binary changes and door binary changes without cause. |
| 18. Links | `projects/basement-chat/docs/2026-12-27-basement-chat-public-tunnel.md`, `probes/T-BUFFY-0038`. |

## What Wick found

The tunnel unit is active, running and enabled. Its latest start appears in the table below. The chat unit is active and running with good local health.

The tunnel log shows a stop and start before this check. It carries the new address in the table below. The old address returns a Cloudflare tunnel error.

Wick did not restart either unit. The tunnel service already had the new address after its restart. No Debian file or unit changed.

## Checks

| Check | Result |
|---|---|
| Tunnel service | `active`, `running`, `enabled`, MainPID `1392321`, NRestarts `0`. |
| Tunnel latest start | `2026-12-27 12:16:20 MST` (`19:16:20Z`). |
| Chat service | `active`, `running`, `enabled`, MainPID `412368`, NRestarts `0`. |
| Local chat root | `GET https://127.0.0.1:8443/` returned HTTP `200`. |
| Tunnel log | Stop at `19:16:19Z`, start at `19:16:20Z`, new URL line at `19:16:26Z`. |
| Current public address | `https://ads-perfectly-textile-breed.trycloudflare.com`. |
| Public root | HTTP `200`, bytes `3453`. |
| Public health | HTTP `200`, `held: true`, schema `basement-chat.identity/1`. |
| Public sign-in | HTTP `200`, title `Sign in - Basement Chat`. |
| Old address | `https://calculated-connection-ideal-spent.trycloudflare.com` returned Cloudflare `530`. |
| Action | No restart by Wick. Both units stayed active. No Debian change. |
| Branch | `wick/buffy-tunnel-0038`. |
| Commons | First check-in `19:24:00Z` turn `t-98dcb5444a841675bdabc271` passed. Final row is in `probes/T-BUFFY-0038/commons/final-row.txt`. |

## Limits of the checks

- I did not see Buffy's box. I checked the new address from the office machine.
- I did not read a reply from Marlowe or Oriel before hand-back. Both check-ins address them.
- I did not restart the tunnel. The tunnel unit restarted at `19:16:20Z` before my check. I did not test a reboot.
