# Seven copies of one scan, and two files no test could see

**State:** `held`.

    before: BAR READOUT list="no file open  39 listed  ..."
    after:  BAR READOUT list="no file open  41 listed  ..."
            BAR READOUT open="0a1a91b5....swf  1 of 41  ..."

## The fault

The player's `find_reels` walks the corpus **recursively** and finds **41** `.swf` files. Every test built its own scan —
**non-recursively** — and found **39**. So two files were invisible to every measurement this session made:

    input/BTD5Dfree/Bloons TD 5 Deluxe/AirLoader.swf
    input/BTD5Dfree/Bloons TD 5 Deluxe/assets/btd5.swf

The window listed them; no test ever saw them. Worse, the tests were asserting against a corpus the player never shows,
which is the same class of error as measuring a stale binary — a measurement of something other than the subject.

## Seven copies is the rule of three, four times over

`read_dir` appeared **7 times**: once in the player and **six times in the test file**, each a hand-rolled copy of the same walk with the same extension filter. That is exactly what the rule of three exists to stop. And the copies had already drifted in the one way that mattered — recursion.

They now all call `Player::find_reels`, which is the player's own scan, made `pub` for the purpose. A test that scans files
differently from the window is a test that can pass while the window is broken.

## Why this was invisible until now

Every previous test picked `reels[0]` or the last reel.

And both of those are at the **top level**, where the two scans agree.

The difference only shows in the COUNT and in whether a nested file can be reached by stepping — which is exactly what the bar readout began reporting this session.

One honest readout surfaced a defect that six passing click tests had been sitting on.

## What the readout proves now

    open="0a1a91b5....swf  1 of 41  frame 2 of 108  tick 1  playing"
    list="no file open  41 listed  click a row, or n / p then enter"

41 in both, and the movie's own frame counter appears only when a movie is open.

## Verified

    cargo test --release --bin swf-player --features gpui-test-harness   14/14
    cargo test --release --bin swf-player                                5/5
    devkit-example selftest                                              127/127
    PLAY.cmd                                                             opens the list, CPU 0.69s