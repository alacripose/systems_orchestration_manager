# Bitmap fills that name no held image: 164 loops across 8 files

Measured across the whole corpus (41 `.swf` under `input/`), not one file.

## What the sweep found

`probes/id_mismatch.rs` compares the bitmap id each fill names against the image ids the renderer holds:

    file                                              loops on a dangling bitmap fill
    918c274df4f905def24a7a6ad8c8d269.swf              60
    dc016cc7411ee803c0feb8c8a4148fdd.swf              60
    ae72508f0784abc7288d18613f51a78c.swf              22
    f04be388ddd8898797dc01cbdccc464e.swf               9
    swf4.swf                                           7
    swf2.swf                                           3
    b3f238587a2c64e5d38971c66ab21262.swf               2
    39b85a9795b393e8af259fecbe1df019.swf               1
    ------------------------------------------------------------------
    TOTAL                                            164

A loop attached to a fill whose bitmap resolves to nothing is a **region the painter cannot fill**: the shape is there and
the paint is not. That is the collapse the owner described, and 164 of them across 8 files is a corpus-wide defect rather
than one file's quirk.

## The two cases, which need different fixes

**Case 1 — the sentinel `65535`.** 21 of 41 files name a bitmap id of `65535` (`0xFFFF`) somewhere in their fill arrays, and
in `caf0a0f9`, `swf1` and `MSA2 Rainbow` that is the only dangling value. `0xFFFF` is not an image id; it is what an
unread or unused style slot contains. A style nothing reads is harmless bookkeeping.

**Case 2 — real ids that are not held.** `f04be388` names ids `1008` and `1013` that no `DefineBits` in the file provides,
and 9 of its loops hang off them. This is the case that matters: the file states a picture, the id names something real,
and the renderer does not hold it.

## Where the investigation stands

**I did not fix this round, and the fix is not identified.** What is established:

  * The align after a bitmap fill's matrix — which this reader added on top of Ruffle's two-field branch — was **removed**
    because Ruffle has none (`ruffle/swf/src/shapes/read.rs:124`, and its `read_matrix` at `swf/src/read.rs:727` does not
    align). That removal did **not** change the `65535` count, so the align was not its cause.
  * 30/30 lib tests pass with the align removed.
  * The id read itself is `word(bits, "fill-bitmap-id")?` — an aligned `read_u16`, the same two bytes Ruffle reads.
  * `caf0a0f92f7ceb3e6d2ab4e2319370cd.swf` — the reveal-animation file the owner named — is **not** in the 164-loop list.
    Its 27 phantom fills are unused slots, so **the black it draws has a different cause and is still open.**

## What must not be claimed

  * That the 164 loops are now fixed. They are not; they are counted.
  * That the reveal animation's black is this fault. It is not on the list, and its cause is unidentified.
  * That removing the align changed anything downstream. Measured: the `65535` count is identical before and after.

## Why the corpus sweep is the point

The owner: *"make sure you're measuring against all of the files"*. One file suggested a quirk of that file. The sweep shows
a fifth of the corpus is affected, which changes the priority from "one film looks wrong" to "a fifth of the collection
draws regions with no paint", and it removes `caf0a0f9` from the suspect list so its black is looked for elsewhere instead
of being explained away by a cause it does not share.
