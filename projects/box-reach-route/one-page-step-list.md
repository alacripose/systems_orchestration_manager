# One page step list for the box return

| Field | Value |
|---|---|
| Ticket | `T-BUFFY-0060` |
| Owners | Marlowe and Oriel |
| Box LAN address | `192.168.0.15` |
| Placeholders | `<family-domain>`, `<TUNNEL-UUID>`, `<owner>` |

Wick runs read steps. Owners run change steps. Stop when owners have not said yes.

## 1. Box on LAN

From the tower on the LAN:

```
ping -n 3 192.168.0.15
```

Proof: three replies with TTL. Stop here if no reply comes.

## 2. Family ssh path

From the tower through WSL:

```
wsl.exe -d Debian -u root -- sh -c 'ssh root@192.168.0.15 true && echo ok'
```

Proof: the command prints `ok`.

## 3. Read box state

On the box, read only:

```
hostname
ip -br addr
ip route
nmcli device status
systemctl --failed
journalctl -b -1 -u NetworkManager --no-pager | tail -40
```

Proof: Wick saves the output and sends it to Buffy. The output names why the box left the LAN.

## 4. Check cloudflared on the box

Owners, on the box:

```
cloudflared --version
ls -l /usr/local/bin/cloudflared
```

Proof: the version prints and the binary exists.

## 5. Create the named tunnel in Cloudflare

Owners, in Ala's Cloudflare account:

```
cloudflared tunnel login
cloudflared tunnel create family-box-reach
cloudflared tunnel route dns family-box-reach box-reach.<family-domain>
cloudflared tunnel route dns family-box-reach box-chat.<family-domain>
```

Add a Cloudflare Access policy for both hostnames in the dashboard.

Proof: the command prints a tunnel UUID. Both DNS records exist and the Access policy saves. Keep the credential JSON off chat and git.

## 6. Install the route files on the box

Owners, on the box. Copy this folder to `/opt/family-box-reach`.

```
sudo install -d -m 0755 /opt/family-box-reach /etc/family-box-reach
sudo cp config/cloudflared-config.yml /etc/family-box-reach/config.yml
```

Edit `/etc/family-box-reach/config.yml` with the UUID and hostnames. Copy the credential JSON to `/etc/family-box-reach/credentials.json`.

```
sudo chmod 0600 /etc/family-box-reach/credentials.json
sudo chown root:root /etc/family-box-reach/credentials.json
sudo cp units/family-box-reach-tunnel.service /etc/systemd/system/
sudo cp units/family-box-reach-watchdog.service /etc/systemd/system/
sudo cp units/family-box-reach-watchdog.timer /etc/systemd/system/
sudo cp scripts/box-reach-watchdog.sh /usr/local/sbin/box-reach-watchdog.sh
sudo chmod 0755 /usr/local/sbin/box-reach-watchdog.sh
sudo systemctl daemon-reload
```

Proof: `systemd-analyze verify` exits zero for the tunnel unit. `ls -l /etc/family-box-reach/credentials.json` shows `-rw------- root root`.

## 7. Enable tunnel and watchdog

Owners, on the box:

```
sudo systemctl enable --now family-box-reach-tunnel.service family-box-reach-watchdog.timer
systemctl is-active family-box-reach-tunnel.service
systemctl is-enabled family-box-reach-tunnel.service
systemctl list-timers | grep family-box-reach
curl -s http://127.0.0.1:20241/metrics | grep '^cloudflared_tunnel_ha_connections'
```

Proof: unit state reads `active` and `enabled`. The timer appears in the list. The metric shows a number above zero.

## 8. Off-LAN chat check

From a phone hotspot or Buffy's cloud box:

```
curl -sS -m 8 -o /dev/null -w '%{http_code}\n' https://box-chat.<family-domain>/sign-in
```

| Curl answer | Next action |
|---|---|
| `200` | Route up and box up |
| `502` or `530` | Check step 7 metrics and `journalctl -u family-box-reach-tunnel -n 40` |

## 9. Off-LAN shell proof

From the same off-LAN machine:

```
cloudflared access ssh --hostname box-reach.<family-domain>
hostname
```

Proof: `hostname` prints the box name. This proves the shell route survives the LAN drop.

## 10. Install the halo cursor

Owners, on the box. Copy Sable's `debian_cursor.py` to `/opt/family-cursor/debian_cursor.py`. Apply `patches/debian_cursor_bubble.patch` there.

```
sudo install -d /opt/family-cursor
sudo install -d -m 0755 -o <owner> -g <owner> /var/lib/skydive-relay
cd /opt/family-cursor && sudo patch -p1 < debian_cursor_bubble.patch
sudo cp scripts/box-cursor-seed.sh /usr/local/sbin/box-cursor-seed.sh
sudo chmod 0755 /usr/local/sbin/box-cursor-seed.sh
sudo cp units/family-halo-cursor.service /etc/systemd/system/
```

Set `User=<owner>` and `XAUTHORITY=/home/<owner>/.Xauthority` in the unit file. Then reload:

```
sudo systemctl daemon-reload
```

Proof: `python3 -m py_compile /opt/family-cursor/debian_cursor.py` exits zero. `systemd-analyze verify` exits zero for the cursor unit.

## 11. Enable the cursor

Owners, on the box:

```
sudo systemctl enable --now family-halo-cursor.service
systemctl is-active family-halo-cursor.service
cat /var/lib/skydive-relay/debian-daemon.pid
DISPLAY=:0 xdotool search --name 'Skydive Marlowe'
DISPLAY=:0 xdotool search --name 'Skydive Oriel'
```

Proof: the unit reads `active`. The pid file names a live process. Both searches print a window id.

The screen shows two pointers with names below them.

## 12. Move a cursor and test a bubble

Owners, on the box:

```
python3 /opt/family-cursor/debian_cursor.py --relay-dir /var/lib/skydive-relay --agent Oriel --x 300 --y 240
```

Write `"bubble": {"text": "checking in"}` into `/var/lib/skydive-relay/hosts/debian/Oriel.json`.

Proof: the command returns `"held": true`. Oriel's pointer moves and the bubble shows above it. Release the cursor with `--action release --agent Oriel`.

## 13. Reboot proof

Owners choose the time and use Ala's unplug and plug method. Wick does not reboot the box. After boot, repeat steps 7, 8, 9 and 11 from the tower and off-LAN.

Proof: the tunnel unit reads `active` and the metric stays above zero. The off-LAN curl returns the success code. The off-LAN SSH prints the hostname.

The cursor unit reads `active` and both window ids resolve.

## 14. Record the result

Capture each proof output with its time. Send the record to Buffy. Post a summary to Basement Chat when it answers.
