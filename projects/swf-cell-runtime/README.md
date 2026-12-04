# swf-cell-runtime

A renderer for `SWF` files, written to the orchestration devkit's shape, **rendering through
Shokado's SPIR-V on the devkit's `nvbridge` path**, with the cell rasterizer as the path that
displays the frame. Playability first: a file opens, its display list stages, a rasterizer paints,
and a PNG a person can look at lands on disk.

Ruffle is the example. Its three parts are here at the size of one session's work: an `swf` reader, a
`display` list, and a render backend — with the backend split into the cell rasterizer that always
paints and the GPU path that Shokado compiles and `nvbridge` draws. Nothing is borrowed from
Ruffle's source; the pixel path is Ruffle's shape written here in Rust.

**Zero dependencies.** SHA-256, zlib/DEFLATE, JSON and PNG are all in-crate, so a build either
builds or it does not, and a fetch that cannot reach the network is not a finding about this
renderer.

## Run it

```sh
cargo run -- selftest                 # 30 rows, exit 2 on any refusal
cargo test                            # the raster, tessellation and pipeline tests
cargo run --quiet --bin swf-play-receipt   # reports/play-receipt.json + reports/frames/fws/*.png
```

The GPU path is two steps, because the measured driver is a Linux ICD:

```sh
cargo run --quiet --bin swf-play-gpu   # checks the modules, writes reports/triangles.bin
wsl -d Debian -- ~/swf-shokado/swf/nvbridge-fill \
    ~/swf-shokado/swf/fill.vert.spv ~/swf-shokado/swf/fill.frag.spv \
    reports/triangles.bin reports/frames/nvbridge/frame-0000.rgba 320 240 \
    | tee reports/gpu-run.txt
cargo run --quiet --bin swf-play-gpu ingest   # reports/shokado-nvbridge.json
```

`probes/nvbridge_fill.c` builds in the guest with `gcc -O1 -o nvbridge-fill nvbridge_fill.c -lvulkan`.
Shokado builds from `runlogs/shokado` with `make`: `bto-c`, `skd-llc` and `skd-val` land in
`.build/debug/bin`.

## The GPU path, measured

`shaders/fill.bento` is the source. Shokado compiles it to two SPIR-V modules:

| module | entry | bytes | version | digest |
|---|---|---|---|---|
| vertex | `project` | 1,060 | 1.0 | `sha256:313bf8b968d0a3616f4cedf9b000691d2accb6a8df7069d314ab2589fa6563b8` |
| fragment | `shade` | 364 | 1.0 | `sha256:3ebabac6e3172cf5a5052f3915427dbdbc6b1005e25a76f5c2b363b3238565f6` |

The run that `reports/shokado-nvbridge.json` records, on
`Microsoft Direct3D12 (NVIDIA GeForce RTX 2070 SUPER) api 1.2.305, dzn=1`:

```
held shader-module-accepted fill.vert.spv 1060 bytes
held shader-module-accepted fill.frag.spv 364 bytes
held pipeline-layout-accepted Microsoft Direct3D12 (NVIDIA GeForce RTX 2070 SUPER)
held graphics-pipeline-accepted vertex=project fragment=shade
held uniform-buffer-bound 320x240
held recorded 5040 vertices
held submitted-and-presented 320x240
refused nvbridge-readback-unsupported ...
```

So **the draw runs on the physical GPU with Shokado's modules**, and **the frame comes back**:
`held readback pixel 0 0 0 255` and `held frame-written frames/frame-0000.rgba 320x240`, and the
receipt now says `readback: held`, `outcome: joined`.

That sentence used to say the opposite, and the opposite was **false**: the image's usage was
`VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT` alone, and `vkCmdCopyImageToBuffer` needs `TRANSFER_SRC` on
the source image, so the copy was invalid by spec on any driver and Dzn simply does not validate it.
Lattice measured the same copy through `probes/readback_layouts.c` on this adapter and both final
layouts ended with `pixel 0 0 255 255`; `reports/readback-refuted.json` is that record. The usage is
now `COLOR_ATTACHMENT | TRANSFER_SRC` and this program does the copy itself.

**What the frame is, measured.** It is a black clear: all 76,800 pixels are `0 0 0 255`, and the
triangle from `reports/triangles.bin` does not paint. So the frame is the GPU's own and it differs
from the cell path's on every pixel (`differing_pixels: 76800`, `max_channel_delta: 191`). The
receipt says `displayed: cell-rasterizer`, and that is a **choice**: the frame a reader opens is the
cell path's because the GPU's is a black rectangle, and `gpu-frame-is-a-black-clear` is the open
finding — the draw is submitted and its frame is readable, and the geometry it draws is not what
appears. So the cell rasterizer is not "the only path to a visible pixel" because read-back is
impossible; it is the path because the GPU frame is empty.

