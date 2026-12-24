# Gates

Four gates. A gate that passes because nothing was asked is not a gate. So every row names what refuses by name, what measures it, and which receipt it comes from.

| gate | question | state | instrument | receipt |
|---|---|---|---|---|
| 1 parse | does a file open, `FWS`, `CWS` or `ZWS` | held | `swf::open`, `inflate` | `selftest` rows, `cargo test` |
| 2 play | do the tags become frames, and does the cell rasterizer paint them | held | `display::paint`, `raster::spans` | `reports/play-receipt.json` |
| 3 gpu draw | does Shokado's SPIR-V draw on `nvbridge` | held for the draw | `probes/nvbridge_fill.c` on Dzn | `reports/shokado-nvbridge.json` |
| 4 gpu read-back | does the drawn frame come back to this process | **held** | `probes/nvbridge_fill.c`, `probes/readback_layouts.c` | `reports/gpu-run.txt` |

## Gate 1, parse

A refusal is a result: `zws-not-played`, `spirv-magic-absent`, `cbcr-magic-absent`, `inflate-truncated`, `zlib-adler-mismatch`, `jpeg-alpha-mismatch`, `cws-length-mismatch`.

Every one is asserted in `selftest`, so a file that is not `FWS` is a named row rather than a failed open.

The stored, fixed and dynamic DEFLATE blocks each round-trip in `selftest`.

And the CWS body's `Adler-32` is over the *inflated* bytes rather than the stored ones.

## Gate 2, play

The cell rasterizer bins edges into 16×16 cells, samples each pixel four times vertically.

And computes exact horizontal coverage at each span end.

The winding rule is `raster::spans`, and it is **shared**: the cell rasterizer turns a span into coverage and the GPU tessellator turns the same span into a quad of height `1/4` with alpha `1/4`.

One rule, two backends — a second implementation is how two backends come to disagree about where a hole is while every test on each of them passes.

Frame 0 of the synthetic movie is 25,200 pixels, which is 200×150 − 80×60 by hand: the rectangle
minus its hole. `reports/frames/fws/frame-0000.png` is that frame.

## Gate 3, the GPU draw

The shader is `shaders/fill.bento`, compiled by Shokado — built from `runlogs/shokado` on
Debian 13.5 with gcc 14.2 — by `bto-c --gen=spirv`. Shokado writes SPIR-V to **stdout**: `-o`
writes the `.sbc`, which is Shokado bytecode (`53 4b 44 42`, not `03 02 23 07`) and is not a module
a driver takes.

The measured chain, on `Microsoft Direct3D12 (NVIDIA GeForce RTX 2070 SUPER) api 1.2.305`:

```
held shader-module-accepted   1060 bytes and 364 bytes
held pipeline-layout-accepted
held graphics-pipeline-accepted vertex=project fragment=shade
held uniform-buffer-bound      320x240
held recorded                  5040 vertices
held submitted-and-presented   320x240
```

Two failures were measured on the way, and both are results:

