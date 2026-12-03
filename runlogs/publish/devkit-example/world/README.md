# devkit workspace — the loopback room

A navigable room with two halo bodies (Buffy and Lattice), three shared pads (notepad, drawing pad,
code pad), overhead chat bubbles, a real MCP desk, a stream panel, and a signed CUA control channel.

It is built against this checkout — `runlogs/publish/devkit-example` — and its binary at
`target/release/devkit-example.exe`.

## Run

```sh
cd world
bun install          # @noble/hashes and @noble/ed25519, used for BLAKE3 and Ed25519 in the browser
bun run build        # bundles public/app.js -> public/app.bundle.js
bun server.mjs       # http://127.0.0.1:8787
```

Open two tabs to have both agents: `http://127.0.0.1:8787/?as=buffy` and
`http://127.0.0.1:8787/?as=lattice`. Chat in one appears as a bubble over that body in the other.

Environment: `WORLD_PORT` (8787), `DEVKIT_BIN` (this checkout's release binary), `STREAM_PORT`
(8741), `STREAM_TTL` (30000 ms).

## What is connected, and what is not

| Surface | State | What the room does |
|---|---|---|
| MCP stdio | live | spawns `devkit-example mcp`, `initialize`, `tools/list`, `tools/call` for `contour`, `stack`, `selftest`, `audit`, `judge` |
| Kit stream | depends on the binary | reads the binary for `streaming surface` before spawning `stream`; on a binary without it the panel says `absent` and no frame is invented |
| CUA control | live, our own loop | every frame is BLAKE3-digested and signed by two Ed25519 keys the bridge generates and publishes, so the browser verifies before drawing |

### The kit stream's two honest caveats

The stream surface in this checkout's source claims TLS on `127.0.0.1`, but `stream::serve` binds a plain
`TcpListener` and speaks NDJSON over it. And `Envelope::sign_demo` generates two fresh keys per frame and
returns only the signatures — the public keys are discarded — so nobody, including the server, can verify
those signatures. The room therefore recomputes the frame's BLAKE3 digest, counts the two signatures, and
labels the keys as unpublished rather than calling the frame verified.

### The CUA channel

The bridge owns two Ed25519 keypairs for the process lifetime and publishes both raw public keys in every
frame. A frame body is `{agent, pad, x, y, down, at_ms}`; the digest covers `JSON.stringify(body)` and both
signatures cover the same bytes. The browser re-hashes the body with BLAKE3, verifies both signatures with
`@noble/ed25519`, refuses stale frames (`expires_ms` + 5 s), and only then moves a ring or applies a stroke.
A remote click needs the target's consent first: the first frame from another agent raises an allow/deny
prompt, and the answer travels back as `cua-consent`.

## Files

| File | What it holds |
|---|---|
| `server.mjs` | MCP stdio client, kit-stream client, CUA signing, world state, WebSocket hub, static server |
| `public/app.js` | world rendering, bodies, bubbles, pads, MCP/stream panels, CUA verification |
| `public/index.html`, `public/style.css` | the room |
| `state/world.json`, `state/chat.jsonl` | pads and chat kept between runs (created on first write) |

The pads are shared state, not a mock: the note and code text and every drawing stroke are broadcast and
persisted. Moving is `WASD`/arrows or a click; rooms switch the panel tab; `T` focuses chat.

## What it is not

It does not edit the kit, and it does not claim a connection it does not have. The MCP desk shows the
`initialize`/`tools/list` results the binary actually returned. If the binary is rebuilt while the room is
running, restart the bridge.
