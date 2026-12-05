# `0a1a91b5` scatter: what the code comparison established, and what is left

Six code comparisons against Ruffle, each either confirming this renderer or finding a real fault. The scatter is still not
fixed. This records the full state so the next attempt starts from measurements rather than from the same guesses.

## Confirmed identical to the reference

**`PlaceObject2` field order** — against `ruffle/swf/src/read.rs:1178` `read_place_object_2_or_3`, field for field: flags,
depth, class name (v3), action, matrix, colour transform, ratio, name, clip depth. All present, all in the same order,
including `clip_depth` AFTER `name`.

**Matrix parsing** — scale bit-field, rotate bit-field, translate bit-field, then a byte align. I removed the align once,
believing Ruffle's `read_matrix` did not have one; the test suite caught it in seconds
(`reader-end: PlaceObject.name ran past bit 152`). Ruffle does align — through `bits()`, which returns a `DropGuard` whose
drop records *"Copy back the new (byte-aligned) reader position"*. Restored; 30/30.

**Matrix composition** — Ruffle's `impl Mul for Matrix` is `a = self.a*rhs.a + self.c*rhs.b`, which is "rhs first, then
self". This renderer's `placement.matrix.then(outer)` is the same composition.

**Shape bounds** — Ruffle's production code uses the **declared** `shape_bounds`. `calculate_shape_bounds`
(`ruffle/render/src/shape_utils.rs:64`) walks the records, but its callers are a glyph fallback (`:1221`, used only when a
glyph states no bounds) and a **test helper** (`:1376`). So declared bounds are authoritative, which is what this renderer
uses.

**Shape parsing** — per-shape `cursor`, per-contour `current`, `mem::take` on close, and a final `close()` after the record
loop. No shared buffer, so points cannot leak between contours or shapes.

## Found and fixed

**A sprite with no lane was pinned to its LAST frame.** The fallback was `unwrap_or(clock)` — the movie's frame number —
clamped to the sprite's length, so any sprite shorter than the movie sat on its final pose from the first tick. Ruffle keeps
a per-object `current_frame`. Fixed to fall back to frame 0, a real correction.

**Measured: it does not change this file.** The rendered frame is byte-identical before and after
(`sha256 600a87e2...`). So `0a1a91b5`'s placements are not sprites and its scatter is elsewhere.

## Withdrawn

**"86 of 94 shapes draw outside their bounds, so that is the fault."** `probes/shape_bounds_cmp.rs` measured points against
declared bounds and found most shapes overflow. Two things make that meaningless: Ruffle's `calculate_shape_bounds` shows
overflowing is normal (the declared `RECT` is an estimate, and the fallback exists for exactly that), and — decisively —
**`shape.bounds` is never read by this renderer's paint path**:

    Select-String -Path src/raster.rs,src/display.rs,src/stage_live.rs -Pattern "\.bounds"
    (no output)

A value nothing reads cannot displace anything. The probe stays as evidence; the conclusion is withdrawn.

## Where the difference actually is

Measured, both renderers on the same file:

    Ruffle      606x941    5708 colours   a character sheet filling the stage
    this build  590x878   11578 colours   30.8% of the frame is empty white

and, band by band, mine reaches 82% content at its fullest where Ruffle is at 100% everywhere.

Since the placement record, the matrix, the composition and the declared bounds all match the reference, the remaining
difference has to be in what the painter does with a placement it has correctly parsed. The candidates, in the order the
code suggests:

  1. **`Character::Unresolved` resolution.** A placement whose character had not arrived when staged is resolved at paint
     time. 42 placements on frame 0, and if some resolve to the wrong definition each lands with another's geometry.
  2. **Deep sprite nesting.** `paint_sprite` refuses past depth 8 (`report.recursion_refused`). A deeper chain draws
     nothing where Ruffle draws the leaf.
  3. **The stage-to-canvas transform.** Both are 1:1 here (590x878 stage, 590x878 canvas) so this is the least likely, and
     the `0a1a91b5` dump shows placements landing inside the stage.

Candidate 1 is where the next read should start, and the measurement that would confirm it is a count of how many
placements resolve through the deferred path versus finding their definition directly.
