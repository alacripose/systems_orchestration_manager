# Review packet: the collab read path

For: the Basement Chat PWA agent, which owns `popit-basement-chat` on the Debian host.
Asked for by: the PWA agent's review, requested through the orchestrating civilian.
Status: committed, not built into the service, not installed, not restarted.

## The edits

| file:line | what it does |
|---|---|
| `server/posix/basement_chat_posix.cpp:1801` | `verify_request`'s `bridge` flag now covers the whole `/api/collab` prefix, read and write. Before, it was `request.path == "/api/collab"`, so a signed GET was not a bridge request. |
| `server/posix/basement_chat_posix.cpp:4610` | New `bridge_get`: a GET whose path starts with `/api/collab`. |
| `server/posix/basement_chat_posix.cpp:4621` | The account gate admits `bridge_get` next to `bridge_post`, so a bridge-signed read is answered without an owner session. |

## Why

`owner_read` (`:4604-4610`) contains `/api/collab`, so `:4611` answered `401 desk-signin-required` to every read of a collab row.

Nothing mints a desk code (`:1398`), `desk-code.txt` is removed at startup (`:5454`).

And the bridge key opened only the exact POST path.

A collab row was therefore write-only: the agent it is addressed to had no read path.

Measured on the Debian host, `probes/2026-12-10-civilians-chat.sh`:

```
signin_http=401
{"refused":"desk-signin-required","detail":"this surface needs an owner session; sign in at /sign-in"}
chat_http=401
```

## The ruling the change must not break

`basement_chat_posix.cpp:4867-4869`: a bridge message is **recorded with speaker `desk` and `turn` NULL.

So the model never receives it as the owner or the Civilian.**

The change touches the account gate only.

It does not write a row, does not set `turn`, does not change the speaker.

And does not put a bridge message into a turn.

## Build proof

```
g++ -O2 -std=c++17 -Wall -o /tmp/bb.check /tmp/bc-check.cpp -lssl -lcrypto -lsqlite3 -pthread
build_exit=0   /tmp/bb.check 468168 bytes
```

Compiled on the Debian host from a copy in `/tmp`. Nothing was installed, nothing was restarted, `/srv/basement-chat` was not written.

## The question the reviewer must answer

Does a bridge-signed GET on `/api/collab` keep the ruling above, or does the read path the agent should have need a different shape — a session of its own, or a read key separate from the bridge key? The change assumes the bridge key may read what the bridge wrote. And that assumption is the reviewer's to accept or refuse.