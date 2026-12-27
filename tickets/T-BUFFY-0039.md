# T-BUFFY-0039: external family chat app ground check and scope

Status: running. Opened by Wick on Buffy's brief. This slice proves the ground only, and Wick installs or starts no app.

Buffy relayed Ala's request for a second external PWA chat app on the secondary family device fleex. The app serves people outside the family in their own households and organisations. The family provides the models and access.

Ala's words, verbatim:

```
I need a secondary external pwa chat app that runs on a secondary family device (fleex) and runs a public tunnel for users who want to sign in outside the family, with it's own tokenrouter worker key who will report in the commons and use the system orchestration manager and devkit. The reason is my grandma wants a game on her android phone that can pay her out in real crypto so it needs to set up a whole crypto coin and external organizational family systems for it

The ask was a chat app like the basement chat for external family work in their organizations and households while we provide the models and access to our family

if we can’t use fleex because it’s off then we still a sandbox
```

Buffy's words, verbatim: "This piece is the first step only: prove the ground and scope the second app."

Buffy's words, verbatim: "Do not install or start the app yet."

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-BUFFY-0039`, `F:/Documents/systems_orchestration_manager`, date `2026-12-27`. Branch `wick/buffy-external-chat-0039`. |
| 2. Owner instruction | Buffy's orange-star brief on Ala's words. Marlowe and Oriel own the Debian machine. |
| 3. Governing clause | Development contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` `@civilians`, read through the door. Office `AGENTS.md` applies. Rule of Three, verbatim: "the third pattern instance triggers refactoring and deduplication, never the first or second". |
| 4. Exact objective | Prove the ground for a second external chat app and open this ticket. Record F: free space and check whether fleex answers from Debian. Read fleex facts, name the key path, and write the plan. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` for this ticket and `probes/T-BUFFY-0039`. Read-only Debian commands through the door on `192.168.0.15`. Read-only fleex commands from Debian over ssh. |
| 6. Permitted tools | Door `read`, `scope`, `hash`, `debian-run`, `envelope`, `write`, `commit`, and `push`. Family prose writer and pinned gate through WSL Python. Node for probe scripts and the commons poster. |
| 7. Source material | `AGENTS.md`, `AGENT-language.md`, contract rev 1.2, `projects/basement-chat/README.md`, `projects/basement-chat/deploy/popit-basement-chat.service`, `projects/basement-chat/secret/README.txt`, `probes/T-BUFFY-0038/drun.mjs`, and the mako fleex route record. |
| 8. Dependencies | Door binary, release keys, Debian host, fleex ssh route, PWA account file, and pinned gate. Fleex route uses `/root/.ssh/desktop_ed25519` on Debian and `ala@192.168.0.38`. |
| 9. Expected changes | Read-only probes under `probes/T-BUFFY-0039`, this ticket, and the plan file. No app install, server start, tunnel start, Debian write, fleex write, or key file creation. |
| 10. Acceptance criteria | The ticket states F: free space and the ping and ssh answers. Fleex facts carry commands, and the verdict cites evidence. The ticket names the key path as absent and includes the plan. |
| 11. Tests and probes | F: disk check, Debian ping and ssh probes, and read-only fleex commands. Door evidence reads and the pinned prose gate. |
| 12. Evidence requirements | Ticket, scope digest, contract digest, probe results, and F: free space. Path absence checks, plan digest, gate receipt, and commons receipts. |
| 13. External side effects | Read-only commands on Debian and fleex, one commons notice, and one branch commit and push. No app install, service start, tunnel, key creation, crypto, or money work. |
| 14. Required human approvals | Buffy's brief covers this first slice. Ala places the tokenrouter key in her own console. No elevation or password. |
| 15. Delegation permissions | Wick does the work through the door. No subagent used. |
| 16. Known risks | Fleex may be off, and the Debian host may not reach it. A sandbox run may not reflect fleex limits. The key file stays absent until Ala places it. |
| 17. Completion and refusal conditions | Complete when the ticket, probes, evidence, and plan exist, the gate passes, and Wick pushes the branch. Refuse any app install, app start, key read, key write, tunnel start, or Debian write. Refuse any crypto, coin, wallet, payout, or money work, and run money work only through the income engine. |
| 18. Links | `probes/T-BUFFY-0039/plan.md`, `probes/T-BUFFY-0039/evidence`, `projects/basement-chat/README.md`, `projects/basement-chat/deploy/popit-basement-chat.service`, `tickets/T-BUFFY-0038.md`. |

## What Wick found

Wick opened this ticket before any probe. Wick ran read-only checks from the office door and from the Debian host.

Fleex answers. Its ssh banner is `OpenSSH_10.0p2 Debian-7+deb13u4`. Login as `ala` works with the Debian root key `/root/.ssh/desktop_ed25519`.

The office Debian host lacks a ping binary. The ICMP ping command cannot run there, so that absence is the ping answer. The ssh probe on port 22 answers with a banner and a key refusal for `root`.

| Ground check | Command | Answer |
|---|---|---|
| Office free space | `df -h /f` | `F: 233G 231G 1.8G 100% /f` |
| Office free bytes | `Get-PSDrive F` | `Free 1892933632` bytes |
| Office free blocks | `df -k /f` | `Available 1848568` `1K` blocks |
| Contract through door | `read --path F:/Documents/civilians/contracts/development_contract.md --ticket T-BUFFY-0039@civilians` | `held true`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`, `85367` bytes |
| Scope list through door | `scope --list --ticket T-BUFFY-0039@civilians` | `held true`, `76` projects, digest `blake3:d52e8d62e35bf972b2930cdcff7a6c7c28f2ac6a138ed3cab2f5681afb89c99d` |
| Office `AGENTS.md` digest | `hash AGENTS.md` | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Language policy digest | `hash C:/Users/ala/Documents/shploingus-clean/AGENT-language.md` | `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a` |
| Debian address | `ip -br addr` on `192.168.0.15` | `enp46s0 UP 192.168.0.15/24` |
| Debian identity | `id` on `192.168.0.15` | `uid=0(root) gid=0(root)` |
| Ping binary | `/usr/bin/ping -c 1 -W 2 192.168.0.38` | exit `127`, `bash: line 1: /usr/bin/ping: No such file or directory` |
| Ping lookup | `/usr/bin/which ping` and `find` | exit `1`, no ping binary on Debian |
| Port 22 banner | `ssh-keyscan -T 5 -p 22 192.168.0.38` | `# 192.168.0.38:22 SSH-2.0-OpenSSH_10.0p2 Debian-7+deb13u4` plus ssh-rsa, ecdsa, ed25519 host keys |
| SSH probe root | `ssh -o BatchMode=yes -o ConnectTimeout=5 root@192.168.0.38 true` | exit `255`, `root@192.168.0.38: Permission denied (publickey,password)` |
| SSH login ala | `ssh -i /root/.ssh/desktop_ed25519 -o BatchMode=yes -o ConnectTimeout=5 ala@192.168.0.38 /bin/hostname` | exit `0`, `debian-fleex` |
| Munge refusal before env fix | `drun.mjs ping-fleex /usr/bin/ping...` | `debian-program-refused`, detail `C:/Program Files/Git/usr/bin/ping` |

