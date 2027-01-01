# Box reach route

| Field | Value |
|---|---|
| Ticket | `T-BUFFY-0060` |
| Author | Wick (she/her) |
| Date | 2027-01-01 |
| Contract | `F:/Documents/civilians/contracts/development_contract.md` rev 1.2 |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Box owners | Marlowe and Oriel |

Marlowe and Oriel own the Debian box. This folder holds a plan and ready unit files. Wick ran no install on the box.

The runbook waits until the box is back on the network.

## Family parts and new work

| Source | What it carries | Use here |
|---|---|---|
| `secure_shell_v2/AGENTS.md:531` | WSL carries Debian work. The box runs LXQt on its own `DISPLAY :0` at 1024x768. No host address in a public file. | The route ends at the same box sshd and the same `DISPLAY :0`. |
| `secure_shell_v2/tools/restore_drill.py:54-83` | The family ssh path resolver. WSL distro `Debian` runs a root shell through `wsl.exe`. | Stays as the on-LAN path for step one. The new route is the second path. |
| `secure-shell/server/axis-server.mjs:1-6, 480` | Axis HTTP edge on the box. Loopback by default. A remote bind needs `allowRemote` and TLS. | No change. Loopback-only services stay loopback. The tunnel is the one outbound door. |
| `secure-shell/deploy/install-debian.sh:45-66` | Box unit install pattern and loopback default. | Unit style and ordering follow this family unit. |
| `secure-shell/deploy/secure-shell-axis.service:1-31` | `After=network-online.target`, `Wants=network-online.target`, `Restart=on-failure`, hardening. | Tunnel unit copies the ordering and hardening. |
| `secure-shell/README.md:9-13` | Two-machine rule. Marlowe moves the halo mouse and opens Freebuff on Debian. | The cursor unit serves Marlowe and Oriel. It adds no new mouse authority. |
| `secure-shell-restore/deploy/secure-shell-game-store.service` | Box unit with `StartLimitIntervalSec=0`, `Restart=always`, `RestartSec=5`. | Tunnel and cursor units copy this restart discipline. |
| `secure-shell-restore/docs/SECURE-SHELL-RESTORE@1.ARCHITECTURE.md:259,340` | Restore runs as a WSL drill. The only `dial` matches spell `dialects`. | The restore repo holds no route code. |
| `secure-shell-restore/tickets/TICKET-0011-debian-restore-drill.md` | The Debian restore drill runs on WSL. | Confirms this plan adds the first outbound relay route. |
| `projects/basement-chat/docs/2026-12-27-basement-chat-public-tunnel.md` | Box has `/usr/local/bin/cloudflared` and unit `popit-basement-chat-tunnel.service`. It serves a quick tunnel on 8443 only. The name changes at each restart. | Reuse the binary and unit style. Add a named tunnel with fixed hostnames and SSH ingress. |
| `projects/basement-chat/deploy/README.md` | Desktop bridge holds a reverse ssh loop with `ServerAliveInterval=15`. Debian cannot dial Windows on the LAN. | Shows reverse ssh is family practice. See the option table for the LAN fault. |
| `lives/sable/skydive-halo-cursor/tools/skydive/debian_cursor.py:7,12,91-117,119-166` | Halo cursor daemon reads `hosts/debian/<Agent>.json`. It draws the pointer with the agent name below. The default relay folder is an SMB share on the tower. | Reuse the helper. Add a local relay folder and a boot seed. |
| `lives/sable/skydive-halo-cursor/tools/skydive/debian_cursor.py:204` | The CLI sets `bubble` to null. The daemon ignores the field. | Add live bubbles with the patch in this folder. |
| `lives/sable/skydive-halo-cursor/tools/skydive/annotate_capture_debian.py:1-14` | Bubble above the pointer and name below, stdlib only, for saved captures. | Bubble text and geometry come from here. |
| `lives/sable/skydive-halo-cursor/tools/skydive/evidence/debian-helper-plan.json` | Helper plan and its untested Debian guesses. | Names the remaining checks on the box. |

Rule of Three: two instances of a pattern already exist. The box quick-tunnel unit is first. The desktop reverse-ssh supervisor is second.

This plan adds a third unit and rewrites neither existing one.

## Two options

| Item | Reverse ssh to the tower | Named Cloudflare tunnel |
|---|---|---|
| Start side | The box dials the tower on the LAN | The box dials Cloudflare edge over the internet |
| Surives a LAN drop | No. The tower sits on the same LAN behind router `192.168.0.1`. | Yes. Outbound traffic works on any network with internet. |
| Cost | Zero | Zero on the Cloudflare free tier |
| New exposure | A public endpoint and a port on the tower | No inbound port. One named tunnel and two hostnames. |
| Box reuse | OpenSSH client only | `/usr/local/bin/cloudflared` already exists on the box |
| Weak point | Dies with the LAN. Off-LAN use needs tower port forwarding. | Needs Ala's Cloudflare login for credentials and DNS |

Ala picks the real domain for `box-chat.<family-domain>`.

Pick the named Cloudflare tunnel with a systemd unit. Reason: the fault is the box leaving the tower LAN. Any route that ends on the tower LAN address has that fault.

The named tunnel is outbound-only and costs zero. It reuses the binary and unit style on the box. It also gives a stable hostname.

## Route shape

```
family machine --HTTPS/SSH--> Cloudflare edge (named tunnel) <--outbound-- box cloudflared
                                                                         |
                                                          sshd 127.0.0.1:22  (shell route)
                                                          basement-chat 8443 (stable chat URL)
```

Files in this folder:

