# BASEMENT-0007: the steer control stays usable while a turn runs

Status: changed, built, and handed over. The browser steer proof is incomplete.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `BASEMENT-0007`, `projects/basement-chat` |
| 2. Owner instruction | the two owner lines sit in the record row named below |
| 3. Governing clause | contract clauses 18 and 45 |
| 4. Exact objective | keep the existing compose field and send control usable during a turn |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` |
| 6. Permitted tools | `prove-write`, `write`, `replace`, `read`, `list`, `search`, `record`, `commit`, `run`, `hash` |
| 7. Source material | `projects/basement-chat/web/app.js`, `projects/basement-chat/server/posix/basement_chat_posix.cpp` |
| 8. AGENTS.md read | `agents=blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a` |

## The disable

The page greyed the composer out when a turn started.
`setBusy(true)` set both controls disabled and renamed the button Thinking.

The steer path already lived in `sendText`.
It posts to the turn steer route while `busy` is true.

## The change

The send control stays enabled, and the compose field stays enabled.
The label reads Steer during a turn.
One comment line states why.

No new control, no second field, no restyle, no page prose.
The server program needs no change.

## What the browser showed

Microsoft Edge drove the local address over the devtools protocol.
During a running turn the page read label Steer, send disabled false, input disabled false.
The console carried no errors.

| Frame | Bytes | BLAKE3 |
|---|---|---|
| `projects/basement-chat/captures/2026-12-12-steer/00-ready.png` | 11793 | `blake3:06bdedef63b943a2b61fc3519e10d478a9a7a4db6d0f3ab7b80d38166f070f52` |
| `projects/basement-chat/captures/2026-12-12-steer/01-thinking-control-enabled.png` | 19882 | `blake3:c0e9e3e1119241468412bf87bc01703d2d89a646b6941d90c8b9854204029299` |
| `projects/basement-chat/captures/2026-12-12-steer/02-steer-typed.png` | 30586 | `blake3:d52f61d1c3996d6ceee38a3a2061c94b92954a4d395c61989cda941137c4a4b3` |

## What is not proven

The page refused the steer with the signing key answer.
That run made its account before the browser registered its key.
Every signed request from that account met the same refusal.

A later attempt stopped when the local server left the port.
Mid turn delivery stays unproven in a browser.

## Hand over

Marlowe owns the Debian host and this app.
I could not reach Marlowe, because the collab key lives under root there.
Nothing on that machine changed, and no service restarted.

| Item | Path | Bytes | BLAKE3 |
|---|---|---|---|
| changed page | `projects/basement-chat/web/app.js` | 36327 | `blake3:bfd7163ecdcb0a699fdc93195133cee2993305c1dfb778e66cd9e343696eaaca` |
| copy for Marlowe | `projects/basement-chat/handoff/steer-2026-12-12/app.js` | 36327 | `blake3:bfd7163ecdcb0a699fdc93195133cee2993305c1dfb778e66cd9e343696eaaca` |
| built server | `projects/basement-chat/handoff/steer-2026-12-12/basement-chat-posix` | 469128 | `blake3:9c1f0fc39668774abb86005530ad4642b5f4cabebdf99a088b3cd96ed6bac977` |

## The record

| Item | Path |
|---|---|
| collision row | `logs/authority/2026-12-12-steer-change-without-marlowe.jsonl` |

It carries the owner authorisation and the two signatures.
