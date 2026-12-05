# `2bb0165d` renders correctly, and the probe that said otherwise was reading the wrong frame

**State:** `held`. This file is **not** blank. The corpus count of 34 stands; this file is one of them, and the earlier `blank`
label was wrong twice over.

## What the file actually is

Three frames on a 1200x1215 stage:

| frame | painted buffer |
|---|---|
| 0 | `#333333` 100% |
| 1 | `#333333` 100% |
| 2 | `#ff0000` 100% |

Its `SetBackgroundColor` is **`#ffffff`**, and each frame's shape states a fill of `rgba [51, 51, 51, 255]` — `#333333`. So the
grey is the movie drawing its own fill over its own white background. That is what the file says to do.

## Ruffle draws the same thing

Captured `ruffle.exe` on this file and sampled the frame:

    rgb(51,51,51) : 45.6%      <- #333333, the same grey
    rgb(0,0,0)    : 44.8%      <- Ruffle's letterbox padding, not the stage
    rgb(255,255,255) : 0.6%    <- Ruffle's own chrome

**The stage colour matches our renderer exactly.** A file whose stage is one colour is a file with a one-colour stage, not a
file whose renderer failed.

## Three instrument faults, all mine, all in this one file

  1. **`FILL_TRACE` said content was drawn, `film` said one colour.** Both come from this crate and cannot both be right. The
     contradiction was real and pointed at a fault — but not the one I assumed. The trace was correct (two full-stage bitmap
     fills landed), and `colours: 1` was also correct (the fills are solidly one colour). A solid fill and a failed fill look
     identical to a colour count.
  2. **`film` reported `dominant: #ff0000`** while the frame buffer was `#333333`. That reading came from sampling **frame 2**,
     which is red. The report's `dominant` is the *settled* frame; my reading of it was of a different frame than the one the
     probe printed. Reading two fields from two moments and comparing them is the same fault as the title-bar click and the
     0x0 `Measure`.
  3. **`swf-blank-why` reported `2 placement(s) sit outside the 1200x1215 stage`** for placements at `(4835, 11660)` and
     `(8968, 13719)`. Those are **twips**: 241x583 and 448x685 in pixels, both on-stage. The probe compared raw twips against a
     pixel bound.

## What was added, and why it stays

  * **`probes/paint_buffer.rs` (`swf-paint-buffer`)** — prints the painted buffer itself: `painted_by`, a colour histogram with
    shares, the four corners and the centre, and the first twelve pixels of row 0. This is what settled the question, because a
    counter cannot distinguish a wash from a picture and a buffer can. Kept.
  * **`film` now reports `painted_by`, `family_colours` and `local_pixels`.** `Stage::paint` chooses between the family raster
    (the standards reference) and this renderer's own painter, and **which one won was invisible**. On this file:
    `painted_by: cell-rasterizer`, `family_colours: 0` — so the local painter drew it and the family path had nothing to say. A
    one-colour frame with no painter named is a reading that cannot be acted on.

## The lesson, in the family's own terms

The owner's rule is that **the window is the instrument**. This file had a `film` receipt, a `blank_why` report, a
`FILL_TRACE` log and a corpus row, and all four said something different. The window — and Ruffle's window beside it — said
one thing, and it was right.

A number that four instruments disagree about is not a measurement of the file. It is a measurement of the instruments.

## What is still genuinely open

The six files the corpus calls `blank` reduce to four causes, each stated on the player's own bar:

| file | cause |
|---|---|
| `39b85a97` | `Protect` + video (`DefineVideoStream`/`VideoFrame`) |
| `812babff` | `Protect`, 12 frames, one colour |
| `ce85a2dc` | video only: no shapes, no bitmaps |
| `AirLoader` ×2 | the loader stub |

`btd5.swf` refuses at stage open — 30 MB, entropy 7.95, no `FWS`/`CWS`/`ZWS` header.
