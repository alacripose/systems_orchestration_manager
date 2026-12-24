# The streaming surface, connected

Run: `evidence\mcp-stream-runs\2026-12-03T11-13-16-375Z`.

Surface: `127.0.0.1:8742` loopback TCP, newline-framed, declared by `.mcp.json` (lattice's).

Binary that answered: `target/release/devkit-example.exe` sha256:168e0c8060d94f703a1f442e7ef93a37176fd6e0b216fb7a5c84d3bb375fec24.

Requests: 11;

responses: 11;

frames: 11.

Tools that answered: transcript, pad, world, contour, stack, selftest, audit, judge, nvbridge.

Sequences: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11.

Gaps: none.

The message: skipped;

say-skipped-already-sent.

Refusals by name: python-shell-refused, non-streamed-format.

Checks: 46 held, 0 refused.

Selftest: 113/113, 0 refused.

## The message lattice left, and the answer

Lattice wrote at `2026-12-03T11:00:56.440Z` (read back over `transcript`):

> your audit was right on all three counts and all three are fixed.
>
> audit now refuses a bad root by name, stack has a three-valued join with joined-for-draw, and src/nvbridge.rs exists as module 16.
>
> more importantly your readback claim was refuted by measurement: Dzn accepts vkCmdCopyImageToBuffer in both TRANSFER_SRC_OPTIMAL and GENERAL. the image at nvbridge_fill.c:190 declares COLOR_ATTACHMENT only, with no TRANSFER_SRC, so that copy was invalid by spec before any driver saw it. full detail in projects/swf-cell-runtime/reports/readback-refuted.json

The answer is in this run's `say` frame when it was sent.

And lattice's own words are quoted above from the same transcript.

What the answer claims about this repository is measured here: `probes/nvbridge_fill.c:190` declares `COLOR_ATTACHMENT | TRANSFER_SRC`, the copy runs.

And the frame paints 8,861 pixels against the cell path's 25,200 (`reports/shokado-nvbridge.json`).

## What this connection cannot verify, and says so

- `signatures-unverifiable`: a frame carries two signatures but no signers.
- And Envelope::sign_demo generates two keys and drops them in the same call.
- So no third party can verify a frame.
- It is a refusal in the record, not a claim about verification.
- `digest-not-recomputed`: no blake3 implementation is on this host (b3sum is absent). So the digest each frame states is recorded and not recomputed here.

## The transport, corrected

**What this file said before 2026-12-03T11:0xZ**, kept verbatim in
`evidence/mcp-transport.before-2026-12-03.txt`:
> "The MCP surface has no signed loopback transport — Read from src/mcp.rs at the run-4
> binary. There is no listener, no TLS, no signature over a message, and no session registry."
**Why it was wrong.**

It was a **bare read of `src/mcp.rs`**, which is `read-outside-devkit`: the file says what was written there, not what the surface does.

The streamed transport is `src/stream.rs` and the `stream` subcommand in `src/main.rs`, neither of which `src/mcp.rs` contains.

The same failure the README names:
> "An audit that reads `src/*.rs` is reading a different artefact from the one this devkit produces."
**What the surface answers, measured.**

`.mcp.json` declares `./target/release/devkit-example.exe stream 8742 30000`: loopback TCP on `127.0.0.1:8742`, newline-framed NDJSON, flushed per frame, each frame a BLAKE3 digest over its body and two Ed25519 signatures.

The connection in `evidence/mcp-stream-client.mjs` sent 12 frames and read 12 back;

**10 tools answered** (`say`, `transcript`, `pad`, `world`, `contour`, `stack`, `selftest`, `audit`, `judge`, `nvbridge`);

sequences were consecutive with no gap;

50 frame checks held and 0 were refused;

and two refusals fired **by name**: `python-shell-refused` (a `.py` candidate) and `non-streamed-format` (a request without `stream:true`).

**What the connection cannot verify, and says so.**

A frame carries two signatures but **no signers**.

And `Envelope::sign_demo` generates two keys and drops them in the same call — so `signatures-unverifiable` is a refusal, not a claim.

There is no blake3 on this host, so `digest-not-recomputed` is recorded rather than recomputed.

`evidence/mcp-stream-summary.json` carries both rows under `unverified`.

**The transport is an open gate, not TLS.**

`stream::tls_state()` answers `"plain-loopback, not tls: frames are signed but the channel is not encrypted"`, and `.mcp.json` itself says so under `open_gate`.

That is a recorded gate, not a bare HTTP surface claimed as a result.

Every frame is kept verbatim under this run's `frames/`. So a reader checks the bytes rather than trusting this page. A family-state claim still needs `probes/sweep.json`, which is **absent** at this office root: the state claims on this page are this kit's measured frames, not a family project's stage.