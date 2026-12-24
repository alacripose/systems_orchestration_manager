# 34 of 41 render: the interior EOI+SOI splice, ported from Ruffle

**State:** `held`.

    corpus:   41
    painted:  34      (was 32)
    blank:     6
    refused:   1

The two files this recovered were blank for all 60 of their frames:

| file | before | after |
|---|---|---|
| `918c274d` | `peak_colours: 1` | **`peak_colours: 39413`** |
| `dc016cc7` | `peak_colours: 1` | **`peak_colours: 25033`** |

A live window on `918c274d` opens and prints `frame 1 of 60  tick 0  playing` with a picture.

## What the payload actually is

`DefineBitsJPEG2` bytes: `ff d8 ff db` (SOI, DQT), `ff c4` (DHT), then at offset 556 **`ff d9 ff d8`**, then
`ff c0 00 11 08` — a baseline SOF0.

So the stream contains an **interior `EOI+SOI` pair** between the tables and the picture. A standard decoder stops at the first
EOI, never sees the SOF, and reports no frame header. That is why both files refused with `jpeg-frame-header-absent`.

## Ruffle already solved this, and its comment is the reference

`docs/ruffle-master/render/src/utils.rs:112`, `remove_invalid_jpeg_data`:

> "Before version 8 of the SWF file format, SWF files could contain an erroneous header of 0xFF, 0xD9, 0xFF, 0xD8 before the
> JPEG SOI marker." … "I believe this is a relic from the SWF JPEGTables tag, which stores encoding tables separately from the
> DefineBits image data, encased in its own SOI+EOI pair. When these data are glued together, an interior EOI+SOI sequence is
> produced. The Flash JPEG decoder expects this pair and ignores it, despite standard JPEG decoders stopping at the EOI."

Ruffle **splices the four bytes out**. Its search rule is specific and is copied with it. Only markers up to the first `SOF0`
are examined, because the sequence can only appear before it.

`splice_interior_eoi_soi` in `src/bitmap.rs` is that function, ported.

## Two inventions I built first and threw away

Both were mine, and both were worse than reading the reference:

  1. **Synthesising a SOF0** from the placing shape's bounding box. Wrong on the facts: every shape in `918c274d` states
     `900x740`, the whole stage, not the bitmap's own box. The decoder answered `"Premature End of image"` because the scan
     was shorter than the invented size demanded.
  2. **Treating the payload as two concatenated JPEGs** and recursing into the second. It fits the bytes at offset 558 and it
     produced no error — and it was still an invention. Ruffle's diagnosis says the pair is a *marker artefact to be removed*,
     not a boundary between two images.

The owner's instruction was *"stop inventing against ruffle"*, and the correction was sitting in `docs/ruffle-master` the
whole time. Both inventions are reverted; the tree has only the port.

## The family rule this honours

`docs/ruffle-master/tests/tests/swfs/` exists because Ruffle records the exact symptom each malformed-stream repair fixes.
Reading it is faster than deriving it, and it is faster specifically because the derivation gets the mechanism wrong: my
"two JPEGs" reading was self-consistent and false.

## What is still blank, and why

Six files, each with a stated cause on the window's bar:

| file | cause |
|---|---|
| `2bb0165d` | AS3 only (`DoABC`), no AVM1 |
| `39b85a97` | `Protect` + video (`DefineVideoStream`/`VideoFrame`) |
| `812babff` | `Protect` |
| `ce85a2dc` | video only, no shapes and no bitmaps |
| `AirLoader` ×2 | the loader stub; paints its background |

`btd5.swf` still refuses at stage open: 30 MB, entropy 7.95, no `FWS`/`CWS`/`ZWS` — the encrypted payload, not a SWF.

## Verified

    cargo test --release --lib        33/33
    cargo test --release --bin swf-player --features gpui-test-harness   20/20
    devkit-example selftest           127/127
    measure_render_coverage.ps1       34 of 41 painted
    live window on 918c274d           frame 1 of 60, picture present
