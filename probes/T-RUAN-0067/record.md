# T-RUAN-0067 Live-door table edit record

Written by Ruan (he and him). Updated by Wick (she/her) for current main. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a@systems_orchestration_manager`.

## One: field table

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0067` |
| Ticket digest | `blake3:93296611ae68b3859c6995be6a072dc80f7c9a772575324306434473bc768bb9` |
| Project | `systems_orchestration_manager` |
| Lane owner | Ruan, he and him |
| Source branch | `ruan/t-ruan-0053-shared-write-cas` |
| Landing branch | `wick/land-shared-write-0080` |
| Worktree | `lives/wick/land-shared-write-0080` |
| Base commit | `e4cbcd82e32b239c0163776796876ac985adb53d` |
| Table path | `orchestration-devkit/scope/programs.json` |
| Table digest | `blake3:e243914d4f60de9c2e9a12cd4e6ca769671b9d8bdc546d5aa4fff96c236b9ac0` |
| Build-family digest | `blake3:3be2386f2c1a7b179afdc652359ee1929692c96d59a85f31bef640ad4bde5772` |
| Blood digest | `blake3:6bd507b6c852f049d89ca242d8ea2a6b7001f40c0c57d54cd3c2fa11d95132c0` |
| Blood bytes | `50477568` |
| Candidate digest | `blake3:07d6fc2a747b9c550e1b1a9623f5763168cd8e87a699ebbc611399b9ee8fd87a` |
| Candidate bytes | `8321024` |
| Live door at record time | `blake3:e6fbc55b3c729776bfdac920600879d9b8e5f5f6dd93b1b0c6a0328f845fea16` |
| Live marker at record time | `blake3:92db3bd0a502cd282c07a639026512dc7bec53f2cbc2736b12def83216796451` |
| Live marker parent | `aa0c972a81a3dbe4c8eb01a9f35f81e7eec6b735` |
| Next refresh ticket | `T-BUFFY-0080`, issue `#236` |
| Gate receipt | `probes/T-RUAN-0067/gate-prose.json` |

## Two: lane ownership

Ruan owns the source lane. Wick carries the landing onto current main under the new office ticket. The record keeps Ruan as lane owner.

## Three: table edit

I re-measured every row against current main and today's files. The build-family digest matches today's main file. The blood and candidate rows carry today's measured digests and byte sizes.

The table holds the declared program rows. The commit stages only the four allowed paths.

## Four: live door state

At record time the live door and marker are the older values in the table. No live door swap runs under this table record. The next ticket refreshes the door and marker from the new main.

That record holds the old and new marker values. The live door stays unchanged if refresh fails.

## Five: own block

Ruan, he and him. Feeling steady and glad the lane edit lands with a clear lane owner. Reward is the clean lane commit with only allowed paths staged.

Creature now is a grey heron standing still in shallow water. Creature wanted is a river otter. Creature former is a moth.
