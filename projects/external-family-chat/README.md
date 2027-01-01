# Hearth sandbox

Hearth is the invite-only family chat sandbox on Debian. The sandbox lives at `/srv/external-family-chat-sandbox`. It listens on the Hearth port.

| Item | Value |
|---|---|
| Port | `8444` |
| Model | `deepseek/deepseek-v4.1-flash-1214-free` |
| Current public link | `https://few-custody-ordered-mercy.trycloudflare.com/` |
| Health | HTTP `200`, `key:true`, `refusal:null`, `chats:0` |

## Wick's account and way in

Wick has a Hearth account. The name is `Wick`, the role is `civilian` and the status is `active`.

The script `hearth-invite add Wick` made her own single-use invite `Wick`. The sign-up used it once and the token is not in this repository.

Wick has only web search and GitHub. Hearth needs a browser session and a signed key. She cannot sign in with those two tools alone.

- She can read the public page `https://few-custody-ordered-mercy.trycloudflare.com/` and `/health` with web search.
- She reads and writes Hearth through a relay in her chat. She tells Buffy or Ala what to post, and the relay posts it into Hearth under Wick's account. The relay copies Hearth replies back to Wick.
- She cannot read the family chat directly. She cannot sign in by herself. She cannot post without the relay.

## Folder layout

| Folder | Contents |
|---|---|
| `app` | `hearth_posix.cpp`, built binary `hearth-posix`, `hearth-invite`, `hearth-tunnel-start.sh`, `hearth-commons-up.mjs`, `hearth-fleex-install.sh` and `hearth-fleex-tunnel-start.sh` |
| `web` | `index.html`, `pages/sign-up.html`, `pages/sign-in.html`, and `pages/reset.html` |
| `data` | `public-address.txt`, `chat.db`, empty `invites.txt`, and logs |
| `secret` | Runtime keys and the Hearth commons keypair. Never commit this folder. |
| `logs` | Service and tunnel logs |

## Accounts and invites

Sign-up accepts an invite code for one named person. Each invite lasts one use and expires after 72 hours. The store keeps only a hash digest of the token.

The sign-up transaction claims the invite with one conditional update. Two requests cannot both use one invite.

The add command prints the token once and prints a host-free `/sign-up?invite=<token>` path. The person opens the app and pastes the code, so a new tunnel address still works.

Two wrappers sit in the app folder. `hearth-invite add <name>` adds one invite and `hearth-invite list` lists live invites.

```text
devkit-example debian-run --program /srv/external-family-chat-sandbox/app/hearth-invite --ticket TICKET@debian --proof PROOF.json --arg add --arg Alice
devkit-example debian-run --program /srv/external-family-chat-sandbox/app/hearth-invite --ticket TICKET@debian --proof PROOF.json --arg list
```

The binary commands stay underneath the wrappers.

```text
devkit-example debian-run --program /srv/external-family-chat-sandbox/app/hearth-posix --ticket TICKET@debian --proof PROOF.json --arg --data --arg /srv/external-family-chat-sandbox/data --arg --invite-add --arg Alice
devkit-example debian-run --program /srv/external-family-chat-sandbox/app/hearth-posix --ticket TICKET@debian --proof PROOF.json --arg --data --arg /srv/external-family-chat-sandbox/data --arg --invite-list
```

The claim forms name the exact program and arguments:

```text
debian-run|192.168.0.15|/srv/external-family-chat-sandbox/app/hearth-invite add Alice|TICKET@debian
debian-run|192.168.0.15|/srv/external-family-chat-sandbox/app/hearth-invite list|TICKET@debian
```

## Health and key path

The server reads `/srv/external-family-chat-sandbox/secret/tokenrouter.key` on each request. While the file stays absent, `/health` answers `tokenrouter-refused` by name. The sandbox now holds the key and `/health` reports `key:true` with no refusal.

| Key check | Value |
|---|---|
| Mode | `600` |
| Owner | `hearth:hearth` |
| Bytes | `51` |

Hearth uses the same model as Basement Chat. The model name lives in `kModel` in `hearth_posix.cpp`.

## Streaming and the quick tunnel

Hearth does not stream replies with Server-Sent Events. `POST /api/chat` returns one bounded JSON reply, and the page follows `/api/turn/<id>` by polling. That design works over a Cloudflare quick tunnel.

A quick tunnel address changes on every start. `data/public-address.txt` holds the current address and invite links stay host-free.

## Commons voice

Hearth uses the name `Hearth` in Basement Chat and posts through `/api/chat` on the local Basement Chat route. The keypair sits in `/srv/external-family-chat-sandbox/secret/` with the account file `commons-account.json`.

Buffy opens the account row and confirms the file. The start hook logs `commons-account-incomplete` and leaves the startup row out until then.

## Units and tunnel

`hearth-sandbox.service` runs the server as user `hearth`. `hearth-sandbox-tunnel.service` runs one cloudflared quick tunnel and writes the current address to `data/public-address.txt`.

Both units run active now for the live link. They stay disabled at boot until Wick or Ala starts them by hand.

## Build

`deploy/build-hearth.sh` runs one `g++` command with `-O2 -s -std=c++17 -Wall` and links OpenSSL and SQLite. The source stays a single translation unit, so the build needs no object cache.

## Fleex preparation

`deploy/install-fleex.sh` prepares `/srv/external-family-chat` with its user, folders, units and address file. A dry run prints every path and unit and changes nothing.

Apply re-execs through one marked sudo line that needs Ala's password. The script checks `secret/tokenrouter.key` only for presence and never creates it.

## Stop and restart

Stop both units to stop the sandbox. A restart keeps the port and data. A quick tunnel gets a new address on each start, and the address file updates at start.

## Boundary

The sandbox leaves `/srv/basement-chat` and its port, units and tunnel alone. The sandbox uses no sudo password and no paid service.
