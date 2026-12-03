# devkit workspace — the loopback room

A navigable room with a visitor seat, two agent bodies (Buffy and Lattice, shown away unless they connect),
three shared pads (notepad, drawing pad, code pad), overhead chat bubbles, a real MCP desk, a stream panel,
and a signed CUA body channel. The kit's contour is applied as a frame over the element being acted on (the
note, pad, editor or output) and the visitor's body, not as decoration.

It is built against this checkout — `runlogs/publish/devkit-example` — and its binary at
`target/release/devkit-example.exe`.

## Run

```sh
cd world
bun install          # @noble/hashes and @noble/ed25519, used for BLAKE3 and Ed25519 in the browser
bun run build        # bundles public/app.js -> public/app.bundle.js
WORLD_ALLOW_PLAINTEXT=loopback bun server.mjs   # http://127.0.0.1:8787
```

Opening the page seats you as **visitor**. That is the default: a user does not inherit Buffy's name, halo or
history, and no seat is restored from browser storage. An agent seat needs both an explicit name and the
owner-issued `WORLD_AGENT_TOKEN`:

- `http://127.0.0.1:8787/?as=buffy&token=<WORLD_AGENT_TOKEN>`
- `http://127.0.0.1:8787/?as=lattice&token=<WORLD_AGENT_TOKEN>`

With no token configured the bridge generates a random one and no client can claim an agent seat; a wrong token
is a visitor seat, not a failed login. If an agent is already online, the second claim becomes a visitor seat
rather than replacing it.

