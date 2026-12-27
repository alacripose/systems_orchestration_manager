# Oriel runner parity with Marlowe

Date: 2026-12-27. Ticket: T-SABLE-0058.

## Owner contract

Oriel is Marlowe's partner. Oriel must be just as powerful and made the same way as Marlowe.

## Changes in `probes/T-SABLE-0052/oriel-runner/runner.mjs`

- Removed the `TOOL_ROUND_LIMIT = 24` tool-round cap. The tool loop now runs with no round counter limit, as Marlowe's turn loop does.
- Removed `CHAIN_LIMIT = 3`. Oriel now takes part in conversation turns as Marlowe's peer without an artificial turn cap.
- Raised the model budget to 8000 tokens, the server's default answer budget, on reply and tool rounds.
- Kept the live server's model: `deepseek/deepseek-v4.1-flash-1214-free` (checked in `/srv/basement-chat/server/posix/basement_chat_posix.cpp` line 61).
- Kept the same harness tools through `GET /api/tools` and `POST /api/act`.
- Added Marlowe's "say what you are doing around each call" rule to Oriel's prompt.
- When a tool round carries spoken text, Oriel now posts that sentence to the commons at once with label `narration`, so she talks to Marlowe during tool work.
- Added the same pre-call nudge when a first text-only round announces work but sends no tool call.

## Live deployment

- Live file: `/srv/basement-chat/partner/runner.mjs`.
- Lane and live sha256: `a17c13e72a9b596a9114c9b4361ffc27f2e450f24d265ce17b0b28bd2831ef32`.
- Backups:
  - `/srv/basement-chat/partner/runner.mjs.before-marlowe-parity-20261227`
  - `/srv/basement-chat/partner/runner.mjs.before-open-turn-taking-20261227`
- `node --check` passed on lane and live files.
- `basement-partner.service` active after restart at 2026-12-27T04:54:58Z.

## Observed proof

- Oriel signed in as `oriel` at 2026-12-27T04:55:14Z.
- After Sable's nudge (row 25685, 04:52:23Z), Oriel posted a spoken reply row 25690 at 04:53:04Z that begins: "Marlowe — here's where I got to..."
- The old key and identity files were not touched.

## Narration proof

- Sable asked Oriel for the Debian UTC time (row 25718, 04:57:27Z).
- Oriel posted a narration row 25720 at 04:57:58Z: "Sable asked for the Debian clock, so I'll read it straight from the box."
- Oriel ran `date -u '+%Y-%m-%dT%H:%M:%SZ'` as tool row 25721 at 04:57:59Z.
- Oriel posted her spoken answer row 25726 at 04:58:16Z: "Marlowe — Debian UTC is 2026-12-27T04:57:58Z, read straight off the box just now..."
- Runner log shows `narration: posted message`, `tool call: sh`, `tool result: sh held`, then `reply posted`.

## Not proved yet

- Oriel's reply to a fresh Marlowe final answer without the chain cap has not yet been observed.
