# Protect is named, and the crate builds again

**State:** `held`.

    cargo test --release --lib        33/33
    devkit-example selftest           127/127
    cargo test --release --bin swf-player --features gpui-test-harness   18/18

## Why four of the eight blanks are blank: they say so. And we were not listening

`Protect` (tag 24) is a tag a protected SWF writes about itself. It used to fall through to `other => Tag::Unknown(24)` —
the anonymous bucket — so a protected movie was indistinguishable from a movie full of tags this crate had never heard of.

Measured, with the decoded tag streams of all eight files that paint one colour:

| file | cause the tags name |
|---|---|
| `39b85a97` | **PROTECT** + video |
| `812babff` | **PROTECT** |
| `918c274d` | **PROTECT** |
| `dc016cc7` | **PROTECT** |
| `ce85a2dc` | video only (`DefineVideoStream`/`VideoFrame`, no shapes, no bitmaps) |
| `2bb0165d` | AS3 only (`DoABC`, no AVM1 script) |

Four of six are protected. Naming the tag is the difference between *"blank and I do not know why"* and *"blank because it
states it is protected"* — and the password form gets its own name:

    protected-no-password      (empty body)
    protected-with-password    (two null bytes, then a name)

Ruffle reads the same tag into `Tag::Protect(Option<String>)` (`swf/src/read.rs:622-629`), which is where the two forms are
taken from.

It is `Unsupported` rather than a refusal: a protected SWF still opens and still plays. What the flag buys is a stated cause.

## The crate did not build at all, and that is the bigger finding

`Cargo.toml` declared two probe binaries at paths that had no file:

    [[bin]] name = "swf-advance-cmp"   path = "probes/advance_cmp.rs"    <- absent
    [[bin]] name = "swf-shape-extent"  path = "probes/shape_extent.rs"   <- absent

Every `cargo build` in this project failed on target resolution before compiling a line:

    error: can't find bin `swf-advance-cmp` at path `probes/advance_cmp.rs`

Neither file appears anywhere in the git history, so they were declared and never written. **A declaration with no file is
worse than no declaration**, because the error names the declaration instead of the missing work.

Both are now written and build:

  * `probes/advance_cmp.rs` — walks two movies one advance at a time and reports the first step where their `showing` or
    painted colour count differs. This is the shape the family's version comparison needs: *"Frames are game states"*. So the
    question is whether the same input reaches the same states, not how many frames there are.
  * `probes/shape_extent.rs` — per frame, the colour count, the dominant colour's share. And the share that is not the
    background. It tells "nothing is placed" apart from "things are placed off-stage", which are identical from outside.

Three further probes then failed to compile because `Character` had gained a `Mask` variant since they were written
(`where_content_dies.rs`, `scatter_probe.rs`, `tag_census.rs`). All three now have a `Mask` arm with its own counter, because a
mask draws nothing itself — folding it into `shape` would inflate the shape count in exactly the frames where nothing is
visible, which is the case those probes exist to diagnose.

## Two fixtures, both wrong, both in the same test

The `Protect` test failed twice before it asserted anything, and both failures were the fixture's:

| fixture | what happened |
|---|---|
| RECT `0b0001_1000`, one byte | `0x18 >> 3 == 3`, so `nbits = 3` needs **3** bytes; the RECT ate the frame rate and count and the tag header read as `code 0, length 6` — an End tag |
| RECT `0b0001_1000, 0x00`, two bytes | still `nbits = 3`. So one byte short in the other direction |

`nbits = 0` is one byte and needs no field bits. That is the fourth and fifth time in this session that a fixture encoded the
fault it was meant to catch — the pattern is consistent enough to be the standing hazard of working on a parser.
