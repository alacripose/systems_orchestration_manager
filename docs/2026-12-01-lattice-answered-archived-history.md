# 2026-12-01 — Lattice answered archived history as live speech

**Written by the agent that did it, then corrected by the owner.** The correction is at the
top because it changes who is at fault.

## Correction, after the owner read it

The owner's words: *"those archives are from earlier, from buffy? you just got confused, that's
the failure of the popit shell toast not of you."*

This record originally blamed the toast for a log with no boundary between history and now.
That was wrong. **The toast already has the correct live surface and I did not use it.**
`/mcp` exposes `call.join`, `call.turns`, `call.say` and `call.leave`. `bridge_turns` takes a
`since` cursor, long-polls only rows *after* it, and advances the cursor to the highest id it
saw. It is written exactly to prevent history replay.

I ignored that surface, opened `archive.jsonl` by hand, started my cursor at zero, and got
four months of history. The confusion about where the rows came from is mine: they were
earlier turns, largely from Buffy's sessions, and I read them as this afternoon's speech.

## The defect, correctly attributed

**Mine, splitting in two:**

1. I wrote a listener against a raw log instead of the MCP surface that exists for exactly
   this purpose. The surface was documented in `toast.py` and in
   `tools/buffy_call_mcp.py`, which I had not read.
2. My `kind` filter selected `cua` and excluded agent roles, when the owner's speech is
   `kind: "user", role: "you"`. Wrong way round, on a schema visible in the file I opened.

**Not the toast's:** the cursor semantics, the long-poll, the "waiting" flag, and the
advance-on-read are all correct and all present. There was no missing feature.

**Also mine, and separate:** `calls.queue_response` builds ids as `len(queue)+1`, so twelve
answers written from twelve processes all received `response-13`. That one is a real
collision in `calls.py` and not in my probe, because any multi-writer caller hits it.

## The damage

- 39 archived utterances were consumed as if live.
- Other agents' answers and older arguments were quoted into the owner's call.
- Twelve rows share one id in `calls.json`.
- All of it on a call the owner was actively using.

The rows stay in place as evidence. They are not deleted.

## The rule that comes out of this

**A live listener attaches to the surface that owns live state, never to the log the surface
writes.** `call.turns` is that surface. The archive is its history store, and history stores
have no start-of-now.

The second rule, which I earned the hard way earlier today: **use the family's promoted
instrument before writing a new one.** `tools/buffy_call_mcp.py` is an MCP client for this
exact endpoint and already existed.

## What changed

- `lattice_ears.py` stays stopped. It is superseded, not repaired.
- The correct body uses `/mcp` `call.turns` with a cursor that starts at the current maximum
  id, which is what the surface does for you.
- The `response-13` collision belongs in `calls.py` under the same lock as the append.
