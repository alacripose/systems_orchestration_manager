# The family's devices, and whether any of them can hold a public name

Ticket `RELAY-0003`. Governing law: Colorado. Nothing here was bought, trialled or priced.

Every read below ran through the door with a project-named ticket. The door refused a sibling path until the ticket named that project, which is the rule working.

## The devices found

| Device | What it is | Address | Reachable now | Can it hold a public listener |
|---|---|---|---|---|
| `DESKTOP-1PSLSA3` | This Windows box, the one that holds `F:` and `C:` | LAN, and `75.166.220.98` at the router | yes, I am on it | no, as found: the router forwards nothing |
| `cua-driver` | The Debian machine, `x86_64`, family fixture host | `192.168.0.15`, sshd on `22`, listeners on `8443`, `8444`, `8799` | yes, read-only, over the family ssh path | not as found: same router, no public address |
| `mako` | The owner's LG Nexus 4, serial `01acf2a84f107762`, Android 9, msm8960 | on USB, no network address | attached to this machine | no: it has no address and its kernel stage is `blocked` |

## What each answer rests on

**This machine has no public listener.** `check-host.net` asked two nodes in different countries to open five ports on `75.166.220.98`. Every node timed out on every port:

```
2299  at1 timed out   id1 timed out
2300  ca1 timed out   sg1 timed out
2222  br1 timed out   pl2 timed out
8443  at1 timed out   es2 timed out
22    de2 timed out   es1 timed out
```

**It has no public IPv6 either.** `curl -6 https://api64.ipify.org` printed nothing, `curl -6 https://ipv6.google.com` returned `000`, and `ipconfig` shows only `fe80::` link-local addresses.

**The Debian machine is reached, and it is not public.** Through the family transport and its key, `hostname` answered `cua-driver` and `uname -m` answered `x86_64`. Its listener table is `127.0.0.1:2222`, `0.0.0.0:22`, `0.0.0.0:8443`, `0.0.0.0:8444`, `0.0.0.0:8799` and `127.0.0.1:6463`. Those are LAN faces, behind the same router, so it has no public address of its own.

**It already carries the tool for a named tunnel, and no account to use it.** `cloudflared --version` answers `2026.11.2`. `ls /root/.cloudflared /etc/cloudflared` answers `No such file or directory` for both, and `cloudflared tunnel list` answers `Cannot determine default origin certificate path`. The binary is there; the account and the domain are not.

**mako is a phone, not a host.** `mako-ios6/README.md` states the device stage `passed` with serial `01acf2a84f107762`, `mako`, Android 9, msm8960, and the kernel stage `blocked` with `kernel-not-built`. It sits on USB. It has no address to be found and no userspace to run a listener in.

## The free relays, each tried rather than assumed

| Relay | Command | What came back |
|---|---|---|
| serveo, a chosen name | `ssh -R systems-route-2026:0:127.0.0.1:2299 serveo.net` | `ssh_confirm_remote_forward: parse packet: incomplete message` |
| serveo, plain | `ssh -R 0:127.0.0.1:2299 serveo.net` | `remote port forwarding failed for listen port 0` |
| localhost.run | `ssh -R systems-route:80:127.0.0.1:2299 nokey@localhost.run` | connected, and the banner says custom domains go through `admin.localhost.run` |
| tuns.sh | `ssh -R systems-route:0:127.0.0.1:2299 tuns.sh` | `Permission denied (publickey)` |
| pinggy free | two live cycles, 06:35 and 06:41 UTC | `cklfz…:37967` became `daozx…:37961`; the name moved on renewal |

Pinggy's own help page states it plainly: "To obtain a permanent or persistent URL, or to use your own domain, you must subscribe to Pinggy Pro."

## What this means for the one name Buffy needs

No family device has a public address today, so the first answer is refused by measurement, not by opinion. No free relay holds a fixed name without an account, so the second and third answers are refused the same way.

The route that does hold with no money, no account and no third party in the path is a **reverse dial**: this machine opens the connection out to Buffy's own host, which already has a name that never moves, and carries the relay back over that connection. Her side then reads this machine on its own loopback, and nothing about the address can move.

That needs one thing from her: the ssh endpoint of her container, and that it admits a key of ours. The key is the next act, not a request for money.
