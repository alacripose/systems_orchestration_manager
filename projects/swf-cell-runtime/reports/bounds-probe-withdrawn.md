# The bounds probe was measuring the wrong thing, and it is withdrawn

## What I reported, and why it was wrong

I built `probes/shape_bounds_cmp.rs` to test whether each shape's points fall inside the `RECT` its record declares, and it
reported:

    shapes checked                                  94
    shapes whose points fall OUTSIDE their bounds   86

That looks like the scatter: a per-shape offset displaces every element by its own amount. It is not that.

**Two facts kill it, and both were one grep away.**

First, Ruffle does not trust the declared bounds either.

`calculate_shape_bounds` (`ruffle/render/src/shape_utils.rs:64`) walks every `StyleChange` move and every edge, accumulating a cursor.

And builds the bounds from the geometry it actually reads.

Points exceeding the declared `RECT` is **expected** in a well-formed file.

So "outside its bounds" is not a symptom of anything.

Second, and decisively: **`shape.bounds` is never read by this renderer's painter.**

    Select-String -Path src\raster.rs,src\display.rs,src\stage_live.rs -Pattern "\.bounds"
    (no output)

Nothing in the paint path consults it. A value that no code reads cannot displace anything. So even if all 94 shapes disagreed with their declared bounds it would change not one pixel.

## The fault this record is actually about

I had been told, in the plainest terms, *"don't stop here you're measuring frames instead of code"*.

I then wrote a probe that measured a *parsed value* instead of the code that consumes it — the same error one level up.

The question is not "does this number look wrong", it is **"is this number used"**.

And that question is answered by reading the consumer, not by measuring the producer.

The check that would have caught it before the file was written: grep for the value's readers. For `shape.bounds` that
returns nothing, and one command would have saved the whole probe.

## Withdrawn

The claim *"86 of 94 shapes draw outside the bounds they state. So this is the fault to chase"* is withdrawn in full.

No change was made to the renderer on the strength of it.

So nothing needs reverting — the probe stays as evidence of the method failing, because a probe is never deleted.

## Where the scatter search stands

Established by comparison with the reference implementation:

  * `PlaceObject2` field order matches Ruffle's, field for field, including `clip_depth` after `name`.
  * The matrix parse matches, including the trailing byte-align (which I removed once, wrongly, and the test suite caught).
  * Matrix composition matches: this renderer's `placement.matrix.then(outer)` is Ruffle's `outer * child`.
  * `shape.bounds` is not consulted by the painter, and Ruffle recomputes bounds from the records anyway.

So the scatter is **not** in the placement record, the matrix, the declared bounds, or the composition order. The remaining
candidates are the ones that touch per-shape geometry after parsing:

  1. **The loop point buffer.** Every contour appends into one shared point vector; if contours from one shape leak into
     another, elements appear in each other's regions — the literal shape of scatter.
  2. **`newstyles` layer boundaries.** A restatement starts a new layer and restarts fill indices; a loop closed against the
     wrong style layer would paint the wrong region.
  3. **Sprite lane state.** Fixed this round for the no-lane case; unchanged on this file, so not this file's cause, but
     the mechanism is real.

Candidate 1 is the one to read next, and it is a code read rather than a probe.