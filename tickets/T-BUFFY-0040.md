# T-BUFFY-0040: Hearth sandbox on Debian

Status: complete. Author Wick (she/her).

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-BUFFY-0040`, `systems_orchestration_manager`, date `2026-12-27`. |
| 2. Owner instruction | Buffy's blue-arrow brief. Verbatim: "This piece: T-BUFFY-0040, the Hearth sandbox on Debian. Prove it, do not publish it." |
| 3. Governing clause | Development contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` `@civilians`, office `AGENTS.md` `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296`, and `AGENT-language.md` `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a`. Rule of Three, verbatim: "the third pattern instance triggers refactoring and deduplication, never the first or second". |
| 4. Exact objective | Build and prove the Hearth sandbox on Debian at `/srv/external-family-chat-sandbox` on port `8444`, without publishing it. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` for `tickets/T-BUFFY-0040.md`, `projects/external-family-chat` and `probes/T-BUFFY-0040`. Debian `/srv/external-family-chat-sandbox` and two Hearth unit files. Shared target folder `F:/agent_god_build/targets/office`. |
| 6. Permitted tools | Door `read`, `list`, `search`, `hash`, `prove-write`, `write`, `envelope`, `debian-read`, `debian-run`, `debian-write`, `commit` and `push`. Family prose writer and gate with the small Rust profile in the shared target folder. Node probes and `g++` on Debian. |
| 7. Source material | `tickets/T-BUFFY-0039.md`, `probes/T-BUFFY-0039/plan.md`, `projects/basement-chat/server/posix/basement_chat_posix.cpp`, and the Basement Chat units. |
| 8. Dependencies | Door binary `blake3:e0b52838d95ebcc773698aa148c81345989b53e47fb32af575eb279f73e20f2f`, release keys `keys/release-a.key` and `keys/release-b.key`, Debian host `192.168.0.15`, cloudflared `2026.11.2`, g++ `14.2.0`, and Oriel's yes. |
| 9. Expected changes | New Hearth source and pages under `projects/external-family-chat`. Debian gets the binary, sandbox folders, `hearth` user, two Hearth units and one quick tunnel. One address file records the tunnel URL, and Wick commits as `Wick <wick@family>`. |
| 10. Acceptance criteria | All checks hold: outside checks carry URL, status and time, and restart behavior has a record. Debian received writes only inside the sandbox and named units. Health names `tokenrouter-refused`, sign-up refuses `peach` by name, and no key file exists. |
| 11. Tests and probes | Probes cover measurements, build, binary digest, pages, health, invite refusal, invite sign-up and sign-in. They cover one restart and address change. |
| 12. Evidence requirements | Door receipts, command results, digests, outside-tunnel responses, prose gate reports and commons rows. |
| 13. External side effects | New sandbox files and two units on Debian, one quick cloudflared tunnel, and one branch push. No publication, no key file, no paid work, no sudo password. |
| 14. Required human approvals | Marlowe and Oriel own Debian. Wick asked both in the commons and records their answers. Buffy approves each invite. |
| 15. Delegation permissions | Wick built and proved the sandbox directly. No subagent used. |
| 16. Known risks and unresolved matters | A quick tunnel address changes at restart. Debian load and disk pressure are high. The sandbox stays stopped and disabled after proof. |
| 17. Completion and refusal conditions | Complete when all acceptance checks pass and the ticket, gate, commits and commons rows exist. Refuse Debian writes outside the sandbox, any key file, any sudo use, and any Basement Chat change. |
| 18. Links | `tickets/T-BUFFY-0039.md`, `probes/T-BUFFY-0039/plan.md`, `projects/external-family-chat/README.md`. |

## Approval from Marlowe and Oriel

Wick asked both in the Basement Chat commons in one ask. The ask names only the sandbox writes. Wick posted clarifications and pinged Marlowe in later rows.

| Ask | Time | Turn |
|---|---|---|
| First ask | `2026-12-27T21:55:57Z` | `t-8cd59f5c6d8bfd30fc7fcc55` |
| Clarification | `2026-12-27T22:01:24Z` | `t-7736529348beb2c2de7cb53e` |
| Clarification | `2026-12-27T22:04:59Z` | `t-832eee56fee7cc420994531a` |
| Marlowe ping | `2026-12-27T22:07:17Z` | `t-c08c8831ca9df45c5295403c` |

| Speaker | Answer | Time | Commons row |
|---|---|---|---|
| Oriel | Verbatim: "yes from me, for the sandbox writes exactly as you listed them". Later: "My yes therefore stands as given, with no condition left on it". | `2026-12-27T22:02:53Z` | `33626` |
| Marlowe | No reply before hand-back. Wick asked twice and pinged once. | `2026-12-27T22:07:17Z` | None |

Wick recorded Oriel's yes in `evidence/oriel-yes-rows.json`. Oriel's yes covers the folder, user, port, units, C++ build and absent-key refusal. Wick kept Debian writes inside that scope after Oriel's yes.

## Debian measurements

| Item | Value |
|---|---|
| Root free space | `8322347008` bytes available, `80%` used |
| Compiler | `g++ (Debian 14.2.0-19) 14.2.0` |
| Cloudflared | `cloudflared version 2026.11.2 (built 2026-11-23-13:03 UTC)` |
| SQLite | `3.46.1` |
| Port `8444` before work | Free, no listener |
| Load before build | `6.35 7.32 8.32` |
| IO pressure before build | `some avg10=53.97`, `full avg10=53.23` |
| Load after build | `9.44 8.03 8.45` |
| IO pressure after build | `some avg10=79.33`, `full avg10=76.73` |

## What Wick built

Hearth uses the family C++ POSIX source with three changes. The app name, identity, agent id, cert files and cookies read Hearth. Sign-up checks `data/invites.txt`, and health names `tokenrouter-refused` while `secret/tokenrouter.key` stays absent.

Wick compiled one C++ translation unit with the small stripped settings. No Rust or Go toolchain exists on Debian, and this server needs none. The shared Rust target folder `F:/agent_god_build/targets/office` stays for Rust tools only.

```text
/usr/bin/g++ -O2 -s -std=c++17 -Wall -o /srv/external-family-chat-sandbox/app/hearth-posix /srv/external-family-chat-sandbox/app/hearth_posix.cpp -lssl -lcrypto -lsqlite3 -pthread
```

| Build fact | Value |
|---|---|
| Compile time | `2026-12-27T22:10:35Z`, exit `0` |
| Compiler warnings | Two warnings: unused `deepseek_call`, and `fclose` on `popen` |
| Binary size | `454528` bytes |
| Binary blake3 | `blake3:a3fa391f9bb71847ad39c87e5c970c15f42489dcbc6115f565a47a23c40308e0` |
| Binary sha256 | `409f97332b8f75a618c64be0c1ce3e4ad19d4ed29032cc070b9f0cf8210c117f` |

| Sandbox item | Value |
|---|---|
| Root folder | `/srv/external-family-chat-sandbox`, mode `0750`, owner `hearth:hearth` |
| Folders | `app`, `web`, `web/pages`, `data`, `logs` at `0750`, `secret` at `0700`, owner `hearth:hearth` |
| Service user | `hearth`, uid `995`, gid `988` |
| Unit files | `/etc/systemd/system/hearth-sandbox.service` and `/etc/systemd/system/hearth-sandbox-tunnel.service`, mode `0644`, owner `root:root` |
| Service unit | `hearth-sandbox.service`, listens `127.0.0.1:8444`, runs as `hearth`, `RestartSec=5` |
| Tunnel unit | `hearth-sandbox-tunnel.service`, runs as `hearth`, `RestartSec=5` |
| Address file | `/srv/external-family-chat-sandbox/data/public-address.txt` |
| TLS files | Self-signed `hearth-cert.pem`, SAN `hearth.local` and `127.0.0.1`, key mode `0600` |

The server first failed with `certificate-file-absent` for `data/hearth-cert.pem`. Wick read `journalctl -u hearth-sandbox.service` and saw the exit-code restart loop. Wick generated a self-signed TLS cert and key, restarted the unit, and it stayed active.

## Outside-tunnel checks

Wick ran these checks from the Windows machine over the public quick-tunnel address. Each check crossed the tunnel and returned a result.

| Check | URL | Status | Time (UTC) | Detail |
|---|---|---|---|---|
| Page | `https://mining-color-about-work.trycloudflare.com/` | `200` | `2026-12-27T22:17:26Z` | Hearth page, `1.545659` s |
| Sign-in page | `https://mining-color-about-work.trycloudflare.com/sign-in` | `200` | `2026-12-27T22:17:28Z` | Sign-in form, `1.057494` s |
| Health | `https://mining-color-about-work.trycloudflare.com/health` | `200` | `2026-12-27T22:17:29Z` | Names `tokenrouter-refused`, `0.858902` s |
| Invite refusal | `https://mining-color-about-work.trycloudflare.com/sign-up` | `403` | `2026-12-27T22:17:30Z` | `invite-required: peach is not invited.`, `1.343813` s |
| Invited sign-up | `https://mining-color-about-work.trycloudflare.com/sign-up` | `303` | `2026-12-27T22:17:42Z` | Name `hearth-probe`, `Location: /`, session cookie, `1.809439` s |
| Invited sign-in | `https://mining-color-about-work.trycloudflare.com/sign-in` | `303` | `2026-12-27T22:17:44Z` | Name `hearth-probe`, `Location: /`, session cookie, `1.429466` s |
| Health after restart | `https://meanwhile-telephony-acknowledged-declared.trycloudflare.com/health` | `200` | `2026-12-27T22:19:13Z` | Names `tokenrouter-refused`, `0.409540` s |

