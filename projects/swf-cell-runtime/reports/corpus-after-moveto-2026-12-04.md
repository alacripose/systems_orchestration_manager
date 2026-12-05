# Corpus after the MoveTo fix: 30 of 41 draw, and five files went from blank to real

The owner: *"that is a significant upgrade to the visual quality of the movie. We should now see the current state across
all of the input files."* Measured across all 41, through `devkit-example film`, which drives the same stage the player
window holds.

## The fix that produced it

**A `MoveTo` is absolute, and this renderer was accumulating it.** `cursor = Point::new(cursor.x + dx, cursor.y + dy)` in
`src/shape.rs`, against Ruffle's `cursor = *move_to` in two independent consumers — `calculate_shape_bounds`
(`render/src/shape_utils.rs:76`) and the tessellator (`:435`).

Every contour therefore started wherever the previous contours had drifted to. On `0a1a91b5`, shape 6's loops marched right
without ever returning:

    loop 0     0,0..4320,1845          a real contour
    loop 3     15268,2278..15353       fragments from here
    loop 9     29414,5429..29499       the last, at 2.5x the stage width

After the fix, the same loops all sit inside the shape's own declared bounds:

    loop 1     185,292..4535,1460      was 4125,736..8475,1904
    loop 2     210,647..4255,1775      was 8592,1854..12637,2982
    loop 9     2030,455..2130,525      was 29414,5429..29499,5474

And the picture, band by band, against Ruffle:

    band      1     2     3     4     5     6     7     8
    Ruffle  100%  100%  100%  100%  100%  100%  100%  100%
    before   36%   47%   75%   82%   77%   82%   81%   76%
    after    99%   99%  100%  100%  100%  100%  100%  100%

The owner's verdict on that: *"that is a significant improvement but not all the way there"*. Both halves are right.

## The corpus, measured

Counted after the fix, with the sampling fault corrected (below):

    files that draw a real picture   30 of 41
    files that do not                11

### Files that went from blank to drawing

| file | before | after |
|---|---|---|
| `a7d6844d` | peak 1 | **68727** |
| `f04be388` | peak 0 | **42856** |
| `60688678` | peak 1 | **6689** |
| `b3f23858` | peak 0 | **864** |
| `43cd0f38` | peak 0 | **219** |
| `be1cf62f` | peak 0 | **68** |
| `0ed73643` | peak 0 | **58** |

Seven files changed from "nothing" to a real picture because their contours had been drawn off the stage entirely.

### The 11 that still do not draw

| file | reading | what it is |
|---|---|---|
| `btd5.swf` | `swf-signature-refused` — `"(61"` is not FWS/CWS/ZWS | **not a SWF**: compressed or encrypted, refusing is correct |
| `AirLoader.swf` ×2 | 0 placements | places nothing; a loader that fetches its own content |
| `ce85a2dc` | 1 placement → placeholder | a loader stub whose content arrives later |
| `918c274d`, `dc016cc7` | 60 shapes, 60 bitmap fills, **0 images held** | references bitmaps the file does not contain; the legacy importer sees the same `shapes 60, images 0` |
| `MSA2 Rainbow` | 484 images, 20 frames, peak 1 | mixed; never rises above one colour |
| `2bb0165d`, `39b85a97`, `812babff`, `ba06505c` | peak 1 over 3f, 434f, 12f, 44f | flat films, not yet examined individually |

Six of those eleven have an identified non-fault cause. Five are genuinely open.

## The instrument fault found while sweeping

The first sweep reported `f04be388` with `colours 42856` and `peak_colours 204` — a **peak lower than the settled frame**,
which is arithmetically impossible for a maximum over a set containing that frame.

The cause: sampling was gated on `stage.showing % stride == 0`, a condition on the FRAME NUMBER. A movie whose playhead
jumps — a `goto`, a loop, a script — can step over every multiple in the run, so the peak came from whatever frames it
happened to land on. Fixed to sample every `stride`th TICK, which does not depend on where the playhead goes, and the
invariant now raises the peak to the settled value so an impossible number cannot be printed again.

That is the eighth instrument fault in this session. It was caught by the report contradicting itself, which is the only
cheap detector this project has: **a measurement that cannot be true is a fault in the instrument, not a discovery about
the file.**

## Where the remaining gap is

The owner says significant but not complete, and the numbers agree — mine reaches 99-100% band coverage like Ruffle but with
**17872 colours against Ruffle's 5708**, roughly three times as many. More colours in the same area is not more picture; it
is evidence of dithering, double-drawn edges, or fills painted over each other where Ruffle paints one. That is the next
thing to read, and it is a code question about fill order and winding, not a frame measurement.
