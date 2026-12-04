# SWF-0001 — playability of SWF files, through Shokado's SPIR-V on nvbridge

**State:** open. Gates 1 and 2 held; gate 3 held for the draw; gate 4 refused by name.

## Objective

Play a `SWF` file. A person opens one, its display list stages, a rasterizer paints it, and a PNG is
on disk that shows the frame. The renderer draws **through Shokado**: `shaders/fill.bento` is compiled
by Shokado to SPIR-V and fed to the devkit's `nvbridge` path, which is Mesa's Dzn on D3D12.

## Acceptance

- [x] `FWS`, `CWS` and `ZWS` open; a file that is none of them refuses by name.
- [x] The tags become frames, and the cell rasterizer paints them (frame 0 = 25,200 pixels).
- [x] The plain and the compressed copy produce the same frames (`cws_matches_fws: true`).
- [x] Shokado compiles the shader to SPIR-V 1.0 and both modules are checked from their own bytes.
- [x] Dzn accepts both modules, the pipeline layout, the graphics pipeline and the uniform binding.
- [x] The draw is **recorded and submitted** on `Microsoft Direct3D12 (NVIDIA GeForce RTX 2070 SUPER)`.
- [x] The drawn frame is read back to this process. **Held:** `held readback pixel 0 0 0 255`,
      `held frame-written`, `readback: held`, `outcome: joined`.
- [x] The earlier refusal is withdrawn by name: the image's usage was
      `VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT` alone, and the copy needs `TRANSFER_SRC` on the source
      image, so it was invalid by spec and Dzn does not validate it. Lattice measured both final
      layouts ending with `pixel 0 0 255 255` (`probes/readback_layouts.c`,
      `reports/readback-refuted.json`).
- [ ] The supplied `.swf` files play: **8 of 8** open and stage (`probes/play_input.rs`,
      `reports/input-receipt.json`), with real pixels in four of them; every frame is its own shape on
      a fresh canvas, and a definition whose walk refuses is counted in `unreadable_shapes` instead of
      failing the file (the family's `0 unreadable records` shape).
- [ ] The GPU frame's geometry appears: the returned frame is a black clear (`gpu-frame-is-a-black-clear`).
- [x] Frame 1's painted bounds are measured: on a fresh canvas, 25,200 pixels at
      `x 90..289 y 80..229`, exactly the moved shape (row
      `painted-bounds-follow-the-placement`, 31/31 held).
- [ ] A canvas painted twice records 31,200 pixels at the union bounds `x 50..289 y 50..229` while
      `display::paint` clears on every call. Recorded as `canvas-reuse-paints-both-placements`, open;
      the two numbers are not reconciled here.

## Evidence

| what | where | digest |
|---|---|---|
| the selftest | `cargo run -- selftest` | 30/30 held |
| the tests | `cargo test` | 5 passed, 0 failed |
| the frames | `reports/play-receipt.json` | `sha256:a048c53d245af69832c1d530baf24231e0c8f7e90607f525d67afddc3a3a27a5` |
| frame 0, plain | `reports/frames/fws/frame-0000.png` | `sha256:3a5fe22e63f90c12c26cb767d38e1412772600848e2b44e308c61ae45b2622c4` |
| frame 0, compressed | `reports/frames/cws/frame-0000.png` | the same digest |
| the GPU run | `reports/shokado-nvbridge.json` | 7 held lines, read-back refused |
| the GPU run, verbatim | `reports/gpu-run.txt` | every line the program printed |
| the vertex module | `shaders/fill.vert.spv` | `sha256:313bf8b9…`, 1,060 bytes, SPIR-V 1.0 |
| the fragment module | `shaders/fill.frag.spv` | `sha256:3ebabac6…`, 364 bytes, SPIR-V 1.0 |
| the triangle file | `reports/triangles.bin` | `sha256:b66b110b…`, 1,680 triangles, 67,204 bytes |

## Two measurements that changed the implementation

- **`[[constant(0)]]` is bound, not pushed.** A pipeline layout with only a push range was refused
  with `vkCreateGraphicsPipelines=-1`; Shokado's IR says `global @size: f32x4 bound constant 0`, and
  a uniform buffer at binding zero plus the set layout is accepted.
- **The shader's SPIR-V is on stdout.** `bto-c --gen=spirv -o x.spv` writes the `.sbc` to `x.spv`
  (`53 4b 44 42`), not a module; `> x.spv` writes SPIR-V (`03 02 23 07`). Both facts are measured in
  this ticket's evidence table rather than recalled.

## Playability of the supplied files, measured

| file | frames | played | pixel(s) in frame 0 | unreadable shapes |
|---|---|---|---|---|
| `AirLoader.swf` | 1 | 1 | 0 | 0 |
| `swf1.swf` | 12 | 2 | 0 | 117 |
| `swf2.swf` | 12 | 2 | 0 | 168 |
| `swf3.swf` | 12 | 2 | 0 | 405 |
| `swf4.swf` | 12 | 2 | 27,786 | 822 |
| `be1cf62f….swf` | 3,356 | 2 | 31,073 | 8,859 |
| `b3f23858….swf` | 12,194 | 2 | 442 | 1,662 |
| `43cd0f38….swf` | 2,735 | 2 | 0 | 2,010 |

The first run refused seven of eight by failing the whole movie on one unreadable definition. Two
measured repairs changed that, and both are the family's legacy format (`testport1`'s
`crates/swf-import/src/shape.rs`, whose debug reads `style_bits 7568 mod8 0` and `exact true` on
`swf1.swf`): the style arrays are read at a byte boundary, and the movie keeps a definition it
cannot walk. The `PlaceObject3` header's second flags byte is the third, and without it `swf4.swf`
refused at `PlaceObject3.class-name ran past bit 48`.

## What this ticket does not do

It does not claim the family's state, and it does not restate the devkit's `NotJoined` for the
Shokado join: that constant is wider than the measurement, and it is recorded as
`shokado-join-understated` in `orchestration-devkit/evidence/ledger.jsonl` instead of being repeated
here. The next real step is a read-back path Dzn accepts — a compute shader writing a storage buffer
is the shape Shokado can compile — not a wider claim about the join.

## The action lane (brought forward)

The family's importer goes on into **actions**; this renderer now does too.
`src/action.rs` is the family's table (`DECODED`) with its names and its
refusals by number; `src/script.rs` is a bounded executor that answers what
the timeline does. `play` runs each frame's record before painting it, so a
movie whose record says `stop` is held: `probes/play_actions.rs` measures
2 of 3 frames for a stopping movie and 3 without the record. The eight
supplied files carry no action record, measured per file.