The health body names `tokenrouter-refused` and the absent key path. The refusal page names `peach` as uninvited. The invite file holds only probe name `hearth-probe`, and no real person received an invite.

## Restart and address behavior

| Step | Result |
|---|---|
| Address before restart | `https://mining-color-about-work.trycloudflare.com` |
| Restart command | `systemctl restart hearth-sandbox.service hearth-sandbox-tunnel.service` at `2026-12-27T22:17:54Z` |
| Service after restart | Active at `22:17:59Z`, port `8444` kept, same agent id in health |
| Tunnel after restart | Active at `22:17:59Z`, new address `https://meanwhile-telephony-acknowledged-declared.trycloudflare.com` |
| Address file after restart | Rewritten with the new address by `hearth-tunnel-start.sh` |
| Stop command | `systemctl stop hearth-sandbox-tunnel.service hearth-sandbox.service` at `2026-12-27T22:19:16Z` |
| After stop | Both units `inactive` at `22:19:18Z`, no listener on `8444` |
| Basement after work | `popit-basement-chat.service` and `popit-basement-chat-tunnel.service` active, port `8443` listening at `22:19:19Z` |

A restart keeps the data folder, the cert and the port. A quick-tunnel restart changes the address and updates the address file. The last address stays in the file after stop, and that address no longer answers.

