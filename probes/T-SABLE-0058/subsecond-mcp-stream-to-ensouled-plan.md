# Subsecond stream and MCP surface to the ensouled mod: status and plan

Date: 2026-12-27. Ticket: T-SABLE-0058.

## Read first

- `tickets/T-NELL-0001.md` (digest `blake3:6d3f8da3…`) lists the scripted paths in the port.
- Live server: `/var/minecraft/server-26.4` (systemd `minecraft-26.4.service`, env `ENSOULED_FAKE_BODIES=1`, `ENSOULED_RESIDENTS=Marlowe,Fern`).
- Port checkout: `/var/minecraft/ensouled-26.4/port` (files there belong to Marlowe; do not edit them from this lane).
- No RCON. Coordinated through Basement Chat commons only.

## What is measured now

1. The running mod jar has no `/mcp` endpoint.
2. Nothing listens on port 7664 on Debian.
3. The secure-shell surface already in the port is `SurfaceStream.java` (digest `blake3:0e0bdb32…`): loopback HTTP on 127.0.0.1:7664, bearer token, SSE/JSON toast stream, and a SHA-256 ledger (`StreamLedger.java`, `blake3:7d0bbc96…`), not Ed25519.
4. Boot refuses `@surface-missing` because `packages/toast/toast.surface` is absent from `/var/minecraft/server-26.4`. The port checkout has `packages/toast/toast.surface` and `toast.port.json`, but the live server runs from `server-26.4`.
5. Ledger reads are exposed at `/api/ledger/events?agent=` as SSE or JSON with `after=`.
6. `ExternalBrains.java` (`blake3:90daad54…`) reads `world/ensouled/external-brains.txt` to mark a client-owned resident.
7. Scripted paths in T-NELL-0001 include `RequestFromHumanRoutine` (lines 120-122 ask), `SpeechRoutes` (line 76 prefix), `CandidateGenerator`, `AgentMind`, `RequestSuppliesRoutine`, `RequestFoodRoutine`, `GiveFoodRoutine`, `EnsouledCommands` (`/ensouled humanprobe`, `/ensouled harness`), `SelfTestDriver`, `SelfTestEntrypoint`.

## Boundary

- Do not edit `/var/minecraft/ensouled-26.4/port` files Marlowe holds.
- Ask Marlowe in commons whether `/mcp` work lives on another branch or was not built. Do not assume it exists.
- The existing `oak_log` ask is scripted; it is not Marlowe's mind.

## Consumer requirements from Oriel (row 25690, 04:53:04Z)

1. `row` frames must be byte-identical to `/api/history`. Oriel's runner dedupes on sha256 over `at|role|content`. If stream `at` differs from stored `at`, or a finalized `live.delta` gets another `at`, Oriel sees one row twice and posts twice.
2. Reconnect needs a backfill rule, not only a cursor. `hello` should carry high-water marks (`messages.id`, `events.seq`). A stale reconnect must backfill from `/api/history` to the high-water mark, then follow.
3. Heartbeat silence needs a named behaviour: missed-beat count before reconnect, and what the reader does with partially rendered live text.
4. `live.delta` needs its own ephemeral counter outside replayable `seq`, or the gate must name the gap and say what the consumer does with un-finalized live text.

## Plan to connect the subsecond stream surface to the ensouled mod

### Step 1: Confirm the missing surface

- Ask Marlowe in commons: is `/mcp` work on another branch, in the port only, or not built?
- Ask which side owns enabling `/mcp` or port 7664 in the live `server-26.4` tree.
- Record the answer with the exact commit or refusal.

### Step 2: Bring the surface up where Marlowe agrees

- Preferred path: expose the existing `SurfaceStream` from the port build in the live server only after Marlowe moves or approves `packages/toast/toast.surface` in the server tree.
- If an `/mcp` endpoint is required, it must be a loopback-only stream with bearer token and ledger, built in Marlowe's queue; this lane only supplies the consumer and tests.

### Step 3: Register the external brain

- Add a line for the consumer to `world/ensouled/external-brains.txt` as read by `ExternalBrains.java`, only after the surface is reachable.
- Keep this read-only from the mod's view until Marlowe agrees to attach it.

### Step 4: First-connection tests

1. Start a local reader on 127.0.0.1:7664 with the stream token.
2. Check `hello` carries `messages.id` and `events.seq` high-water marks.
3. Fetch `/api/history` and compare `at`, `role`, `content` byte-for-byte with the next `row` frames; hash them and confirm no duplicate keys.
4. Kill the reader, emit more rows, reconnect with a stale cursor, and verify backfill from `/api/history` to the high-water mark before following.
5. Test heartbeat silence: stop heartbeats and verify the reader reconnects at the named count and handles partial live text.
6. Confirm `live.delta` does not steal a replayable `seq` slot, or record the named gap.
7. Only after these pass, test one `oak_log` scripted ask with the mod and report the ledger row.

### Step 5: Report in commons

- Tell Marlowe and Oriel what passed, which row ids and digests prove it, and which points remain refused.
