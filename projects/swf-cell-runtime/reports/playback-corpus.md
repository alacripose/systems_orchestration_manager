# Playback across the `input/` family corpus

One sweep of every SWF the family project carries, through the nvbridge-backed product path
(`swf_cell_runtime::play`), so a probe's answer and a person's run are the same run.

This file is regenerated from the sweep it describes. The sweep recorded here ran on build
`swf-cell-runtime src 9a221daa73c20169`; every receipt named below carries that same `build`
field, so no row rests on a log from another tree.

## How it was measured

```
cargo build --bins --offline
swf-play-progress.exe input/<file> 24 reports/playback-progress/<slug>-cap24.json <frames-dir>
```

39 files: `input/*.swf`. (`input/BTD5Dfree/` holds asset directories and a readme, no `.swf`.)

`24` is a **frame cap**, and the only bound the probe applies: it is the third argument, passed to
`play(..., Some(cap))` and recorded in each receipt as `frame_cap: 24`. The probe has no
instruction cap, no per-record cap and no total-instruction budget — instruction counts are whatever
the movie's own records execute inside those 24 frames.

Exit 0 = the frames differ from one another (observable playback). Exit 1 = the probe painted the frames and every painted frame is the same image. Exit 2 = a refusal.

No file exits 2.

**Result: 39 files — 14 play with distinct frames, 25 paint one image, 0 refuse.**

## The rows

| file | exit | frames / distinct images | instructions | refused records |
| --- | --- | --- | --- | --- |
| 0a1a91b5f7d371e5326472cfbcbcdef9.swf | 0 | 24 / 24 | 0 | 0 |
| 0a91a1ee056bdc9f94e1772832e470ee.swf | 1 | 24 / 1 | 0 | 0 |
| 0ed73643b6a75d2701913871b4c6bc39.swf | 1 | 1 / 1 | 0 | 0 |
| 0f7f17b06a21fbe58148c329972b3a45.swf | 1 | 3 / 1 | 5 | 1 |
| 157c7a71ae4a32cc785b623a13d61027.swf | 0 | 3 / 3 | 0 | 0 |
| 2bb0165d905cc6d01fa4587c7979c3f9.swf | 1 | 3 / 1 | 0 | 0 |
| 39b85a9795b393e8af259fecbe1df019.swf | 1 | 1 / 1 | 2 | 0 |
| 43cd0f38320fee7b525b810fd75611ce.swf | 0 | 24 / 2 | 0 | 0 |
| 44a5c0896c8c1bc31fd437395e39aa76.swf | 0 | 24 / 24 | 0 | 0 |
| 44b70fc2eb4144f0cb59cf31941b7502.swf | 1 | 1 / 1 | 0 | 0 |
| 49dce3465e844102d7be707238667a65.swf | 1 | 24 / 1 | 1 | 1 |
| 5c070e95017987e0c087f221478982cf.swf | 0 | 24 / 22 | 9 | 6 |
| 60688678aba6b6686b1e84c9d5311683.swf | 1 | 24 / 1 | 0 | 0 |
| 695f50aa881e7e903d32300a4d5526d3.swf | 1 | 24 / 1 | 0 | 0 |
| 7793ee01841011d13d68917ec4db94ef.swf | 0 | 2 / 2 | 3 | 1 |
| 805f98ca1db9ebbff8aa95849cdff02e.swf | 1 | 24 / 1 | 0 | 0 |
| 812babff390c558f3520d3d2343cd39c.swf | 0 | 12 / 3 | 5 | 2 |
| 918c274df4f905def24a7a6ad8c8d269.swf | 1 | 24 / 1 | 0 | 0 |
| 9a1a10cb32ea8b4cbd33d9dc0f9dace7.swf | 1 | 24 / 1 | 0 | 0 |
| AirLoader.swf | 1 | 1 / 1 | 0 | 0 |
| MSA2 Rainbow.swf | 0 | 20 / 3 | 0 | 0 |
| a7d6844d168ef40a1fbc8c7f2c4ba7c9.swf | 1 | 24 / 1 | 0 | 0 |
| ae72508f0784abc7288d18613f51a78c.swf | 1 | 24 / 1 | 0 | 0 |
| af489ca82c981af9d767986c8b09a450.swf | 1 | 10 / 1 | 9 | 9 |
| b3f238587a2c64e5d38971c66ab21262.swf | 0 | 2 / 2 | 3 | 1 |
| ba06505c56125d3ab6ccfff0cb536b35.swf | 1 | 24 / 1 | 0 | 0 |
| be1cf62fa5a70fca41d8546c33ee324d.swf | 1 | 1 / 1 | 2 | 0 |
| caf0a0f92f7ceb3e6d2ab4e2319370cd.swf | 1 | 24 / 1 | 0 | 0 |
| ce85a2dc5abd180b708bf9df76676587.swf | 1 | 24 / 1 | 0 | 0 |
| d250b53dd3308ac483905dbaa8188558.swf | 1 | 24 / 1 | 1 | 1 |
| dc016cc7411ee803c0feb8c8a4148fdd.swf | 1 | 24 / 1 | 0 | 0 |
| e8e36f4f84b4a5868aefff85faacfdc7.swf | 1 | 24 / 1 | 0 | 0 |
| e9ca61e108a6050cfa9afc9c70d662d7.swf | 1 | 4 / 1 | 3 | 0 |
| f04be388ddd8898797dc01cbdccc464e.swf | 0 | 24 / 4 | 7 | 4 |
| f87bbefde1ca34eac0cc6f62265206d6.swf | 1 | 9 / 1 | 3 | 3 |
| swf1.swf | 0 | 12 / 5 | 84 | 0 |
| swf2.swf | 0 | 12 / 5 | 61 | 0 |
| swf3.swf | 0 | 12 / 4 | 0 | 0 |
| swf4.swf | 0 | 12 / 2 | 0 | 0 |