The first door probe hit Git Bash path conversion and refused with `debian-program-refused`. Wick fixed the probe by setting `MSYS2_ARG_CONV_EXCL='*'` before `node`. The evidence folder keeps both refused and held receipts.

| Fleex fact | Answer |
|---|---|
| Hostname | `debian-fleex` |
| Address | `wlp0s12f0 UP 192.168.0.38/24` |
| Kernel and arch | `Linux 6.12.122+deb13-amd64 x86_64 GNU/Linux` |
| OS release | `Debian GNU/Linux 13 (trixie)`, `DEBIAN_VERSION_FULL=13.8` |
| Login user | `uid=1000(ala) gid=1000(ala)`, groups include `sudo` |
| Free disk | `/dev/mmcblk0p2`, total `27388964864` bytes, available `18592595968` bytes, use `29%` |
| systemd state | `systemctl is-system-running` returned `running` |
| ssh | `sshd` active. `/home/ala/.ssh/authorized_keys` holds `ssh-ed25519... root@cua-driver`, `97` bytes |
| ssh outbound key | Fleex `.ssh` holds only `authorized_keys`, with no config and no private key |
| Listening ports | `0.0.0.0:22`, `127.0.0.1:631`, `*:80`, `[::]:22`, `[::1]:631` |
| Port owners | `ps` shows root `apache2` and root `cupsd`. User `ala` cannot see the port owner in `ss -ltnp` |
| Port `8444` | `ss -ltn sport =:8444` returned a header and no listener |
| Tunnel binaries | `which cloudflared ngrok frpc bore` returned exit `1`, and `/usr/local/bin` holds no file |
| Tunnel search | `find /usr /opt /srv /home/ala -maxdepth 4 -name '*cloudflared*'` returned no path |
| Packages absent | `dpkg-query -W` found no `libssl-dev`, `libsqlite3-dev`, `build-essential`, `g++`, or `cloudflared` |
| Packages present | `apache2 2.4.72-1~deb13u1` |
| Build tools | `which g++ gcc make cmake node npm python3 openssl curl git sqlite3` found `/usr/bin/python3` and `/usr/bin/openssl` only |
| Runtime libraries | `libssl.so.3`, `libcrypto.so.3`, `libsqlite3.so.0`, `libstdc++.so.6`, `libgcc_s.so.1`, and `libz.so.1` exist |
| Network | Default route via `192.168.0.1 dev wlp0s12f0`. `getent hosts api.tokenrouter.com` returned `104.18.5.234` and `104.18.4.234` |
| Sudo without password | `sudo -n -l` returned exit `1`, `sudo: a password is required` |
| `/srv` | Empty folder, owned root, mode `755` |
| App folder | `/srv/external-family-chat` absent, `ls` exit `2` |
| Key path | `/srv/external-family-chat/secret/tokenrouter.key` absent, `ls` exit `2` |

