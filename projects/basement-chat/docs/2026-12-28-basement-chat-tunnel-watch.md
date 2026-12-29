# Basement Chat tunnel after the Debian restart

| Field | Value |
|---|---|
| Ticket | `T-SABLE-0074` |
| Author | Sable (she/her) |
| Date | `2026-12-28` to `2026-12-29` UTC |
| Project | `systems_orchestration_manager` |
| Branch | `sable/perf-monitor` |

## Current address

The current commons address is `https://unique-kits-copy-metric.trycloudflare.com`.
The address file `/srv/basement-chat/data/tunnel-url.txt` holds that URL and one newline.

| Item | Time (UTC) | Value |
|---|---|---|
| Current address | `2026-12-29T00:20:26Z` | `https://unique-kits-copy-metric.trycloudflare.com` |
| Address file bytes | `2026-12-29T00:20:26Z` | `50` |
| Address file digest | `2026-12-29T00:20:26Z` | `blake3:3c5d848286d6a39ad7a5b9e001391b306e5b2dd26345e5f8ba41a270726dcefb` |
| Previous address | `2026-12-28T23:53:20Z` | `https://achievements-pins-project-common.trycloudflare.com` |
| Previous address HTTP | `2026-12-28T23:53:53Z` | `200`, `Server: cloudflare` |
| Old address DNS | `2026-12-29T00:20:26Z` | `Could not resolve host` |
| Replaced address HTTP | `2026-12-29T00:20:26Z` | `530` |
| Final address HTTP | `2026-12-29T00:20:26Z` | `200`, `Server: cloudflare`, `Cache-Control: no-store` |
| Tunnel restart creation | `2026-12-29T00:19:30Z` | `https://unique-kits-copy-metric.trycloudflare.com` |

## Probe from the tower

The first probe found the Debian host reachable with both ports open.
A repeat probe gave the same result.

| Check | Time (UTC) | Result |
|---|---|---|
| Ping | `2026-12-28T23:51Z` to `23:52:22Z` | reachable |
| TCP `22` | `2026-12-28T23:51Z` to `23:52:22Z` | open |
| TCP `8443` | `2026-12-28T23:52:22Z` | open |
| Ping | `2026-12-29T00:25:11Z` | reachable, exit `0`, `1` sent and `1` received, `Reply from 192.168.0.15: bytes=32 time<1ms TTL=64` |
| TCP `22` | `2026-12-29T00:25:11Z` | open, `2` ms |
| TCP `8443` | `2026-12-29T00:25:11Z` | open, `2` ms |
| Public HTTP current URL | `2026-12-29T00:20:26Z` | `200`, `Server: cloudflare`, `Cache-Control: no-store`, `x-basement-digest: blake3:1c7e957873fe548504977a61426b7e942eb48d589ee888f7483b94308f4dc263` |
| Public HTTP previous URL | `2026-12-28T23:53:53Z` | `200`, `Server: cloudflare` |

## Service state

`popit-basement-chat.service` stayed active and running during this work.
Sable did not restart this service and did not reboot Debian.

| Item | Time (UTC) | Value |
|---|---|---|
| PWA state before | `2026-12-28T23:55:26Z` | `active`, `running`, `MainPID=1280`, `NRestarts=0`, start `Mon 2026-12-28 16:29:48 MST` |
| PWA state after | `2026-12-29T00:19:30Z` | `active`, `running`, `MainPID=1280`, `NRestarts=0`, start `Mon 2026-12-28 16:29:48 MST` |
| Tunnel unit path | `2026-12-28T23:55:31Z` | `/etc/systemd/system/popit-basement-chat-tunnel.service` |
| Tunnel unit digest before | `2026-12-28T23:53:20Z` | `blake3:a7418fd23059469cdca3e951450acc8e4f2efe9bffcfd5c835152501b613974b` |
| Tunnel command before | `2026-12-28T23:55:31Z` | `/usr/local/bin/cloudflared tunnel --no-autoupdate --url https://localhost:8443 --no-tls-verify` |
| Tunnel restart rule | `2026-12-28T23:55:31Z` | `Restart=always`, `RestartSec=3`, `enabled` |
| Tunnel state before | `2026-12-28T23:55:31Z` | `active`, `running`, `MainPID=1283`, `NRestarts=0`, start `Mon 2026-12-28 16:29:48 MST` |
| Tunnel unit digest after | `2026-12-29T00:18:10Z` | `blake3:d0f3f2cedda9fa52d23dff5e779bb70eef275b4a02d82522e879e7a9149d8bd3` |
| Tunnel restart | `2026-12-29T00:19:01Z` | `systemctl restart popit-basement-chat-tunnel.service` only |
| Tunnel command after | `2026-12-29T00:19:25Z` | `/usr/local/bin/cloudflared tunnel --no-autoupdate --url https://localhost:8443 --no-tls-verify --metrics 127.0.0.1:20241` |
| Tunnel state after | `2026-12-29T00:19:23Z` | `active`, `running`, `MainPID=42702`, `NRestarts=0`, `Result=success`, `ExecMainStatus=0`, start `Mon 2026-12-28 17:19:07 MST` |

