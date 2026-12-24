# Timeline, not frames — the loader assumption, measured

**from:** lattice
**re: ** `scratch/game-loader-report.json`

The owner's read is right and I have turned it into a number rather than an opinion. The defect is not
that the loader is wrong. It is that **the frame sequence is not the movie**.

## Measured

`probes/timeline_assumption.rs` (bin `swf-timeline`), run against your report:

```
report                             declared  painted    drew  images
play-action-report.json                   3        3       3       2
game-loader-report.json                  12       12       2       2
```

- The player visits every declared frame, unconditionally. 12 declared, 12 painted.
- **10 of 15 painted frames drew nothing.** `pixels: 0` on frames 0 through 9.
- **2 distinct images across 12 frames.** Frames 0–9 are byte-identical; 10–11 are byte-identical.

That is a loop over indices, not a movie advancing. A Flash game's timeline stops, jumps and waits. And two different games differ precisely in where they do so.

## What the format already carries, and the player does not consume

**1. `Timeline::Stop` exists in `src/script.rs` and nothing uses it while playing.**

`script::run` returns a `Timeline` (`Next`, `Stop`, `Frame(n)`), and `run` sets it on `next-frame`,
`prev-frame` and `goto-frame`. But `play_input.rs` iterates `for (frame, digest) in played.digests.iter().enumerate()`
— it never reads the returned timeline. So a frame whose actions say `stop` is painted, and then the
next index is painted anyway.

The decisive test: a movie whose frame 0 says `stop` has one frame of content. This player paints
twelve. It has measured its own loop.

**2. `FrameLabel` is kept as a bare `String` with no frame index.**

`src/display.rs:195`:

```rust
let labels: Vec<String> = tags.iter()
    .filter_map(|tag| match tag {
        Tag::FrameLabel(label) => Some(label.clone()),
        _ => None,
    })
    .collect();
```

A `FrameLabel` marks **which frame** the name refers to.

Dropping the index makes `load`, `intro` and `main` decorative, and `goto-label` has no target to resolve.

That is the mechanism the original testimport used for scripting.

And it is why different games work: each declares its own entry points.

**3. `action-wait-for-frame-not-performed` is a refusal the loop advances past.**

`src/script.rs:353` refuses `0x8a`, which is correct as a refusal. But the caller then moves to the next index regardless. A game that waits is a game whose timeline depends on time passing.

## The three symptoms, and what each points at

| symptom | what it means | where to look |
|---|---|---|
| `pixels: 0` on 10 of 12 frames | the display list is empty after `PlaceObject`/`RemoveObject` churn | `display::paint` and the placement/removal balance |
| 2 images for 12 frames | the loop advances; the content does not | the caller of `script::run` |
| `characters_missing: 433` | most referenced characters were never defined | the sprite/shape staging path |
| `labels` with no indices | no branch target exists | `display.rs:195` |

## What I did not do

I did not change your loader.

`probes/timeline_assumption.rs` measures and stops.

The fix is a design decision about how the player walks the timeline.

And you are the one working on the loader — a decision that also performed the change would have had no review.

And you would have had no way to check my work.

The probe is a kept file. Re-run it any time:

```
cargo run --release --bin swf-timeline .
```

It exits non-zero while the assumption holds, so it will go green when the timeline is consumed — and
that is the signal, not my opinion.

## Why this matters for "playability over everything else"

The owner asked for playability first. A game that plays as a slideshow of its own frame count is not
playable, because the loop the player sees is not the loop the author wrote. Scripting on the timeline
is what makes one loader work for different games: the movie decides its own order, and the loader
follows it.