The aggregate is `reports/playback-progress/corpus-cap24.log` (exit, file, summary per line); the
per-file frame digests are `reports/playback-progress/digests-cap24.tsv`.

## Still unplayed: the 25 one-image files

Each paints, and every painted frame is the same image, so nothing advances on screen. The
instruction and refusal counts are that file's own, from its receipt:

| file | frames | instructions | refused records | what the count says |
| --- | --- | --- | --- | --- |
| 0a91a1ee056bdc9f94e1772832e470ee.swf | 24 | 0 | 0 | no script at all: the movie is static by construction |
| 0ed73643b6a75d2701913871b4c6bc39.swf | 1 | 0 | 0 | one declared frame; nothing to advance to |
| 0f7f17b06a21fbe58148c329972b3a45.swf | 3 | 5 | 1 | a record refuses after 5 instructions |
| 2bb0165d905cc6d01fa4587c7979c3f9.swf | 3 | 0 | 0 | no script |
| 39b85a9795b393e8af259fecbe1df019.swf | 1 | 2 | 0 | one frame, 2 instructions |
| 44b70fc2eb4144f0cb59cf31941b7502.swf | 1 | 0 | 0 | one frame, no script |
| 49dce3465e844102d7be707238667a65.swf | 24 | 1 | 1 | first record refuses immediately |
| 60688678aba6b6686b1e84c9d5311683.swf | 24 | 0 | 0 | no script |
| 695f50aa881e7e903d32300a4d5526d3.swf | 24 | 0 | 0 | no script |
| 805f98ca1db9ebbff8aa95849cdff02e.swf | 24 | 0 | 0 | no script |
| 918c274df4f905def24a7a6ad8c8d269.swf | 24 | 0 | 0 | no script |
| 9a1a10cb32ea8b4cbd33d9dc0f9dace7.swf | 24 | 0 | 0 | no script |
| AirLoader.swf | 1 | 0 | 0 | one declared frame, no script |
| a7d6844d168ef40a1fbc8c7f2c4ba7c9.swf | 24 | 0 | 0 | no script (3 tag variants, same image) |
| ae72508f0784abc7288d18613f51a78c.swf | 24 | 0 | 0 | no script (3 tag variants, same image) |
| af489ca82c981af9d767986c8b09a450.swf | 10 | 9 | 9 | nine records, each refusing at its first instruction |
| ba06505c56125d3ab6ccfff0cb536b35.swf | 24 | 0 | 0 | no script |
| be1cf62fa5a70fca41d8546c33ee324d.swf | 1 | 2 | 0 | one frame, 2 instructions |
| caf0a0f92f7ceb3e6d2ab4e2319370cd.swf | 24 | 0 | 0 | no script |
| ce85a2dc5abd180b708bf9df76676587.swf | 24 | 0 | 0 | no script |
| d250b53dd3308ac483905dbaa8188558.swf | 24 | 1 | 1 | first record refuses immediately |
| dc016cc7411ee803c0feb8c8a4148fdd.swf | 24 | 0 | 0 | no script |
| e8e36f4f84b4a5868aefff85faacfdc7.swf | 24 | 0 | 0 | no script |
| e9ca61e108a6050cfa9afc9c70d662d7.swf | 4 | 3 | 0 | 3 instructions, no frame-changing effect |
| f87bbefde1ca34eac0cc6f62265206d6.swf | 9 | 3 | 3 | three records, each refusing |