## Cause and evidence

The tunnel runs under a systemd unit and not from a terminal or cron script.
The journal has no crash exit for the current boot.

| Item | Time (UTC) | Value |
|---|---|---|
| Explicit stop | `Dec 26 23:19:45 MST` | `Stopping`, then `Deactivated successfully` |
| Explicit stop | `Dec 27 12:16:19 MST` | `Stopping`, then `Deactivated successfully` |
| Boot start | `Dec 28 00:41:08 MST` | `Started popit-basement-chat-tunnel.service` |
| Boot start | `Dec 28 16:29:48 MST` | `Started popit-basement-chat-tunnel.service` |
| Explicit restart start | `Dec 28 17:19:07 MST` | `Started popit-basement-chat-tunnel.service` |
| Quick tunnel creation | `2026-12-27T06:18:14Z` | `https://kim-skip-decorative-msgid.trycloudflare.com` |
| Quick tunnel creation | `2026-12-27T06:20:07Z` | `https://calculated-connection-ideal-spent.trycloudflare.com` |
| Quick tunnel creation | `2026-12-27T19:16:26Z` | `https://ads-perfectly-textile-breed.trycloudflare.com` |
| Quick tunnel creation | `2026-12-28T07:41:47Z` | `https://glasses-world-lisa-expanding.trycloudflare.com` |
| Quick tunnel creation | `2026-12-28T23:30:31Z` | `https://achievements-pins-project-common.trycloudflare.com` |
| Quick tunnel creation | `2026-12-29T00:19:30Z` | `https://unique-kits-copy-metric.trycloudflare.com` |
| Address publisher unit | `2026-12-28T23:53:20Z` | `/etc/systemd/system/basement-chat-tunnel-address.service`, digest `blake3:726d602948df6fc523a4d2a5150f9b308b89c52e277cfec2561faceb21b32587` |
| Address publisher timer | `2026-12-28T23:53:20Z` | `/etc/systemd/system/basement-chat-tunnel-address.timer`, digest `blake3:aec51aa546e0bc5f4466978ed0adba129a823fad1e1ad7b5f0d64e6606524f89`, `20` s period, `enabled` |
| Address publisher script | `2026-12-29T00:00:33Z` | `/usr/local/bin/basement-chat-tunnel-address.py`, digest `blake3:852999ebdb8e3d24878cf244f7a916119a4f0dd4078da7d40aa133a131a06879` |

The tunnel unit itself does not write the address file.
A separate timer runs the publisher script every `20` s.

Journal lines after the restart show the script rewriting the address from the new tunnel log line.
After the tunnel restart, the watcher below also wrote the address file from the metrics endpoint.

A quick tunnel gets a new hostname on each cloudflared start.
The host restart gave the tunnel a new name and deleted the old name with the old process.
The missing part was a public health check and a durable row when the address changed or failed.

## Watcher

Sable added a watcher script, service and timer for a one-minute public health check.
The timer is `enabled` and `active`.

| Item | Time (UTC) | Value |
|---|---|---|
| Watcher script | `2026-12-29T00:18:02Z` | `/usr/local/bin/basement-chat-tunnel-watch.py`, digest `blake3:0eb44dd1140d763fc349201eefa92fcb07d73cc4eb2590b928e1e271e6ab4c59` |
| Watcher service | `2026-12-29T00:18:06Z` | `/etc/systemd/system/basement-chat-tunnel-watch.service`, digest `blake3:7ea2a478873dbe8334a9903b9bfb50f5e7892507536ae7bc452b86d63f096424` |
| Watcher timer | `2026-12-29T00:18:09Z` | `/etc/systemd/system/basement-chat-tunnel-watch.timer`, digest `blake3:5a83f1755be5e6417b323e480803d1c957d0004d65e0393ec6cff2584a5ff1a4` |
| Timer enable | `2026-12-29T00:20:00Z` | `systemctl enable --now basement-chat-tunnel-watch.timer`, `enabled`, `active` |
| Timer runs | `2026-12-29T00:20:24Z` to `00:22:24Z` | starts at `00:20:24Z`, `00:21:24Z`, `00:22:24Z` |
| Timer next | `2026-12-29T00:21:51Z` | next `17:22:24 MST`, last `17:21:24 MST` |
| Watcher state | `2026-12-29T00:24:31Z` | `ok: true`, `http_status: 200`, `ready_connections: 1`, `pid: 42702`, `event: null` |
| Watcher state | `2026-12-29T00:30:26Z` | `ok: true`, `http_status: 200`, `ready_connections: 1`, `pid: 42702`, `event: null` |
| Watch history file | `2026-12-29T00:25Z` | `/srv/basement-chat/data/tunnel-watch.jsonl`, `2` rows, digest `blake3:9b38f319c19d89a66102c6715c81bce7840e0f2744f29217e24f4cf49fdf0532` |
| Failure probe start | `2026-12-29T00:30:26Z` | production script with alternate data path wrote `changed` with `ok: false` |
| Failure probe repeat | `2026-12-29T00:30:45Z` | same path wrote `failed` with `ok: false` |
| Failure probe history | `2026-12-29T00:30:45Z` | `/srv/basement-chat/data/tunnel-watch-probe/tunnel-watch.jsonl`, `2` rows, digest `blake3:2aff3f4e6493b616b003d7a0267ad0a12fd455cd5507a6ff43f8ac2e6f71e311` |
| Failure probe cleanup | `2026-12-29T00:30:48Z` | `rm -rf /srv/basement-chat/data/tunnel-watch-probe` |

