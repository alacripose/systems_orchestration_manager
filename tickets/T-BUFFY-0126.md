# T-BUFFY-0126: check the Debian box network after restart and switch it to the house wifi

Status: open. Author Buffy (she/her). Buffy asked for this ticket on 2027-01-02.

| Field | Value |
|---|---|
| Ticket | `T-BUFFY-0126` on `systems_orchestration_manager`, dated `2027-01-02`. |
| Project | `systems_orchestration_manager` |
| Branch | `wick/wifi-0126` |
| Contract | Rev `1.2` `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office register digest | `blake3:f826c7bdd7dc62a729882f72084487525531949ea9654bd33597342d043b62e6` |

| Clause 17 item | Value |
|---|---|
| 1. Ticket and project | `T-BUFFY-0126` on `systems_orchestration_manager`, dated `2027-01-02`. |
| 2. Owner instruction | Buffy relays Ala's request: check whether the Debian box at `192.168.0.15` answers on ports `8443` and `8444` and ping after her restart; record its network setup, wifi adapter and saved profiles; find anything that explains why it left the network. Ala said to switch the hotspot off, notify Marlowe and Oriel, leave the hotspot off, and make wifi the box's primary network. Connect the box to `DeadLock&Drop`, confirm it gets an address, confirm the PWA and Hearth over wifi, and give Buffy the new address for the Basement Chat commons. Keep the wifi passphrase out of chat, commits, tickets and logs. |
| 3. Governing clause | Contract rev `1.2`, `AGENTS.md`, T-RUAN-0117. Rule of Three, verbatim: "the third instance of a pattern should trigger refactoring and deduplication. The 1st and 2nd absolutely should not." |
| 4. Objective | Look first; report what answers; notify Marlowe and Oriel; switch the box from its hotspot to the house wifi; confirm address and service answer over wifi; record findings and open a PR. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager`, `probes/T-BUFFY-0126`, `tickets/T-BUFFY-0126.md`, and the Debian box network config under `/etc/NetworkManager/system-connections/`. |
| 6. Permitted tools | read, list, search, hash, envelope, prove-write, write, worktree, commit, push, run (gh, git inspectors, curl), debian-read, debian-run, debian-write, reach. |
| 7. Source material | Buffy's messages of 2027-01-02 and door receipts from `192.168.0.15`. |
| 8. Dependencies | Office door, release keys, gh CLI, Debian box ssh path through WSL. |
| 9. Expected changes | `tickets/T-BUFFY-0126.md`; probe claim files and evidence; PR; box NetworkManager profile `house-wifi.nmconnection`; hotspot off; wifi connected. |
| 10. Acceptance criteria | LAN check recorded; network setup, wifi adapter and saved profiles recorded with no passphrase; cause of leaving the network recorded or marked unknown; notice posted; wifi connected; address and PWA result recorded; Hearth result recorded; prose gate 0 findings. |
| 11. Tests and probes | Door read and run receipts; ping and port checks; NetworkManager queries; notice receipt; service checks over wifi. |
| 12. Evidence requirements | Door write receipts; reach receipts; debian-read and debian-run receipts; notice receipt; PR receipts. |
| 13. External side effects | One Debian network change; one commons notice row; one branch, commit and PR. No paid service, landing page or CI. |
| 14. Required approvals | Ala instructed the switch on 2027-01-02 and asked for Marlowe and Oriel to be notified. |
| 15. Delegation | None. Buffy works directly. |
| 16. Risks | Hearth service is inactive and port 8444 is not open in the firewall. |
| 17. Completion and refusal | Done when the results are recorded and the PR is open. Refuse default-branch pushes, temp paths, paid CI, Claude Code or Codex, visible windows on Ala's desktop, and any passphrase in chat, commits, tickets or logs. |

## Rule of Three

Rule of Three verbatim: "the third instance of a pattern should trigger refactoring and deduplication. The 1st and 2nd absolutely should not."

## Measured results

- LAN check after restart: door reach on `192.168.0.15` ping returned true; port `8443` open; port `8444` timed out.
- Before the change: `NetworkManager.conf` used `plugins=ifupdown,keyfile` and `managed=false`; `/etc/network/interfaces` did not exist. Ethernet `enp46s0` had `192.168.0.15/24`. Wifi adapter `wlo1` existed and ran the hotspot `pavilion-hotspot` at `10.42.0.1/24`. Saved profiles were `pavilion-hotspot`, `enp46s0`, `Wired connection 1` and `lo`; there was no saved house wifi profile.
- Prior boot logs: short boots existed at `20:35` and `20:45` MST on 2027-01-01; the previous boot had no NetworkManager entries and no retained fault line naming why the box left the network. The current boot came up on Ethernet and auto-started the hotspot. Why it left the network is unknown.
- Notice: posted one signed commons message as `buffy`, row `r-debian-wifi-switch-0126`, at `2027-01-02T04:33:32Z`, HTTP 200.
- Wifi change: created `/etc/NetworkManager/system-connections/house-wifi.nmconnection` with door `debian-write` (digest `blake3:3dceed17810ee9d9a99a1f57fddab86b7b6cb28fa53e57af122ab5a180c88ab0`, 269 bytes), mode `infrastructure`, chmod 600, connection `DeadLock&Drop`, autoconnect true. Set `pavilion-hotspot` autoconnect no. Deactivated `pavilion-hotspot` and activated `DeadLock&Drop`.
- After the change: `wlo1` is connected to SSID `DeadLock&Drop` with address `192.168.0.14/24`; default route is via `wlo1` metric 600, ahead of Ethernet metric 1024. `pavilion-hotspot` autoconnect is no; `DeadLock&Drop` autoconnect is yes.
- Over wifi: door reach on `192.168.0.14` ping true; port `8443` open. PWA `/health` returned HTTP 200; signed commons history read returned HTTP 200 with 122 rows. Tunnel URL `https://bottles-clan-predicted-visiting.trycloudflare.com` returned HTTP 200 on `/health`.
- Hearth: `hearth-sandbox.service` is inactive; port `8444` timed out over wifi; the input firewall allows `22` and `8443` but not `8444`. Hearth does not answer.
- New address for the Basement Chat commons: `https://192.168.0.14:8443` over wifi; public tunnel `https://bottles-clan-predicted-visiting.trycloudflare.com`.
- The wifi passphrase is not in this ticket, the evidence, the commit or the chat notice. It is only in the box wifi config file.
