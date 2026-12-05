# The window says what a movie cannot play

**State:** `held`.

    BAR NAMES THE GAP: "812babff....swf  1 of 41  frame 1 of 12  tick 0  playing  steps 0
                        cannot: font-not-played, protected-no-password, sound-not-played +1"

## The fault

The player showed a blank rectangle and said `playing`. A person had no way to tell **"the renderer is broken"** from
**"this movie states it is protected"** — and the one place that needed the answer was the window itself.

Everything this session learned about *why* files are blank lived in `film`'s JSON and in markdown evidence. Neither is what
somebody looks at while a movie fails to appear.

## The fix

The bar now appends a `cannot:` clause built from two sources the runtime already had and the window never read:

  * `Stage.movie.unsupported` — every tag the reader could not honor, by name (`protected-no-password`, `font-not-played`,
    `sound-carried-mp3-not-decoded`, …)
  * `Stage.machine.refusals` — every action record it could not frame, by code

It is capped at three with `+N` for the rest, because a wall of codes is not a readout.

## A second fault caught while adding it

The first version listed `file-attributes-read` under `cannot:` — and that reason means the tag **was** read and states nothing
this renderer acts on. It is a note, not a limitation.

A list headed "cannot" that contains something it can do is the same fault as a refusal naming the wrong subject. Both are
now filtered (`file-attributes-read`, `end-tag-without-a-stream`), and every remaining item is a real gap:

| reason | what it means |
|---|---|
| `font-not-played` | text tags are read and their glyphs are not drawn |
| `protected-no-password` | the movie states it is protected |
| `sound-not-played` | audio is carried and not decoded |
| `+1` | one more (the MP3 encoding name in this file) |

## Why this matters for the corpus number

`corpus-32-of-41-render.md` records that 32 of 41 paint a picture. What it could not tell a person was what the other 9 need.
Now the window says, per file, on the bar — which is the difference between a measurement and a surface.

## The measurement, per the family rule

The claim here comes from a **window**, not just a test: `PLAY.cmd` on `812babff` opens a live window, prints
`frame 1 of 12  tick 0  playing`, and the bar names four gaps. The test asserts the same string through the same
`bar_readout()` the window draws, so the two cannot drift.

## Verified

    cargo test --release --bin swf-player --features gpui-test-harness   19/19
    devkit-example selftest                                              127/127
    swf-cell-runtime lib tests                                           33/33
    real window on a protected file                                      alive, bar names 4 gaps