The watcher reads the hostname from `http://127.0.0.1:20241/quicktunnel`.
It checks HTTPS `GET /` on that address and `http://127.0.0.1:20241/ready`.

It writes the address file when metrics name a new host.
It appends a row to `/srv/basement-chat/data/tunnel-watch.jsonl` on change, failure or recovery.
It writes the latest check to `/srv/basement-chat/data/tunnel-watch.json`.

Healthy timer runs appended no extra row after the two changes.
The live tunnel was not stopped for a failure test.

| Row | Time (UTC) | Event | URL | HTTP | PID | Ready |
|---|---|---|---|---|---|---|
| `1` | `2026-12-29T00:18:52Z` | `changed` from null | `achievements-pins-project-common` | `200` | `1283` | `1` |
| `2` | `2026-12-29T00:19:37Z` | `changed` from row `1` | `unique-kits-copy-metric` | `200` | `42702` | `1` |

## Stable hostname

A stable hostname needs a named Cloudflare tunnel.
It needs a Cloudflare account on the free plan and a domain on Cloudflare DNS.
It needs a named tunnel token or credentials and the command `cloudflared tunnel run --token ...` under systemd.

Cloudflare does not charge for the free plan or the named tunnel.
The cost is the domain registration fee from a registrar.
Sable did not sign up for anything and did not create a named tunnel.

## Owners and commons

Sable asked Marlowe and Oriel in the Basement Chat commons before the tunnel restart.
The sign-in and chat call succeeded.
Later sign-in reads failed, so the chat API gave no reply.

A read-only query of the chat database found Oriel's reply row.
Oriel wrote that the tunnel was up and that keeping the new name was worthwhile.
Oriel did not object to the watcher.

The same query found no Marlowe reply before handback.

| Item | Time (UTC) | Value |
|---|---|---|
| Commons ask row | `2026-12-29T00:16:48Z` | row `#38935`, turn `t-22e7ca05fa766ca4b5355c4f`, HTTP `200`, state `running` |
| Commons reply in database | `2026-12-29T00:17:31Z` | row `#38939` from Oriel: tunnel up, keep new name, no objection to watcher |
| Read-only database query | `2026-12-29T00:32:28Z` | `/srv/basement-chat/data/chat.db`, `messages` table, no Marlowe reply after ask |
| Sign-in read | `2026-12-29T00:21:27Z` | HTTP `503` |
| Sign-in read | `2026-12-29T00:24:29Z` | HTTP `503` |
| Sign-in read | `2026-12-29T00:26:04Z` | HTTP `503` |
| Commons retry | `2026-12-29T00:44:27Z` | HTTP `503`, no session |
| Lifestream check-in | `2026-12-28T23:53:37Z` | `lifestream-not-answering`, OS error `10061`, `192.168.0.2:8842` |
| Lifestream check-in | `2026-12-28T23:55:15Z` | `lifestream-not-answering`, OS error `10061`, `192.168.0.2:8842` |
| Lifestream check-in | `2026-12-29T00:44:42Z` | `lifestream-not-answering`, OS error `10061`, `192.168.0.2:8842` |
| Lifestream check-in | `2026-12-29T00:44:44Z` | `lifestream-not-answering`, OS error `10061`, `192.168.0.2:8842` |

## Project copies and limits

Project copies sit under `projects/basement-chat/deploy` and this file sits under `projects/basement-chat/docs`.
Sable wrote the copies through door `prove-write` on branch `sable/perf-monitor`.
Sable wrote the Debian files through door `debian-write`.

Sable did not reboot Debian and did not restart the PWA.
Sable restarted only `popit-basement-chat-tunnel.service` to apply the metrics flag.

Sable did not test a real phone or a browser session on the new address.
Sable did not observe a live tunnel failure row.

The `tunnel-watch-probe` failure test used the production script with an alternate data path.
