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
bounding box that states its size, live in `display`/`raster`.

**I started the fix and backed it out, and the reason matters.** Two passes were attempted in `swf.rs`:

  1. A second pass after `display::build`, reading payloads back out of the tag list. It needed a `Tag::ImageRef` variant that
     does not exist — the parse keeps decoded `Bitmap`s, not raw bodies, so the bytes are gone by then.
  2. A thread-local collecting refused payloads from inside `stage_tag`. Wrong mechanism: `open()` has a local loop, and a
     thread-local would leak payloads across movies in the same thread.

Both were reverted. `33/33` lib tests and `127/127` devkit still hold, and the two files are still blank — **the fix is not
half-applied in the tree.**

The honest shape of the change is a third thing: `open()` must collect `(character_id, code, body)` for refused
`jpeg-frame-header-absent` payloads into a **local** map as it walks, then after `display::build` resolve each against the
shape bounds — exactly what pass 1 tried to do, but with the bodies captured during the walk instead of recovered afterwards.

That is a real edit to the parse loop, not a line. Recorded here rather than done badly.

## What the fix is

1. `open()` gains a local `refused_jpegs: BTreeMap<u16, (u16, &[u8])>`, filled in the `6 | 21 | 35` arm when the refusal code
   is `jpeg-frame-header-absent`.
2. After `display::build`, walk `movie.shapes`; for each `FillStyle` naming a bitmap in that map, take the shape's
   `bounds` divided by 20 (twips to pixels) as the stated size.
3. Call a new `bitmap::jpeg_with_size(code, body, width, height)` which prepends a baseline SOF0 (`FFC0`, the stated
   dimensions, three components) to the payload and hands it to `zune-jpeg`. The real DQT, DHT and scan data follow untouched.
4. `jpeg-frame-header-absent` then means what it says: no SOF *and* no shape stating a size either.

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
