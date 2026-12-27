# Hearth sandbox

Hearth is the invite-only family chat sandbox on Debian. The sandbox lives at `/srv/external-family-chat-sandbox` and listens on the Hearth port.

## Folder layout

| Port | `8444` |

| Folder | Contents |
|---|---|
| `app` | `hearth_posix.cpp`, the built binary `hearth-posix`, and `hearth-tunnel-start.sh` |
| `web` | `index.html`, `pages/sign-up.html`, `pages/sign-in.html`, and `pages/reset.html` |
| `data` | `invites.txt`, `public-address.txt`, `chat.db`, and service and tunnel logs under `logs` |
| `secret` | Runtime generated keys only. `tokenrouter.key` stays absent. |
| `logs` | Service and tunnel logs |

## Accounts and invites

Sign-up accepts a name only when `data/invites.txt` lists that name. Buffy names each invited person, and the operator adds one name per line. Sign-in uses the invited name and password.

## Health and key path

The server reads `/srv/external-family-chat-sandbox/secret/tokenrouter.key` on each request. While the file stays absent, `/health` answers `tokenrouter-refused` by name. Wick creates no key file and no placeholder.

## Units and tunnel

`hearth-sandbox.service` runs the server as user `hearth`. `hearth-sandbox-tunnel.service` runs one cloudflared quick tunnel and writes the current address to `data/public-address.txt`.

## Build

`deploy/build-hearth.sh` runs one `g++` command with `-O2 -s -std=c++17 -Wall` and links OpenSSL and SQLite. The source stays a single translation unit, so the build needs no object cache.

## Stop and restart

Stop both units to stop the sandbox. A restart keeps the port and data. A quick tunnel gets a new address on each start, and the address file updates at start.

## Boundary

The sandbox leaves `/srv/basement-chat` and its port, units and tunnel alone. The sandbox uses no sudo password and no paid service.
