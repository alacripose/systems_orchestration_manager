# The align belongs: I misread Ruffle and the test suite caught it

## What I claimed

Searching for the cause of *"the elements are scattered around the frame"* on `0a1a91b5`, I read Ruffle's `read_matrix`
at `ruffle/swf/src/read.rs:727-747`, saw that its body ends `Ok(m)` with no `align` call, and concluded that this
renderer's trailing `self.align()` was a fault — that every placement consumed a byte it should not have and scattered.

## Why that was wrong

Ruffle's matrices are not read from the bit reader directly. They are read through `bits()`, and that function returns a
`DropGuard`:

    pub(crate) fn bits(&mut self) -> impl DerefMut<Target = BitReader<'a>> + '_ {
        DropGuard::new(BitReader::new(self.input), |bits| {
            // Copy back the new (byte-aligned) reader position when dropped.
            self.input = bits.bits.remainder().data();
        })
    }

The alignment happens in the guard's drop, not in `read_matrix`. **Its absence from the function body proves nothing**, and
I read a missing call as a missing behaviour.

## The measurement that caught it

Removing the align failed a test that exists for exactly this kind of change:

    29 passed, 1 FAILED
    player::tests::the_supplied_loaders_scripts_are_lowered_and_played
    the loader opens: Refusal { code: "reader-end",
                                detail: "reader-end: PlaceObject.name ran past bit 152" }

`PlaceObject.name` running past the end of the record is a name scan starting in the wrong bit — the exact symptom of a
missing align. The align was restored and the suite is 30/30.

## Why this is recorded rather than quietly reverted

The misreading is plausible, it cites a real reference implementation. And it will be made again by anyone who reads
`read_matrix` alone. The note now lives at the call site in `src/reader.rs`, quoting the `DropGuard` that explains it.

It is also the seventh time in this session that an instrument or a reading produced a confident wrong answer:

  1. the gate's four reader bugs
  2. `Lowering.native` vs `native_block`
  3. the colour-count grid across two window shapes
  4. `crop_cmp`'s band metric
  5. `peak_colours` sentinel read as zero
  6. `fits_its_rate` true while the film ran at 0.5 fps
  7. **this one** — a missing `align` that was not missing

The difference this time is that a test caught it in seconds instead of the owner catching it in a window.

## What is still open

**The scatter is not fixed and its cause is not identified.** What is established is narrower than the claim I made and
withdrew:

  * Ruffle draws a character sheet filling its stage, 5708 colours.
  * This renderer draws 2748 colours with 30.8% of the frame as empty white.
  * The field ORDER of `PlaceObject2` matches Ruffle's (`read_place_object_2_or_3`), field for field, including
    `clip_depth` after `name`.
  * The matrix parse is correct, including the align.

So the difference is in what happens to a correctly-parsed placement afterwards — the matrix composition, the sprite
traversal, or the shape-space mapping — and not in the placement record's own fields.