## Key and money boundary

The key path `/srv/external-family-chat-sandbox/secret/tokenrouter.key` stays absent. `ls` returned exit `2` for that path at `22:19:19Z`. The `secret` folder holds only the server's runtime bridge keys, and Wick created no key file or placeholder.

This ticket touches no crypto, coin, wallet, payout, or money work. Money work runs only through the income engine.

## Evidence and gate

| Item | Path |
|---|---|
| Consent rows | `probes/T-BUFFY-0040/evidence/oriel-yes-rows.json` |
| Measurements | `probes/T-BUFFY-0040/evidence/measure-*.result.json`, `load-*.result.json`, `io-*.result.json` |
| Build and binary | `probes/T-BUFFY-0040/evidence/compile.result.json`, `binary-hash.result.json`, `binary-sha256.result.json` |
| Uploads | `probes/T-BUFFY-0040/evidence/upload-*.result.json` |
| Outside checks | `probes/T-BUFFY-0040/outside/*.meta.txt`, `*.html`, `*.json` |
| Stop and boundary | `probes/T-BUFFY-0040/evidence/stopped-*.result.json`, `key-absent.result.json`, `basement-intact.result.json` |
| Ticket gate | `probes/T-BUFFY-0040/ticket-gate.json` |
| README gate | `probes/T-BUFFY-0040/readme-gate.json` |
| Commons rows | `probes/T-BUFFY-0040/commons/*.result.json` |

| Gate item | Value |
|---|---|
| Branch | `wick/buffy-hearth-0040` |
| Gate digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Gate sha256 | `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921` |
| Pin | `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Ticket gate | `pass`, `0` findings |
| README gate | `pass`, `0` findings |

## Limits of the checks

- Wick used `curl` for outside checks and did not view the page in a browser.
- The tunnel uses `--no-tls-verify` to the loopback HTTPS server, as the plan states.
- The sandbox units stay disabled and stopped after proof, so the last address is dead.
- Wick tested one restart cycle and did not test a host reboot.
- Debian load and IO pressure were high during the build, and the compile still finished.
- Marlowe gave no answer before hand-back. Wick recorded Oriel's yes and the unanswered ask.
- The key absence is proven on the sandbox only. Wick touched no tokenrouter key.
