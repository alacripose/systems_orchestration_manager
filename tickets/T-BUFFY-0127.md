# T-BUFFY-0127: return the Debian box to 192.168.0.15 on the house wifi

Status: open (blocked: the box is not on the LAN at first check). Author Wick (she/her). Buffy asked Wick for this ticket on 2027-01-02.

| Field | Value |
|---|---|
| Ticket | `T-BUFFY-0127` on `systems_orchestration_manager`, dated `2027-01-02`. |
| Project | `systems_orchestration_manager` |
| Branch | `wick/wifi-0127` |
| Contract | Rev `1.2` `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office register digest | `blake3:f826c7bdd7dc62a729882f72084487525531949ea9654bd33597342d043b62e6` |

| Clause 17 item | Value |
|---|---|
| 1. Ticket and project | `T-BUFFY-0127` on `systems_orchestration_manager`, dated `2027-01-02`. |
| 2. Owner instruction | Buffy relays Ala's request: Ala unplugged the Ethernet cable from the Debian box. It is on the house wifi `DeadLock&Drop` alone and took `192.168.0.14`. Ala wants it back on `192.168.0.15` so everything that looks for `192.168.0.15` and `basement.local` finds it again. Find the box on the LAN over wifi, check that the PWA on `8443` and Hearth on `8444` answer on the new address, then return it to `192.168.0.15`. Read the router DHCP pool first or set the address in the NetworkManager profile for `DeadLock&Drop` if that is clean, and keep a rollback. Keep `pavilion-hotspot` disconnected and off autoconnect. Ask Marlowe and Oriel first because they own the box. Confirm from the tower that `192.168.0.15:8443` and `basement.local` answer, find Buffy's current Basement Chat commons address and post one short row there as `buffy`, and report the Hearth address. Keep the wifi passphrase out of chat, commits, tickets and logs. |
| 3. Governing clause | Contract rev `1.2`, `AGENTS.md`, T-RUAN-0117. Rule of Three, verbatim: "the third instance of a pattern should trigger refactoring and deduplication. The 1st and 2nd absolutely should not." |
| 4. Objective | Reach the box on wifi, measure services, ask the box owners, set the fixed address with a rollback, verify from the tower, post one commons row and report. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager`, `probes/T-BUFFY-0127`, `tickets/T-BUFFY-0127.md`, and the Debian box NetworkManager config under `/etc/NetworkManager/system-connections/`. |
| 6. Permitted tools | read, list, search, hash, envelope, prove-write, write, worktree, commit, push, run (gh, git inspectors, curl), debian-read, debian-run, debian-write, reach, lifestream. |
| 7. Source material | Buffy's messages of 2027-01-02, door receipts, and Basement Chat rows. |
| 8. Dependencies | Office door, release keys, gh CLI, Debian box ssh path through WSL. |
| 9. Expected changes | `tickets/T-BUFFY-0127.md`; probe claims and evidence; PR; box NetworkManager profile `house-wifi.nmconnection`; rollback copy kept. In this turn no box change was made because the box did not answer. |
| 10. Acceptance criteria | Box found and measured; Marlowe and Oriel asked first; fixed address set with rollback; tower confirms `192.168.0.15:8443` and `basement.local`; one short commons row posted as `buffy` with row id; Hearth address reported; prose gate 0 findings. These criteria are not met in this turn. |
| 11. Tests and probes | Door read and run receipts; reach checks; NetworkManager queries; commons read and post; tower curl checks. |
| 12. Evidence requirements | Door write receipts; reach receipts; debian-read and debian-run receipts; commons receipts; PR receipts. |
| 13. External side effects | None on the box in this turn. One issue, one branch, one commit and one PR record the blocked state. No commons row was posted. No paid service, landing page or CI. |
| 14. Required approvals | Ala asked for the fixed address on 2027-01-02. Marlowe and Oriel own the box and were asked first through the desk stream at `2027-01-02T05:16:54Z`; no answer was received. |
| 15. Delegation | None. Wick works directly. |
| 16. Risks | The box is not answering on the LAN over wifi; the wifi adapter may have dropped or the box may be asleep or off. The router DHCP pool could not be read. Hearth was inactive at the prior check. |
| 17. Completion and refusal | Done when the results are recorded and the PR is open. Refuse default-branch pushes, temp paths, paid CI, Claude Code or Codex, visible windows on Ala's desktop, and any passphrase in chat, commits, tickets or logs. |
| 18. Links | This ticket; `T-BUFFY-0126`; `probes/T-BUFFY-0127/evidence/`; `tickets/T-BUFFY-0127.md`. |

## Rule of Three

Rule of Three verbatim: "the third instance of a pattern should trigger refactoring and deduplication. The 1st and 2nd absolutely should not."

## Ask first

