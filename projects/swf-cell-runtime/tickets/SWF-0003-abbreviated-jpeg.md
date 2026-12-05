# SWF-0003 — abbreviated JPEGs: the size is in the shape, not the JPEG

**State:** `refused`, cause named end to end. Two of the eight non-rendering corpus files (`918c274d`, `dc016cc7`).

## The whole chain, measured

Each step was read off an instrument, not inferred:

| step | instrument | reading |
|---|---|---|
| the frame is one colour | `film` | `peak_colours: 1`, 60 frames |
| one placement, on-stage | `swf-blank-why` | `depth 2  shape  scale (1.000, 1.000)  at (0, 0)` |
| the shape is not empty | `swf-blank-why` | `shape 2: 1 loop(s), 1 fill(s), 0 line(s)` |
| the fill names a bitmap | `swf-blank-why` | `fill -> draws rgba [0,0,0,0], bitmap 1` |
| that bitmap was refused | `film` | `"unsupported": ["jpeg-frame-header-absent", ...]`, `images: 0` |
| the fill lookup misses | `FILL_TRACE=1` | `TRACE fill_shape fill 0 loops 1` and **no** `TRACE drawing bitmap` |

So: **the shape draws a bitmap that was refused, so it draws nothing.** One cause, not two.

## Why the bitmap was refused

Every `DefineBitsJPEG2` body in both files opens `ff d8 ff db` and closes `ff d9`. Walking the markers:

    marker FFdb len=132     DQT
    marker FFc4 len=418     DHT
    marker FFd9             end of image

There is **no start-of-frame segment**. The JPEG is not corrupt — it is an **abbreviated JPEG**, which the SWF
specification allows precisely because the dimensions are carried by the placing `DefineShape` instead.

The dimensions are therefore *not in these bytes*: scan data holds entropy-coded coefficients, not a header. No amount of
re-reading the payload finds a size that is not there. `bitmap::jpeg` refusing is correct at its own layer; what was wrong was
the message, which said the JPEG "states no readable start-of-frame segment" without saying that a SWF may legally omit it.

## The decision, and why it is not implemented here

The fix belongs one layer up. `bitmap::jpeg(code, body)` receives only the tag body; the shape that places the image, and the
bounding box that states its size, live in `display`/`raster`. Wiring a size through means changing that call chain, and a
synthhesised SOF glued onto the payload inside `bitmap.rs` would be this file inventing a header on behalf of a caller that
already knows the real one.

That is the shape of change that produced the "grey wash" fault recorded in `raster.rs:284` — a fill with no bitmap drawn as
`[0,0,0,0]` rather than being skipped. So this ticket names the fix and does not half-do it.

## What the fix is

1. `bitmap::jpeg` gains a `stated_size: Option<(u16, u16)>` parameter, `None` from `swf.rs` where only the tag body is known.
2. `raster`/`display`, which hold the placing shape's `bounds`, pass `Some((width, height))` — the shape's box in pixels.
3. On an abbreviated payload, `bitmap::jpeg` prepends a baseline SOF0 (marker `FFC0`, the stated dimensions, three components)
   to the payload before handing it to `zune-jpeg`. The real DQT, DHT and scan data are untouched and follow it.
4. `jpeg-frame-header-absent` then means what it says: no SOF *and* no stated size either — a file that genuinely cannot be
   sized.

Refusal code today is honest but incomplete. It names the symptom; this ticket names the cause and the layer.

## What is already correct

  * `Protect` is named (`protected-no-password`), so the other two blank files with tag 24 have a stated cause.
  * The bar reports `cannot: ...` in a window, so a person sees this gap without reading a report.
  * `swf-blank-why` is kept as the instrument that walks placement → shape → fill → bitmap, so the next blank file is diagnosed
    in one command instead of five.

## Instrument note

Two readings this investigation produced were the instrument's fault, and both are corrected in `blank_why.rs`:

  * placements were compared against the stage in **twips** and reported as "outside the stage" — `812babff`'s single
    placement at `(8750, 8172)` is `(437, 408)` in pixels, comfortably on an `876x671` stage.
  * the first version looked for `shape.paths`, which no field is named; a `Shape` holds `loops`.