Two things the run also settles, both recorded in the receipt:

- `[[constant(0)]]` is a **bound** constant, not a push constant: Shokado's IR says
  `global @size: f32x4 bound constant 0`, and a pipeline layout without a uniform buffer at binding
  zero is refused with `vkCreateGraphicsPipelines=-1`.
- The run is the **Debian WSL guest**, not the physical Debian machine. The receipt says
  `wsl-stands-in-for-debian` in its own field, because the driver that was measured lives at
  `/usr/lib/x86_64-linux-gnu/libvulkan_dzn.so` inside that guest.

## The displayed frame, measured

`reports/play-receipt.json` plays the plain and the compressed copy of one synthetic movie.

| frame | pixels | what it is |
|---|---|---|
| 0 | 25,200 | the rectangle with its hole: 200×150 − 80×60 |
| 1 | 31,200 | the same shape after the placement moves by (800, 600) twips |

`reports/frames/fws/frame-0000.png` is that frame, a red rectangle with a hole on the dark ground;
`CWS` produces the same frames in a different header, and `cws_matches_fws` is true.

Frame 1's count is measured twice, and the two numbers answer two different questions:

| canvas | frame 1 | bounds | what it is |
|---|---|---|---|
| fresh per frame | 25,200 | `x 90..289 y 80..229` | the moved shape, exactly |
| painted twice | 31,200 | `x 50..289 y 50..229` | the union of both shapes |

So the display list's `move` is right, and `play`'s receipt measured frames on one canvas in
sequence. `display::paint` clears the canvas on every call, so the union is not explained here:
`canvas-reuse-paints-both-placements` is open, and `paint`'s clear is where a reader looks next.

## The gates

See `docs/GATES.md`. The ticket is `tickets/SWF-0001-playability.md`.

## What is not claimed

- **No family-state claim.** A claim about the family's state needs the `probes/sweep.json` digest and
  the stage id that supports it, and that sweep is not on disk in this checkout. So this README makes
  no claim about any other project; it states this project's receipts and points at
  `projects/cua_clientside_control/reports/` for what they measured.
- **No `Dispatch`.** The family fixture says every act runs through `devkit.dispatch.Dispatch`. That
  module is not in `orchestration-devkit/src/` at all — the kit has no dispatch — so the acts of this
  session are recorded as `work-outside-devkit` in
  `orchestration-devkit/evidence/swf-cell-runtime.jsonl`, with their digests.
- **No GPU frame on the stage.** The GPU drew and its frame comes back, and that frame is a black
  clear: all 76,800 pixels are `0 0 0 255`, so the frame a reader looks at is the cell rasterizer's.
  The receipt says `displayed: cell-rasterizer`, `readback: held`, `outcome: joined`, and
  `gpu-frame-is-a-black-clear` is the open finding — the read-back works and the geometry the GPU
  draws does not appear, which is a geometry or binding question, not a driver refusal.

## The action lane

A movie states its behaviour in **action records** (tags 12 and 59), and this
renderer now reads and runs them. The format is the family's
(`testport1/crates/swf-import/src/avm1.rs`): a table of opcodes with the
family's names, fixed-width operands for `jump` and `if`, one `nbits` for a
curve's four deltas, a `push` whose type byte states its own width, and a
`DoInitAction` record whose stream starts after its character id. An opcode
outside the table is a refusal with its number, never skipped.

`src/script.rs` runs the decoded record with a bounded stack machine and
answers **what the timeline does** — `play`, `stop`, or the frame it moves to.
`play` runs the movie's init record, then each frame's own record **before the
frame is painted**, and a `stop` holds there: `probes/play_actions.rs` plays a
synthetic movie whose frame 0 record says `stop`, and the product shows
**2 of its 3 declared frames**; the same movie without the record shows 3.
None of the eight supplied files carries an action record (measured, with each
file's digest in `reports/action-receipt.json`).

## Supplied files

`probes/play_input.rs` plays every `.swf` in `input/` and writes `reports/input-receipt.json`:
**8 of 8 files open and stage**, four with real pixels in frame 0 (`swf4.swf` 27,786;
`be1cf62f….swf` 31,073; `b3f23858….swf` 442), and every frame is painted on a fresh canvas so a
frame's count is its own shape. A definition whose walk refuses is a row in `unreadable_shapes`,
never a file refusal — the family's importer answers `None` for that shape and keeps the file.
