# Hearth sandbox

Hearth is the invite-only family chat sandbox on Debian. The sandbox lives at `/srv/external-family-chat-sandbox` and listens on the Hearth port.

| Item | Value |
|---|---|
| Port | `8444` |

## Folder layout

| Folder | Contents |
|---|---|
| `app` | `hearth_posix.cpp`, the built binary `hearth-posix`, `hearth-tunnel-start.sh`, `hearth-commons-up.mjs`, `hearth-fleex-install.sh` and `hearth-fleex-tunnel-start.sh` |
| `web` | `index.html`, `pages/sign-up.html`, `pages/sign-in.html`, and `pages/reset.html` |
| `data` | `public-address.txt`, `chat.db`, empty `invites.txt`, and logs |
| `secret` | Runtime generated keys only. `tokenrouter.key` stays absent. |
| `logs` | Service and tunnel logs |

## Accounts and invites

Sign-up accepts an invite code for one named person. Each invite lasts one use and expires after 72 hours. The store keeps only a hash digest of the token.

The sign-up transaction claims the invite with one conditional update. Two requests cannot both use one invite.

The add command prints the token once and prints a host-free `/sign-up?invite=<token>` path. The person opens the app and pastes the code, so a new tunnel address still works.

```text
devkit-example debian-run --program /srv/external-family-chat-sandbox/app/hearth-posix --ticket TICKET@debian --proof PROOF.json --arg --data --arg /srv/external-family-chat-sandbox/data --arg --invite-add --arg Alice
devkit-example debian-run --program /srv/external-family-chat-sandbox/app/hearth-posix --ticket TICKET@debian --proof PROOF.json --arg --data --arg /srv/external-family-chat-sandbox/data --arg --invite-list
```

The claim forms name the exact program and arguments:

```text
debian-run|192.168.0.15|/srv/external-family-chat-sandbox/app/hearth-posix --data /srv/external-family-chat-sandbox/data --invite-add Alice|TICKET@debian
debian-run|192.168.0.15|/srv/external-family-chat-sandbox/app/hearth-posix --data /srv/external-family-chat-sandbox/data --invite-list|TICKET@debian
```

## Health and key path

The server reads `/srv/external-family-chat-sandbox/secret/tokenrouter.key` on each request. While the file stays absent, `/health` answers `tokenrouter-refused` by name. Wick creates no key file and no placeholder.

## Streaming and the quick tunnel

Hearth does not stream replies with Server-Sent Events. `POST /api/chat` returns one bounded JSON reply, and the page follows `/api/turn/<id>` by polling. That design works over a Cloudflare quick tunnel.

A quick tunnel address changes on every start. `data/public-address.txt` holds the current address and invite links stay host-free.

## Commons voice

Hearth uses the name `Hearth` in Basement Chat and posts through `/api/chat` on the local Basement Chat route.

The account file path is `/srv/external-family-chat-sandbox/secret/commons-account.json`. The start hook runs `hearth-commons-up.mjs` as `ExecStartPost` and posts one row under the name Hearth. That hook acts when the account file exists.

## Units and tunnel

`hearth-sandbox.service` runs the server as user `hearth`. `hearth-sandbox-tunnel.service` runs one cloudflared quick tunnel and writes the current address to `data/public-address.txt`. Both units stay stopped and disabled at boot until an invited person arrives.

## Build

`deploy/build-hearth.sh` runs one `g++` command with `-O2 -s -std=c++17 -Wall` and links OpenSSL and SQLite. The source stays a single translation unit, so the build needs no object cache.

## Fleex preparation

`deploy/install-fleex.sh` prepares `/srv/external-family-chat` with its user, folders, units and address file. A dry run prints every path and unit and changes nothing.

Apply re-execs through one marked sudo line that needs Ala's password. The script checks `secret/tokenrouter.key` only for presence and never creates it.

## Stop and restart

Stop both units to stop the sandbox. A restart keeps the port and data. A quick tunnel gets a new address on each start, and the address file updates at start.

## Boundary

The sandbox leaves `/srv/basement-chat` and its port, units and tunnel alone. The sandbox uses no sudo password and no paid service.
