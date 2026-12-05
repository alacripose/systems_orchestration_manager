# `0a1a91b5` scatter: every pipeline stage matches Ruffle, and the fault is not located

This is the honest end state of the scatter investigation, written so the next attempt does not repeat it.

## What was compared, against the reference implementation

Seven stages of the path from bytes to pixels, each read in Ruffle's source and compared with this renderer's:

| stage | Ruffle | this renderer | verdict |
|---|---|---|---|
| `PlaceObject2` field order | `swf/src/read.rs:1178` | `src/swf.rs:393` | **identical**, field for field, `clip_depth` after `name` |
| matrix parse | scale, rotate, translate + align via `bits()` guard | same | **identical**; the align is correct |
| matrix composition | `self.a*rhs.a + self.c*rhs.b` (`types/matrix.rs:115`) | `placement.matrix.then(outer)` | **identical** semantics |
| `Move` flag semantics | `Place` / `Replace` / `Modify` | `moved` + `character` | **equivalent** — moved-with-character updates in place |
| shape bounds | declared bounds are authoritative; `calculate_shape_bounds` is a glyph fallback and a test helper | declared bounds carried, unused for painting | **identical** in effect |
| shape parsing | cursor and loop accumulate per record | per-shape `cursor`, per-contour `current`, `mem::take`, final `close` | **no shared buffer** |
| curve flattening | adaptive | 2-32 points, bounded | no unbounded growth |

Measured on the file, the painter reports **49 placements, 39 painted, 6 masked, 0 placeholders, 0 recursion refusals,
358921 pixels** on a 518020-pixel stage — dense content, no missing characters.

## What was found and fixed, and what it did not fix

**A sprite with no lane was pinned to its LAST frame.** `unwrap_or(clock)` fell back to the movie's frame number and then
clamped, so any sprite shorter than the movie sat on its final pose from the first tick. Ruffle keeps a per-object
`current_frame`. Fixed to fall back to frame 0.

**It changed nothing on this file.** The rendered frame is byte-identical before and after (`sha256 600a87e2...`), so
`0a1a91b5`'s placements are shapes, not sprites.

## What was withdrawn

**"86 of 94 shapes draw outside their bounds."** Measured, but meaningless: Ruffle's own `calculate_shape_bounds` shows
overflowing the declared `RECT` is normal, and `shape.bounds` is **never read** by this renderer's paint path — grep returns
no caller. A value nothing reads cannot displace anything. The probe is kept; the conclusion is withdrawn.

**"Frame 1 is a complete photographic image."** Never measured against anything. Withdrawn in
`still-is-not-a-measurement-0a1a.md`, where the same frame was then measured against Ruffle and found to be a different
picture (2748 colours vs 5708, 30.8% empty white vs none).

## What the comparison actually established about the difference

    Ruffle      606x941    5708 colours   a character sheet filling the stage
    this build  590x878   11578 colours   30.8% of the frame is empty white

    band      1     2     3     4     5     6     7     8
    Ruffle  100%  100%  100%  100%  100%  100%  100%  100%
    mine     36%   47%   75%   82%   77%   82%   81%   76%

Two different pictures from one file. Ruffle's reads 100% because its sheet leaves no background; mine leaves a third of the
frame empty at the top.

## The fault is not located, and saying so is the answer

Every parse-side and transform-side stage matches the reference. That does not mean there is no fault — the pictures
differ, so there is one — it means **the difference is not in the parts I compared**, and continuing to name candidates
without a measurement that discriminates them is how this session produced seven wrong claims.

The next attempt should not start from a hypothesis. It should start from a measurement that cannot pass while the pictures
differ: Ruffle's own mesh for one shape, and this renderer's loops for that same shape, compared vertex by vertex. If the
vertices differ, the fault is upstream of the painter. If they agree, the fault is in the rasteriser. That test has not been
run, and nothing in this file substitutes for it.
