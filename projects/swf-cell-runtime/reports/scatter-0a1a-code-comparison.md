# `0a1a91b5` scatter: one real fix, and the fault is still not identified

The owner, in a window: *"the elements are scattered around the frame"* — then, when I started measuring rendered pixels
instead of code: *"you're measuring frames instead of code"*. Both were right.

## The code comparison, which is what should have come first

`PlaceObject2`, field by field, against Ruffle's `read_place_object_2_or_3` (`ruffle/swf/src/read.rs:1178`):

| field | Ruffle | this renderer | verdict |
|---|---|---|---|
| flags | `u8` for v2, `u16` for v3 | same | agrees |
| depth | `u16` | same | agrees |
| class name | v3 only, after depth | same | agrees |
| action | `Place` / `Replace` / `Modify` from Move+HasCharacter | `moved` + `character` | **semantically equivalent** — `moved` with a character updates in place, which is `Replace` |
| matrix | `read_matrix` | `read_matrix` | agrees, **including the trailing align** |
| colour transform | `read_color_transform(true)` | same, with the trailing `align()` | agrees |
| ratio | `u16` | same | agrees |
| name | `read_str()` | NUL scan | agrees |
| clip depth | `u16` after name | same | agrees |

Matrix composition also agrees: Ruffle's `impl Mul for Matrix` computes `a = self.a*rhs.a + self.c*rhs.b`, which is
"rhs first, then self", and this renderer's `placement.matrix.then(outer)` is the same composition.

**So the placement record and its matrix maths are not the fault.**

## The one real fault found and fixed

    let index = lanes.get(&id).copied().unwrap_or(clock);
    let frame = &sprite.frames[index.min(sprite.frames.len() - 1)];

A sprite with no lane fell back to the **movie's frame number** and then clamped to its own length, which pins any sprite
shorter than the movie to its **last** frame from the first tick onward. Ruffle keeps a per-object `current_frame` and
evaluates each child against its own. Fixed to fall back to frame 0 — the state a freshly instantiated clip is in — which
is a real correction regardless of this file.

**It did not change `0a1a91b5`.** Measured: the rendered frame is byte-identical before and after (`sha256 600a87e2...`
both times), so this file's placements are not sprites and its scatter has another cause.

## The align, which I got wrong

I removed the matrix's trailing `align()` believing Ruffle did not have one, because `read_matrix`'s body at
`ruffle/swf/src/read.rs:727-747` ends `Ok(m)` with no align. That reading was wrong: Ruffle reads matrices through
`bits()`, which returns a `DropGuard` that records *"Copy back the new (byte-aligned) reader position"* on drop. The align
is in the guard.

Measured, removing it broke the reader — `the_supplied_loaders_scripts_are_lowered_and_played` failed with
`reader-end: PlaceObject.name ran past bit 152`. Restored, 30/30 pass. Recorded in `matrix-align-belongs.md`.

## What is established about this file, and what is not

**Established by measurement:**

    Ruffle      606x941   5708 colours   a character sheet filling the stage
    this build  590x878  11578 colours   30.8% of the frame is empty white

Different pictures, and the difference is not in the placement record or in the matrix composition.

**Not established:** which component produces it. The remaining candidates, in the order they should be checked:

  1. **Shape-space mapping.** A shape's own points may carry an offset that this renderer does not subtract, which would
     displace every shape by its own amount — the signature of scatter rather than of a whole-picture offset.
  2. **Character-instance state.** A character placed at several depths shares one shape in this renderer; Ruffle
     instantiates a display object per placement. If two placements of one character differ only by matrix, that is fine,
     but any per-instance state (ratio, colour transform) is not modelled.
  3. **`DefineShape3`/`4` bounds.** This file is `DefineShape3`; a wrong bounds read displaces rather than deforms.

## The instrument lesson, again

The stills I kept producing were the wrong instrument for this question — that is what the owner meant. Two consecutive
frames were visually "an image", three colour counts said "healthy", and none of it located a fault, because the question
is *"does this match the reference implementation"* and the answer lives in the code diff, not in a histogram.