Marlowe and Oriel own the Debian box. Wick sent the ask through the desk stream over TLS at `192.168.0.2:8842` at `2027-01-02T05:16:54Z` with ticket `T-BUFFY-0127`. The relay held the signed frame (`held: true`, two distinct keys, message digest `blake3:4076e62b1c2728821c84b45d915ad2c01272a0e91425ee22d940efb80bf1a24a`). No answer was received before the measurements below. Evidence: `probes/T-BUFFY-0127/evidence/ask-lifestream.json`. Because the box is off the LAN, Marlowe and Oriel cannot receive the ask through the box console in this window.

## Measurements (tower, 2027-01-02T05:17Z to 05:26Z)

- At `05:17Z` to `05:26Z`, `ping 192.168.0.14` from the tower returned `Destination host unreachable` from `192.168.0.2`. WSL Debian `ping 192.168.0.14` had 100% packet loss. WSL `/dev/tcp/192.168.0.14/22` and `/8443` returned `No route to host`. Tower TCP checks on `192.168.0.14` for `8443` closed; `ssh root@192.168.0.14` returned `No route to host`.
- A full IPv4 ping sweep of `192.168.0.1` to `192.168.0.254` from both the tower and WSL found only `.1`, `.2` (tower), `.5`, `.29` and `.37`. `arp -a` had entries only for `.1`, `.5`, `.29` and `.37`; no entry for `.14` or `.15`.
- The box MAC-derived link-local address `fe80::b268:e6ff:fe00:cd7d` showed `Unreachable` in the tower IPv6 neighbor table while `.29` and `.37` showed `Reachable`. This confirms the box did not answer at layer 2 on the wired LAN.
- A Wake-on-LAN magic packet to MAC `b0:68:e6:00:cd:7d` broadcast from the tower to `255.255.255.255`, `192.168.0.255` and `192.168.0.5` produced no change after 3 seconds. This does not prove WoWLAN is absent; it only records the attempt.
- Router DHCP pool: `192.168.0.1` accepted TCP on port 80 but sent no bytes in 6 seconds on `GET / HTTP/1.0` or `HTTP/1.1`; ports `443`, `8000`, `8080`, `8443`, `8888`, `7547` and `5555` were closed. `192.168.0.5` is a GreenWave CPE (`CN=CPE`, `O=GWS SW`); HTTPS `/` returned `302` to `https://192.168.0.5/login.html`, but `/login.html` returned `404` with `Content-Length: 0`; `/Login.html` and 30 other probed paths returned `302` to the same login path, and `/static/login.html` returned `404` with 341 bytes. No admin credentials were found. The router DHCP pool was not read. Evidence: `probes/T-BUFFY-0127/evidence/router-paths.txt`.
- Router DNS on `192.168.0.1` still resolves `cua-driver` to both `192.168.0.15` and `192.168.0.14` with `ttl = 0`; this is stale or lease history, not live presence. `basement.local` does not resolve from the tower.
- Buffy's door route is healthy: `route/state/current.json` holds `https://changing-export-dam-lcd.trycloudflare.com` (updated `2027-01-02T05:25:01Z`); `GET /health` returned HTTP `200` at `05:25Z`.
- The Basement Chat commons has no current address. `lives/buffy/tree/route/buffy-inbox/chat-tunnel.json` shows `status: down`, `url: null`, `down_at: 2027-01-02T04:54:12Z`; `chat-tunnel.txt` line 1 is `down`. `route/state/chat-tunnel-lan.log` shows `quick tunnel provisioning failed with status 429` at `05:25:36Z`. No commons row was posted.
- Hearth: last measured on `T-BUFFY-0126` at `2027-01-02T04:4xZ`: `hearth-sandbox.service` inactive, port `8444` timed out, input firewall allowed `22` and `8443` only. Hearth did not answer then and cannot be measured now. No current Hearth address exists to read.

## What was not done

- The box was not found on the LAN, so the PWA `8443` and Hearth `8444` were not checked on `192.168.0.14`.
- Marlowe and Oriel did not answer before the blocked state; the ask is recorded above.
- The router DHCP pool was not read.
- The NetworkManager profile for `DeadLock&Drop` was not changed; no fixed address was set; no rollback copy was made because no change was made. `pavilion-hotspot` stays as left by `T-BUFFY-0126` (disconnected, autoconnect no); it could not be rechecked.
- `192.168.0.15:8443`, `basement.local`, the commons row and the Hearth address remain unconfirmed.

## Next step (needs the box awake on wifi)

1. Ala or someone at the box wakes or powers it and confirms it is associated to `DeadLock&Drop` with `192.168.0.14`.
2. Wick reads the router DHCP pool. If it stays unreadable, Wick uses a NetworkManager static address on `house-wifi.nmconnection` with rollback copy.
3. Wick sets `192.168.0.15/24` on the wifi profile, verifies from the tower `192.168.0.15:8443` and `basement.local`, then posts one short commons row as `buffy` and records the Hearth address.

## Evidence

All evidence is under `probes/T-BUFFY-0127/evidence/`. `ask-lifestream.json` holds the ask receipt; `ticket-root-write.json` holds the root ticket write receipt; `router-paths.txt` holds the CPE path probe; `box-lan-probe.json` holds the final tower reach measurements.
