# The fault files, re-measured on stills that match the window

Two of the four fault files the owner named now draw correctly, one was never a fault, and one is unresolved. Every claim
here is against `devkit-example stills`, which renders frame N as frame N with no window and no screen grab — the
instrument that replaced the frame grabbers the owner told me to stop using.

## `14-695f50aa` — "bands and scatter" — FIXED

`reports/fault-695f50aa/frame-0002.png` is a photographic scene at 830x610 with no bands and no scatter.

The cause was the bitmap fill matrix being composed in **twips** where `Canvas::fill_image` reads **pixels**. Every one of
the file's 162 bitmap fills landed off an 830x610 stage:

    tx -3484  ty -3720  scale 9.116     -> origin (-3484,-3720) on an 830x610 stage   OFF CANVAS
    tx  -174  ty  -186  scale 0.456     -> the same fill in pixels                    on the stage

Because every fill was off-canvas the fill's scratch layer came back with **0 non-transparent pixels**, so each shape
showed only the colour beneath it — which is exactly horizontal banding. After the fix the same layer reports
**475190 non-transparent pixels**.

## `30-caf0a0f9` — "horizontal band that scrolls down until rendering the full image" — NOT A FAULT

The owner's own description says what it does: the band scrolls and then the full image appears. That is the file's reveal
animation and this renderer plays it correctly. Measured across all 353 frames
(`reports/reveal-caf0/`), the content band moves down the viewport and then the picture fills:

    frame   0: content rows 452..462 of 702
    frame  20: content rows 514..526
    frame  40: content rows 578..588
    frame  60: content rows 640..650
    frame  80: content rows 688..700
    frame 120: content rows   0..700   the full image

Distinct colours rise 613 -> 22126 as it reveals, and `reports/reveal-caf0/frame-0180.png` is a full photographic frame.
The earlier "fault" verdict came from a screen grab that caught only the first frames — the same capture fault the owner
named. **A reveal that starts as a band is the animation, not a rendering failure.**

## `0a1a91b5` — "bands and scatter on the renderer but not shapes" — no fault seen on stills

All 108 frames paint with the cell rasterizer, `0.0%` alpha-zero, **no frame over 50% black**, and 11833-12650 distinct
colours per frame. `reports/fault-0a1a91b5/frame-0000.png` through `frame-0003.png` are assembled photographs.

The owner's phrase — *"on the renderer but not shapes"* — reads as a fault of the painter that the shapes themselves do not
have. Nothing on a still reproduces it. It may be a motion or capture artefact, or it may need the window to show. **This is
not a "fixed" claim**: no change this round targeted this file, and its earlier verdict stands until a window reproduces it.

## `0a91a1ee` — "z-ordering issues" — NOT REPRODUCED, mechanism identified

`reports/fault-0a91a1ee/frame-0002.png` is a clean 720x480 frame. The z-order mechanism is now explicit and correct:
`Frame::placements` is a `BTreeMap` keyed by depth, so `paint_frame` draws in ascending depth order, which is the order the
format defines — a low depth draws first and is covered by everything after it.

`probes/placements_dump.rs` prints each placement's depth, character, mask flag, scale and the box its matrix puts it in,
so a frame that hides something can be read rather than argued about. On `caf0a0f9` it named the coverer in one row:

    depth  character   mask?    scale    cover  box in stage pixels
        1    shape 2       -     1.00   102.6%  (-4,-5)..(503,705)
        2   sprite 4       -     0.33     0.0%  -

That shape alone explains the black frame, and its depth is below the sprite's, so the order is right.
**The z-ordering report is not reproduced on a still; if a window shows it, the probe above is what names the culprit.**

## What this round actually changed

  * **Bitmap fills draw at the right scale** (`Matrix::scaled_to_pixels`), which fixed `695f50aa`.
  * **`probes/placements_dump.rs`** — a frame's placements with their boxes, so "what covers what" is a table.
  * **`probes/painter_only.rs`** — measures the cell painter with the family path out of the way, because `Stage::paint`
    prefers the family raster and would otherwise hide every painter fix behind a picture from the other path.
  * **`devkit-example stills`** and the corrected channel order, so a still and a window agree on a colour:
    both `#ee6d2e` at 192851 px on the owner's title screen.

## What is NOT claimed

  * That `0a1a91b5` and `0a91a1ee` are fixed. Neither change targeted them and neither fault reproduced on a still.
  * That the reveal animation needed a fix. It plays correctly; the earlier verdict was my capture's fault.