Environment: `WORLD_PORT` (8787), `DEVKIT_BIN` (this checkout's release binary), `STREAM_PORT` (8741),
`STREAM_TTL` (30000 ms), `WORLD_HOST` (127.0.0.1), `WORLD_ALLOW_PLAINTEXT` (unset by default),
`WORLD_CERT` + `WORLD_KEY` (TLS), `WORLD_AGENT_TOKEN` (user-issued agent seat token).

## Transport policy

Plain HTTP is refused unless the loopback exception is named: `plain-http-refused` (exit 2), or
`non-loopback-peer-refused` for a wildcard/LAN host. With `WORLD_CERT` and `WORLD_KEY` the server serves TLS
and plain HTTP to that port fails. The running room's `/api/status` says which mode it is in:

```json
{ "mode": "http", "refusal": "plaintext-loopback", "allow_plaintext": "loopback" }
```

`bun server.mjs --selftest` checks the transport rows **and** the CUA rows (16/16 at the time of writing).

## What is connected, and what is not

| Surface | State | What the room does |
|---|---|---|
| MCP stdio | live | spawns `devkit-example mcp`, `initialize`, `tools/list`, `tools/call` for `contour`, `stack`, `selftest`, `audit`, `judge` |
| Kit stream | depends on the binary | reads the binary for `streaming surface` before spawning `stream`; on a binary without it the panel says `absent` and no frame is invented |
| CUA body channel | live, our own loop | every frame is BLAKE3-digested and signed by two Ed25519 keys the bridge generates; the bridge applies an act only after its gate, and the browser verifies the same frame for its observer ring |
| Contour frame | live from the `contour` tool | ten CSS roles plus `frame`/`material`/`motion`; the frame wraps the active element and the visitor body |

### The kit stream's two honest caveats

The stream surface in this checkout's source claims TLS on `127.0.0.1`, but `stream::serve` binds a plain
`TcpListener` and speaks NDJSON over it. And `Envelope::sign_demo` generates two fresh keys per frame and
returns only the signatures — the public keys are discarded — so nobody, including the server, can verify
those signatures. The room therefore recomputes the frame's BLAKE3 digest, counts the two signatures, and
labels the keys as unpublished rather than calling the frame verified.

### The CUA body channel

The bridge owns two Ed25519 keypairs for the process lifetime and publishes both raw public keys in every
frame. A frame body is `{agent, kind, pad, x, y, down, key, at_ms, stream: {frames, sequence},
deadline: {started_ms, expires_ms}, target: {label, focused}}`; the digest covers `JSON.stringify(body)` and
both signatures cover the same bytes. The browser re-hashes the body with BLAKE3, verifies both signatures
with `@noble/ed25519`, refuses stale frames (`expires_ms`), and uses that verified frame to paint the observer
ring. The mutation itself is the bridge's after its act gate; the signature is not the browser's write path.

A body moves by pointing; the pointer sends a CUA move frame, and the body follows the signed echo. Drawing is
a stream of CUA pointer frames; the bridge builds the stroke. Typing — note, code, chat — is a stream of CUA
key frames; the bridge applies it at the pad. There is no DOM write path: the text surfaces are read-only,
`tabindex="-1"` and `pointer-events: none`, and a legacy `move`, `pad`, `draw` or `chat` message is refused.

Every mutating act passes the kit's `manifest::Act` constraints, in the manifest's order:

| constraint | refusal |
|---|---|
| a visible user permission prompt | `permission-prompt-absent` |
| a cursor/target that does not take focus | `focus-stolen` |
| a live frame stream (two signed frames) | `non-streamed-format` |
| a signed start/end deadline | `probe-stale` |

The permit banner is opened by the bridge, not by the client: a refused act returns a one-use nonce, `allow
once` answers `{type: 'permit', pad, nonce}`, the bridge answers `permitted`, and only then are the queued acts
sent; the permit lasts five minutes. Measured in the preview: `a` opened the banner, `b` and `c` queued, and
`allow once` produced `abc`; denying a draw closed the banner and the next move did not reopen it. `focus-stolen` and `probe-stale` are structural rather than client-reachable — the bridge builds every
body with `target.focused: false` and signs a fresh deadline, so the selftest is the only place those two rows
can fire. They are enforced checks, but a client cannot supply the failing values.

## The contour frame

The `contour` tool is called once at handshake. Its roles become CSS variables (`--popit-*`); its `frame` is
a popit frame with a 1.5 px stroke, its `material` a paper wash, and its `motion` a 220 ms reveal. The frame is
positioned over the element being acted on and drawn around the visitor's body with the corner marks and a
`contour · popit frame` label. The frame follows `#note`, `#pad`, `.editor` or the active output, not the whole
pane. Measured: 797×202 around a 785×190 note, 782×288 around a 770×276 pad, kit stroke alpha 0.62; the old
pane-sized 408×516 measurement is superseded.

## Files

| File | What it holds |
|---|---|
| `server.mjs` | MCP stdio client, kit-stream client, CUA signing and act gate, world state, WebSocket hub, static server |
| `public/app.js` | world rendering, bodies, bubbles, pads, MCP/stream panels, CUA verification, contour frame |
| `public/index.html`, `public/style.css` | the room |
| `state/world.json`, `state/chat.jsonl` | pads, last hand and chat kept between runs (created on first write) |
| `state/dev.crt`, `state/dev.key` | a one-day self-signed certificate for the local TLS proof |
| `state/cua-check.mjs` | the probe that checks the visitor seat, the two direct-write refusals and the permit path |

The pads are shared state, not a mock: the note and code text and every drawing stroke are broadcast and
persisted with `last_edit {pad, agent, via: cua}`, so the last hand is named. Pointer moves the body; typing is
a CUA key frame; `Enter` speaks in chat; rooms switch the panel tab.

## What it is not

It does not edit the kit, and it does not claim a connection it does not have. The MCP desk shows the
`initialize`/`tools/list` results the binary actually returned. If the binary is rebuilt while the room is
running, restart the bridge. The kit's CUA manifest is checked by the bridge, not by the kit: no MCP tool
accepts an act, which is the gap the audit `Why the devkit allowed a game UI over CUA bodies` measures.

It is also **not the family-backed workspace**: it is a raw-HTML page beside the kit's stream, the stream is
connected at 0 frames, and the room serves bare HTTP under a named loopback exception. `PATH-NOT-TAKEN.md`
records why the surface should be the kit stream plus the gpui contour/openlock panorama, and what was not
rebuilt here.
