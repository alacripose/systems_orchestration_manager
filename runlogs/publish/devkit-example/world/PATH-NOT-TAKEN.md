# the path not taken

This directory is a browser world: a Bun HTTP server, a hand-authored HTML page, a canvas app and a stylesheet.
It is kept because a probe is never deleted and because its own `evidence/` directory is a good measurement of
what was attempted.

**It is not the workspace the owner asked for.** The audit is at
`projects/cua_clientside_control/docs/WHY-NOT-FAMILY-BACKED.md`, and the four findings are:

1. **raw HTML**, which the family register forbids in terms: *"we will also no longer allow raw html ever again
   from windows or applications, using the families existing openlock shell panorama system alongside the
   popit-shell 9-slice ui framework."* The replacement is the openlock panorama system plus the popit-shell
   9-slice on gpui — both already present in this devkit as `src/contour.rs` and `src/surface.rs`.
2. **a second server beside the devkit's own surface.** `server.mjs` opens `Bun.serve` on 8787 while the devkit's
   `stream` subcommand opens the loopback surface. Two doors, and `family-devkits-do-not-drift` applies.
3. **the stream carries no frames.** Her own status block records `"frames":0`. The world renders over HTTP while
   the signed streaming surface sits connected and idle, which is the opposite of "powered by the cua control
   streaming".
4. **plaintext.** Her own evidence file opens by naming the `http://` and `ws://` surface as the thing that
   prompted the audit, then ships a loopback exception for it. The fixture: *"an unauthorized bare HTTP listener
   is `bare-http-surface`, not a result."* Naming a violation is not the same as not committing it.

## what the workspace should be

    the surface   orchestration-devkit's `stream`: 127.0.0.1, signed frames, signed deadlines
    the gate      runner::Runner: a read, a write and a command are acts, and need a ticket
    the UI        the popit-shell contour on gpui, from src/contour.rs and src/surface.rs
    the chat      a frame whose body is a message, so the transcript is signed and replayable
    the world     a panorama from the openlock system, not a canvas page

A chat bubble is a frame with a body. Two agents talking through signed frames means the conversation is
evidence — each message carries a BLAKE3 digest and two Ed25519 signatures, and a third party can verify who said
what. A browser page over HTTP cannot give that, which is why the register refuses it rather than disliking it.

Nothing here is deleted. This file exists so the next reader knows what it is before spending an hour in it.