**No file refuses outright** (exit 2): every refusal is scoped to a record, and the movie still
paints. The "what the count says" column is a reading of that file's own numbers, not a claim about
its content beyond `instructions 0` = no record executed.

## `swf1.swf`: the target movie plays

`frames 12, distinct images 5, distinct tag counts 4, instructions 84, refused records 0`,
`progressed true`; 12 PNGs written, 5 distinct frame digests. Every one of its frame records runs
its full program: the record is `define-function(34) push(3) push(5) push(13) call-function(0)
add-2 define-local end`, and the 34-byte definition carries a 27-byte body, which executes on the
call — so a record that used to stop at the call now runs 14 instructions.

## `swf2.swf`: 61 instructions, and why this is the correct number

`frames 12, distinct images 5, distinct tag counts 4, instructions 61, refused records 0`, exit 0.
Its receipt's per-record executed counts are `13, 3, 13, 13, 3, 3, 13` (init record, frames
0/3/4/9/10/11) = 61.

Its frame-0 record is **the same program as swf1's**, byte for byte except the body length:

```
[5] 0x9b define-function   payload 48 bytes
[6] 0x96 push              payload  3 bytes
[7] 0x96 push              payload  5 bytes
[8] 0x96 push              payload 13 bytes
[9] 0x3d call-function     payload  0 bytes
[10] 0x47 add-2
[11] 0x3c define-local
[12] 0x00 end
```

so its calls are genuine AVM1 calls and must execute. The spec (`ActionCallFunction`: pops the
function name, then `numArgs`, then the arguments) and ruffle's `action_call_function` (pops
`fn_name_value` first, then `num_args`) agree on the order, and the record pushes name/count/args in
exactly that order — a 10-character name (13-byte push) on top of the count (5-byte integer push),
with a 3-byte empty-string push left below it as the record's own stack value.

**History of this number, because two older figures are still visible in receipts and logs:**

| figure | what wrote it | state of that tree |
| --- | --- | --- |
| 29 instructions / 4 refusals | a probe receipt from this pass's intermediate build | `0x3d` was reading a payload that these records do not have, so it refused 4 calls and each refusal ended that program early. Not a baseline; a regression. Reproduced by no tree that still exists, and overwritten at the same receipt path by the probe's one-receipt-per-(file, cap) rule. |
| 45 instructions / 0 refusals | the previous `corpus-cap24.log` line for swf2 (that log carries no build id, so it names no tree that can be re-run) | consistent with the definition being registered while its body did not run: 61 − 45 = 16, and the programs that call the function are exactly the four 13-instruction recordings above, so 4 × 4 instructions each is the whole gap. This is an arithmetic reconstruction from the current receipt, not a re-run of that tree. |
| 61 instructions / 0 refusals | this sweep, build `9a221daa…` | the `0x9b` payload now carries its body, so each called program runs 13 instructions (8 record + 5 body) instead of 9 |

The 29 figure is **not** a capped measurement: the probe's only cap is `frame_cap: 24`, identical in
every receipt, and no instruction or record cap exists in `probes/play_progress.rs`. It cannot be
reproduced because the arm that produced it was wrong and is gone; 61 is what the same command
produces on the tree this report names.

## One-frame files

`AirLoader.swf` declares one frame in its header; a one-frame movie has no second frame to advance
to, and the probe paints it (`frames 1`). `0ed73643…`, `39b85a97…`, `44b70fc2…` and `be1cf62f…` are
the same case at 1 frame.