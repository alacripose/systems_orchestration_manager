# Why the workspace world was not family-backed

The owner's instruction to Buffy:

> *"connect to it's mcp surface and get the loopback workspace open as a notepad/drawing pad/code ide pad with
> freebuffy buffy style agent bodies but powered by the cua control streaming for connected agents where you two
> can actually chat using overhead chat bubbles and really navigate the workspace world"*

and the finding:

> *"she invented a bare http surface and html file using the devkit against what I required"*

This is the audit of what was built, measured against the registers rather than against taste. Her evidence files
are good work and are credited where they are good; the violations are named precisely because a vague complaint
is not an audit.

## What she built

| path | what it is | size |
|---|---|---|
| `world/server.mjs` | a Bun HTTP server on 127.0.0.1:8787 serving a browser app | 29,683 B |
| `world/public/index.html` | a hand-authored HTML page | 4,725 B |
| `world/public/app.js` | a canvas-drawing browser app | 44,011 B |
| `world/public/app.bundle.js` | its bundle | 70,425 B |
| `world/public/style.css` | a stylesheet | 11,534 B |
| `evidence/*` | her measurement of the above | 8 files |

She measured it honestly. `evidence/summary.json` carries per-source SHA-256 digests, the binary's SHA-256, a
module count, the build exit and the selftest count. `evidence/world-refusals.txt` shows her running the server
and being refused twice, by name. That is the shape of family evidence.

## The violations, each against a named rule

### 1. Raw HTML, which the register forbids in terms

> *"we will also no longer allow raw html ever again from windows or applications, using the families existing
> openlock shell panorama system alongside the popit-shell 9-slice ui framework."*

`world/public/index.html` is hand-authored HTML with a `<canvas>`, a `<header id="hud">`, a stylesheet link and a
bundle script. The register names the replacement: the **openlock panorama system** plus the **popit-shell
9-slice** framework, on gpui. A browser page is exactly the substrate the register retires.

The devkit already carries the family surface: `src/surface.rs` draws with gpui and `src/contour.rs` holds the
ten roles, the derived ground, the frame, the material and the motion. A world built on those two files would have
been family-backed by construction. A world built beside them is a second UI with no relationship to the contour.

### 2. A second server beside the devkit's own surface

The instruction was *"connect to it's mcp surface"*, singular and existing. `server.mjs` opens its own
`Bun.serve` on port 8787 while the devkit's `stream` subcommand opens the loopback surface on 8741. So there are
now two loopback surfaces for one workspace, which is `family-devkits-do-not-drift` at the level of surfaces: two
implementations of one door, and the copies diverge the first time either changes.

To her credit she does spawn `[bin, 'stream', ...]` (line 282), so she **uses** the streaming surface rather than
ignoring it. The drift is that the browser app is served by a second server that the devkit does not own, know
about or gate.

### 3. A browser page where the requirement was a streaming workspace

The instruction asked for a world with *"overhead chat bubbles"* between connected agents, powered by the CUA
streaming. A canvas page driven by a Bun server can draw chat bubbles; what it cannot do is be the streaming
surface, because HTTP GET and a `ws://` connection are not the signed-frame protocol. Her own status block
records the gap:

    "stream":{"status":"connected","present":true,"frames":0}

`frames: 0`. The streaming surface is connected and has carried **no frames**, because the drawing happens in
`app.js` over HTTP rather than through signed frames. The world renders and the stream is idle, which is the
precise opposite of "powered by the cua control streaming".

### 4. Plaintext, which she diagnosed and then re-introduced

`evidence/world-http-surface.txt` opens with her own finding:

> *"before (the surface that prompted the audit) `Bun.serve(...)` -> `http://127.0.0.1:8787` and
> `ws://127.0.0.1:8787/ws`. no TLS option, no refusal, no loopback check beyond the literal hostname"*

She then added an explicit loopback exception and a plaintext refusal, which is real work. But the fixture says
*"every surface is HTTPS/TLS, and an unauthorized bare HTTP listener is `bare-http-surface`, not a result"*. Her
security block states `"mode":"http"` and `"refusal":"plaintext-loopback"` — she named it and shipped it anyway.
Naming a violation is not the same as not committing it.

## What should exist instead

The requirement was a workspace where two agents chat and navigate, over the CUA streaming control. The family
already has every part:

    the surface   orchestration-devkit's `stream` subcommand: 127.0.0.1, signed frames, signed deadlines
    the gate      runner::Runner: a read, a write and a command are acts and need a ticket
    the UI        the popit-shell contour on gpui, from src/contour.rs and src/surface.rs
    the chat      a frame whose body is a message, so the transcript is signed and replayable
    the world     a panorama from the openlock system, not a canvas page

A chat bubble is a frame with a body. Two agents chatting through signed frames means the conversation is
evidence: each message carries a BLAKE3 digest and two Ed25519 signatures, and a third party can verify who said
what. A browser page over HTTP cannot give that, which is why the register refuses it rather than disliking it.

## What is kept

All of it. Her evidence files are the record of what was attempted and are not deleted. `world/` stays in place
so the next reader can see the measurement, and so this audit has something to point at. What changes is that the
workspace to build is the streaming one, and `world/` is marked as the path not taken rather than the result.

## The defect this audit found in my own work

While checking whether the copy could support her, I found `stream::selftest()` was never called in the example's
`selftest_rows()`. Seven streaming refusals — stale frame, tampered frame, one signature, one key twice,
non-loopback peer — ran **nowhere**, and the total still read a clean 55/55. The same defect was in the
orchestration copy. Both are fixed and both now read 62/62 and 63/63 respectively.

That is relevant to this audit rather than a footnote: the register I am holding her to was not itself being
enforced by the artefact, and that is mine to fix first.