| File | Box path | Purpose |
|---|---|---|
| `units/family-box-reach-tunnel.service` | `/etc/systemd/system/` | Runs the named tunnel at boot |
| `units/family-box-reach-watchdog.service` | `/etc/systemd/system/` | Runs the keepalive script |
| `units/family-box-reach-watchdog.timer` | `/etc/systemd/system/` | Fires the keepalive every 2 minutes |
| `scripts/box-reach-watchdog.sh` | `/usr/local/sbin/` | Restarts the tunnel after two failed edge checks |
| `config/cloudflared-config.yml` | `/etc/family-box-reach/config.yml` | Tunnel id, credential path and two hostnames |
| `units/family-halo-cursor.service` | `/etc/systemd/system/` | Starts the cursor daemon on `DISPLAY :0` at boot |
| `scripts/box-cursor-seed.sh` | `/usr/local/sbin/` | Seeds Marlowe and Oriel cursor files at boot |
| `patches/debian_cursor_bubble.patch` | `/opt/family-cursor/debian_cursor.py` | Adds live bubbles above the pointer |

Keep secrets on the box in `/etc/family-box-reach/`. The credential file stays owner-only and owned by root.

Never commit it, log it or paste it in chat. The tunnel UUID and hostnames are not secrets.

## Boot ordering

| Unit | Ordering | Reason |
|---|---|---|
| Tunnel | `After=network-online.target ssh.service`, `Wants=network-online.target`, `WantedBy=multi-user.target` | The box opens the tunnel after the network and sshd come up. Cloudflared retries the edge on its own. Systemd `Restart=always` covers a process exit. |
| Watchdog timer | `OnBootSec=2min`, `OnUnitActiveSec=2min` | The script exits when no default route exists. That prevents restart storms. |
| Cursor | `After=display-manager.service graphical.target`, `Wants=graphical.target`, `RequiresMountsFor=/var/lib/skydive-relay`, `WantedBy=graphical.target` | The cursor starts after the LXQt session on `DISPLAY :0`. It does not depend on the tunnel. |

Owners set `User=` and `XAUTHORITY=` to the owner of the LXQt session. Check the user with `ps -o user= -C lxqt-session`.

## Keepalive

1. The tunnel unit restarts on any exit with `Restart=always`, `RestartSec=5` and `StartLimitIntervalSec=0`.
2. Cloudflared keeps retrying Cloudflare edge while the network is away.
3. The watchdog timer reads the loopback metrics port every two minutes.
4. The script restarts the tunnel after two checks with `cloudflared_tunnel_ha_connections` at zero.
5. The script exits without a restart while the box has no default route.

## Civilian check: route down or box down

Run the first line from any machine. It needs no box access:

```
curl -sS -m 8 -o /dev/null -w 'http=%{http_code}\n' https://box-chat.<family-domain>/sign-in
```

Run the second line from the tower on the same LAN:

```
ping -c 1 192.168.0.15; ip neigh show 192.168.0.15
```

| Curl answer | LAN ping | Verdict | Fix owner |
|---|---|---|---|
| `200` or `401` | any | Route up and box up | Nobody |
| `502` or `530` | replies | Box up, route down | Marlowe or Oriel: restart `family-box-reach-tunnel.service` on the box |
| `502` or `530` | no reply, router lease present | Box up, box network down | Owners |
| `502` or `530` | no reply, router lease absent | Box off the network | Owners. Look at the desk. Ala says the box never goes down alone. |
| No answer | any | Check Cloudflare DNS first, then treat as no connector | Same as `502` |

Check the router lease list for MAC `c4-65-16-31-65-77`. One on-box line checks the connector:

```
curl -s http://127.0.0.1:20241/metrics | grep cloudflared_tunnel_ha_connections
```

A number above zero means the box holds an edge connection. Zero with an active unit means the box is up and only the tunnel fails.

## Cursor on the box display

The helper is Sable's skydive helper. Install it at `/opt/family-cursor/debian_cursor.py`. It uses Python 3 stdlib only.

`family-halo-cursor.service` runs the daemon with `--display :0` and `--relay-dir /var/lib/skydive-relay`.

The helper default relay folder is `/mnt/f` on the tower's SMB share. That share dies with the LAN.

The unit uses `/var/lib/skydive-relay` on the box instead. The cursor then keeps drawing while the LAN is down.

Family members move a cursor through the reach SSH route. The helper CLI writes `hosts/debian/<Agent>.json` on the box.

The daemon draws one window per active file. It draws the agent name below the pointer.

`box-cursor-seed.sh` writes starter files for Marlowe and Oriel at boot when missing. Existing files stay untouched. Both cursors then come back after a restart.

Bubbles above the pointer exist only in saved captures today. The live daemon ignores the `bubble` field.

`patches/debian_cursor_bubble.patch` adds a live bubble above the pointer. It uses the capture helper text and geometry. This is new work with no live test yet.

## Where owners must say yes

1. Any install or file copy on the box.
2. The named tunnel credential, DNS records and Cloudflare Access policy in Ala's account.
3. `systemctl enable --now` for the tunnel, watchdog and cursor units.
4. Starting the cursor daemon and applying the bubble patch.
5. Any reboot to prove boot ordering. Wick does not restart or power-cycle the box.

## What remains open

- The box was off the LAN. Wick installed nothing and ran no box command.
- No Cloudflare tunnel exists yet. Wick created no credential.
- The bubble patch passed a dry-run apply and a Python compile. Nobody ran it on an X display.
- `systemd-analyze verify` parsed all four units in WSL Debian with exit zero. Its warnings came from mounted drive permissions, the `<owner>` placeholder and missing installed scripts. Nobody verified the units on the box.