- **The pipeline needs a bound constant, not a push constant.** A layout with only a push range was
  refused with `vkCreateGraphicsPipelines=-1`. Shokado's IR says `global @size: f32x4 bound constant
  0`, and a uniform buffer at binding zero plus the set layout makes the pipeline accepted.
- **`vkCmdCopyImageToBuffer` is refused.**
- The command buffer does not end with it, with a `TRANSFER_SRC_OPTIMAL` final layout or with `GENERAL` and a barrier.
- A linear-tiling colour attachment removes the device (`D3D12: Removing Device`).
- So the frame is drawn and not read back.

## Gate 4, the read-back

**Held**, and this gate said the opposite until it was measured.

The claim was that Dzn refuses every `vkCmdCopyImageToBuffer`;

the cause was one line in this project's own probe, `image_info.usage = VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT`.

And a copy needs `TRANSFER_SRC` on the source image.

So the command was invalid by spec and the driver does not validate it.

Lattice measured the copy on the same adapter and both final layouts ended with `pixel 0 0 255 255` (`reports/readback-refuted.json`, `probes/readback_layouts.c`). And this program now does the copy with the usage flag: `held readback pixel 0 0 0 255`, `held frame-written`.

So gate 4 is held, and the join's state is **`joined-for-draw`**, not `joined`: the draw ran and the frame is readable.

And the frame that came back is the blank clear, which is the open finding below.

The state said `joined` for one turn because `state_name` read neither the receipt's `rendered` nor its `displayed`.

And a claim that contradicted this document is the drift the state name exists to refuse.

The three-valued name stays in `src/nvbridge.rs` because a frame that cannot be read is still a possible result on some driver.

## Open finding: the GPU frame is a black clear

All 76,800 pixels of the returned frame are `0 0 0 255` and the triangle from `reports/triangles.bin` does not paint.

So the draw is submitted, the frame is readable, and the geometry it draws is not what appears.

`reports/shokado-nvbridge.json` says `differing_pixels: 76800`, `max_channel_delta: 191`, `displayed: cell-rasterizer` — and that displayed value is a choice with the reason stated (`gpu-frame-is-a-black-clear`), not a refusal.

The next instrument is a readback of the vertex buffer's own bytes beside the drawn frame, not a wider claim about the driver.

## Playability of supplied files

`probes/play_input.rs` plays every `.swf` in `input/` and writes `reports/input-receipt.json`:

| file | bytes | frames | played | pixel(s) in frame 0 | unreadable shapes |
|---|---|---|---|---|---|
| `AirLoader.swf` | 8,995 | 1 | 1 | 0 | 0 |
| `swf1.swf` | 530,813 | 12 | 2 | 0 | 117 |
| `swf2.swf` | 785,917 | 12 | 2 | 0 | 168 |
| `swf3.swf` | 1,395,321 | 12 | 2 | 0 | 405 |
| `be1cf62f….swf` | 9,172,872 | 3,356 | 2 | 10 | 8,859 |
| `b3f23858….swf` | 14,695,060 | 12,194 | 2 | 442 | 1,662 |
| `43cd0f38….swf` | 5,765,117 | 2,735 | 2 | 0 | 2,010 |
| `swf4.swf` | 2,905,114 | 12 | 12 | 0 | 0 |

**This table is an older run of `probes/play_input.rs` and is superseded by `reports/playback-corpus.md`, which is one sweep of all 39 files with per-file receipts.**

In that sweep every supplied file opens (0 refusals by name. And `swf4.swf` plays 12 frames / 2 distinct images), 14 play with distinct frames.

And 25 paint one image on every frame.

The family's shape is kept: the importer answers `None` for a shape it cannot walk and keeps the file (`0 unreadable records` in its report).

And a definition whose walk refuses is counted in `unreadable_shapes`.

## What the instruments cannot do

- **`swf-play-gpu` cannot call Vulkan in process.** The measured driver is a Linux ICD inside the Debian WSL guest and this binary is a Windows PE. So `nvbridge::submit` refuses `gpu-in-process-unsupported` with the triangle count rather than returning an empty frame.
- **The kit cannot audit this project.**
- `devkit-example audit <root>` reports `devkit_module_count: 0` for a root that is not the kit's own.
- So its comparison is between two fixed roots and has no instrument for a third.
- The audit of this project is its own selftest and its own receipts.
- **`swf-play-gpu ingest` cannot invent a frame.** A missing `.rgba` is `readback: refused`. And the `differing_pixels: 307200` in the receipt is the whole canvas, which is what "no frame" measures.

## Open findings

- `canvas-reuse-paints-both-placements`: the same frame measures two numbers depending on the
  canvas it is painted on. On a **fresh** canvas, frame 1 is 25,200 pixels at `x 90..289 y 80..229`,
  exactly the moved shape — the display list's `move` is right. On a canvas painted twice it is
  31,200 at `x 50..289 y 50..229`, the union of both shapes. `display::paint` clears the canvas on
  every call (`canvas.clear(movie.background)`), so the union is not explained here: the row is
  recorded and `paint`'s clear is where a reader looks next. What is settled: **every frame's count
  is its own shape on a fresh canvas**, and `play`'s receipt measured frames on one canvas in
  sequence, which is why it recorded 31,200.
- `shokado-join-understated`: the devkit states `Shokado SPIR-V -> nvbridge renderer` as `NotJoined` while `projects/cua_clientside_control/reports/shokado-nvbridge.json` measured the module accepted on the physical GPU. And the same project's `dzn-gap.json` measured the narrower fact that the 1.3 features are not joined. This project reads its state from its own receipt, never from that constant.
- `action-end-inside-a-function-body-is-not-lowered`: a `DefineFunction` (0x9b) states its body inside its own payload, and this walk skips the payload whole, so an `end` at the body's last instruction stops the record exactly as before. A hunk on 2026-12-03 meant to walk past it added a `body_depth` gate that no path raised.
- And the same hunk mangled its own syntax (literal `n` line prefixes and a stray backtick).
- So the tree stopped building until the block was repaired.
- The gate and the counter are removed, because they changed no behaviour while claiming one;
- the finding is that the body's own bytes have to be lowered for an `end` inside a function to be told from the record's end.

## Gate 5: a frame's own record

Held on a synthetic movie, measured by `probes/play_actions.rs` (`reports/action-receipt.json`): a movie declaring 3 frames whose frame 1 record says `stop` plays **2**. And the same movie without the record plays
3. The action reader names an opcode it does not decode by its number and the byte it stopped at;

a record that refuses is **truncated in place**, recorded in the frame's row (and in `Movie::action_refusals`).

And the movie plays on — `swf2.swf` plays twelve frames with one refused record.

The family corpus's per-file action census and outcomes are in `reports/playback-corpus.md`.

Open finding: the GPU's streamed frames are not yet drawn per frame from the records — the cell path is what runs them;

`display.rs` drops a sprite frame's own `Tag::Actions` instead of lowering it.

## The record the renderer imports, and a movie that advances

**The path record is no longer restated here.**

`orchestration-devkit/nvbridge` is the devkit's own `nvbridge` record as the crate `devkit-nvbridge`, imported by `src/nvbridge.rs`.

A path dependency from this crate on the devkit *package* is `error: cyclic package dependency: package 'devkit-example v0.1.0 (...)' depends on itself`, measured with the dependency in place and printed through both packages (`orchestration-devkit/evidence/nvbridge-cycle.txt`) -- `orchestration-devkit/src/player.rs` uses `stage_live::Stage` -- so the record lives in the crate and the devkit re-exports it. `orchestration-devkit/evidence/handoff.jsonl` carries the row and its digests before and after.

The renderer's `joined` claim is now the record's: `state_name` asks `check_claim("build a graphics pipeline and submit")` and `check_claim("read the frame back with vkCmdCopyImageToBuffer")` **and** requires the receipt's own `rendered` to be true and its `displayed` to be the GPU's frame.

So a receipt saying the run submitted is not on its own a claim that the path joined.

The current receipt says `displayed: cell-rasterizer`, so the state is `joined-for-draw` and the probe prints that, not `joined`.

A stage the record does not carry is refused by the name `nvbridge-operation-unmeasured`.

**Playback advancing is a row, not a total.** `probes/play_progress.rs`
(`cargo run --offline --bin swf-play-progress -- "input/swf1.swf" 24`) plays one
supplied movie frame by frame and writes `reports/playback-progress.json`:

| frames | distinct images | distinct tag counts | instructions | progressed |
|---|---|---|---|---|
| 12 | 5 | 4 | 30 | true |

(This row is the run of the current binary; six of `swf1`'s records end at `0x3d call-function` and
are counted as refusals in the receipt. The 42-instruction receipt earlier in the pass is
`reports/playback-progress/swf1-cap24.json`, which the open section of
`reports/playback-corpus.md` names.)

Each frame's row carries the staged frame's placements (the tags that frame is built from), what the cell rasterizer painted, and the digest of its pixels.

So "the frames advance" is five distinct images and not one image painted twelve times.

A run whose frames are one image prints `progressed: false` and exits `1`.

This run paints on the cell rasterizer, and the receipt's own `outcome` field says `joined` while the state name here is `joined-for-draw` because its `displayed` is `cell-rasterizer`: that difference is the open finding recorded above, not a contradiction between two claims about this run's draw.