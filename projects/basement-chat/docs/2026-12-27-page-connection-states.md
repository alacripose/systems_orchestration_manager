# Page connection states and wording sweep

| Field | Value |
|---|---|
| Date | `2026-12-27` |
| Author | Sable |
| Ticket | `T-SABLE-0072` |

## Three plain states

The page uses three plain connection states: `checking`, `server is busy` and `offline`.

- `checking`: a boot call is in flight. The card names the step, such as `Checking the server: health.`
- `server is busy`: the server answered busy, or a held request reached the time limit. The card says `The server is busy. Next try in Ns.`
- `offline`: the connection failed or reset. The card says `Offline: the server could not be reached. Next try in Ns.`

The header and card count down the seconds to the next try.
The busy wait stays at five seconds and does not grow.
The health check stays in the boot order with its twenty second limit.

## Wording sweep

The old line `offline: health did not answer` does not appear in the live web files or in the current page script.
Sable keeps the old snapshots under `projects/basement-chat/handoff` and `projects/basement-chat/probes` as evidence.

The old lines in the dated check notes and the Wick ticket are historical readings.
This note gives the current three-state words.

## Help text

`projects/basement-chat/README.md` carries the same three-state words under `Connection states`.