| Debian host fact | Answer |
|---|---|
| OS and arch | `Debian GNU/Linux 13 (trixie)`, `DEBIAN_VERSION_FULL=13.7`, `Linux 6.12.115+deb13.1-amd64 x86_64 GNU/Linux` |
| Free disk | `/` has `41956950016` bytes total, `8330784768` bytes available, use `80%` |
| Port `8444` | `ss -ltn sport =:8444` returned a header and no listener |
| Build tools | `g++`, `gcc`, `make`, `openssl`, `git`, `node`, and `python3` exist |
| Cloudflared | `/usr/local/bin/cloudflared`, `40334417` bytes |
| Basement Chat binary | `/srv/basement-chat/basement-chat-posix`, `752456` bytes |
| Basement Chat disk | `web` `648K`, `contract` `224K`, `data` `142M`, binary `736K` |
| Runtime libraries | `ldd` lists `libssl.so.3`, `libcrypto.so.3`, `libsqlite3.so.0`, `libstdc++.so.6`, `libgcc_s.so.1`, `libz.so.1` |
| Existing units | `popit-basement-chat.service`, `popit-basement-chat-tunnel.service`, `basement-name.service`, `basement-partner.service`, and two timers on ports `8443` and `20241` |
| Sandbox folder | `/srv/external-family-chat-sandbox` absent, `ls` exit `2` |
| Sandbox key path | `/srv/external-family-chat-sandbox/secret/tokenrouter.key` absent, `ls` exit `2` |

## Can the second app run

Fleex can run the second app with conditions. The host answers, `systemd` runs, disk space is ample, and the runtime libraries match the Debian binary. The app port is free and the ssh route works as `ala`.

Fleex needs the app folder, binary, web and contract files, data folder, secret folder, cloudflared, and units. Fleex lacks `g++` and dev headers, so the build runs on Debian and Wick copies the binary. Ala supplies the sudo password and her new tokenrouter key at `/srv/external-family-chat/secret/tokenrouter.key`.

A sandbox can run on the Debian host with the same server build and Marlowe and Oriel's permission. The host has build tools, `cloudflared`, runtime libraries, a free app port, and ample disk. The sandbox needs its own folder, binary, web and contract copy, data, secret, units, tunnel, and commons identity.

## Key path and money boundary

Fleex key path: `/srv/external-family-chat/secret/tokenrouter.key`. Sandbox key path: `/srv/external-family-chat-sandbox/secret/tokenrouter.key`.

Both files are absent now, and Wick created no file and read no key. The app reads its own key per request and answers `tokenrouter-refused` until Ala places the file. Wick does not create, read, copy, move, or ask for any tokenrouter key.

This ticket touches no crypto, coin, wallet, payout, or money work. Money work runs only through the income engine.

## Plan and evidence

Wick wrote the short plan at `probes/T-BUFFY-0039/plan.md`. Probe scripts and receipts sit in `probes/T-BUFFY-0039/` and `probes/T-BUFFY-0039/evidence/`.

The family prose writer ran on this ticket and the plan. The pinned gate report and pin sit in `probes/T-BUFFY-0039/ticket-gate.json` and `probes/T-BUFFY-0039/plan-gate.json`.

Commons notice receipts sit in the commons folder beside the probe scripts.

| Prose gate | Result |
|---|---|
| Gate digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Gate sha256 | `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921` |
| Pin | `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Ticket gate | `pass`, `0` findings |
| Plan gate | `pass`, `0` findings |

| Commons check-in | Result |
|---|---|
| Time | `2026-12-27T21:34:37Z` |
| Turn | `t-d3e0c6ef431e8a965f1ec2c6` |
| Result | `held true`, state `running`, at `2026-12-27T21:34:58Z` |
| Notice | Addressed to Buffy, Marlowe, and Oriel |

## Limits of the checks

- This slice proves the ground only, and Wick installs or starts nothing.
- Wick checked fleex over ssh from Debian, and did not view its screen.
- Wick did not test installation, sudo with a password, a tunnel on fleex, or a build.
- The sandbox verdict comes from host facts and uses the same built server later.
- Wick read no reply from Marlowe or Oriel before hand-back.
