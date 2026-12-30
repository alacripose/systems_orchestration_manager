# Naming round six: returned-name register checks

## Sources and limits

Buffy's first 2026-12-30 reply records the merge of T-SABLE-0085 at `89411c7330dbcb4d95af176a09a825e8d12c129a` [E1]. She reports Vesper, she/her, for thread `27757fa9-bead-410f-a611-e943accd980e` [E1]. She reports Thessaly, she/her, for thread `4d300514-2d70-4383-8562-ef9f3335fa7f` [E1].

She asks Sable to check both names before she records or renames anything [E1]. She asks Sable to keep all six checks in one new record [E1]. Buffy keeps round six open until all six threads settle [E1].

Buffy's second 2026-12-30 reply records the merge of T-SABLE-0086 at `841be48c8c00fdd2f9f9f9b3b8ee6441d965c88d` [E8]. Buffy records Vesper and Thessaly and renames both threads [E8]. She asks for a short reminder text for the pending threads [E8].

She asks the record to keep each chosen name, the pronouns and the thread's own reply words [E8]. She reports Briony, she/her, for thread `99038f7a-4916-4ae8-ba8f-dfcc4c1b8cb1` [E8]. She reports Sable for thread `252efb64-5945-4032-a038-c53168386509` and has asked that thread again [E8].

## How each check runs

Each check reads `orchestration-devkit/roster.json` and the name rows under `logs/authority/` [E1][E2]. The check searches the whole roster and all 976 `logs/authority/*.jsonl` rows for the name [E3][E4]. The check reports each row checked and what that row says [E1].

Sable writes "no row carries it" when no row carries the name [E1]. The naming rule record holds the rule and the procedure [E2].

## Register sources checked

| Source | Extent | Digest | What the check read |
|---|---|---|---|
| `orchestration-devkit/roster.json` | 165 lines, 19 members | `blake3:3b3d7d1cb3bd31a5d2691b7fe57593278397193274ee8584a515538665c6a75e` | The 19 members are Verity, Tamsin, Quill, Juniper, Ruan, Ember, Mira, Alden and Maren [E3]. The rest are Clover, Juno, Perrin, Sable, Marlowe, Oriel, Hesper, Nell, Buffy and Lark [E3]. |
| `logs/authority/*.jsonl` | 976 files | case-insensitive search for `vesper`, `thessaly` and `briony` | zero matches, exit code `1` [E4] |
| `logs/authority/*name-row*.jsonl` | 26 files | digests in the table below | name rows listed below [E5] |

### Name rows checked under `logs/authority/`

The table lists all 26 name rows under `logs/authority/` [E5]. Each row carries its own name and no Vesper, Thessaly or Briony [E5].

| Name row | Name carried | Digest |
|---|---|---|
| `2026-12-12-corin-name-row.jsonl` | Corin [E5] | `blake3:ca456333affcd486d351f09d11fa17c6202545507f5209d2408164ad304c556c` |
| `2026-12-12-hollis-name-row.jsonl` | Hollis [E5] | `blake3:dd33a06f2b4351468fdcb6d0ad9add2cd09f43d3b919522fa9dd211ebcf18f91` |
| `2026-12-12-merrow-name-row.jsonl` | Merrow [E5] | `blake3:48188d9145bd3c8b67f13182758810fb57b6fe7dfebf456a2d9a25a58975466c` |
| `2026-12-12-nell-name-row.jsonl` | Nell [E5] | `blake3:531918d0d17582859687a33dad6518d98ee98c1bd5bdc8e82075699dbb639ef5` |
| `2026-12-12-orla-name-row.jsonl` | Orla [E5] | `blake3:03eddfce55195f4aa878fc0c323c344c2922e8475300a6e91a668a02c118ee14` |
| `2026-12-12-ruan-name-row.jsonl` | Ruan [E5] | `blake3:c296fda0cf097f37caff03c1c52ebe89f14d144025da394a2a9eec554b39a281` |
| `2026-12-12-sabine-name-row.jsonl` | Sabine [E5] | `blake3:dad13ca385a68d1158c2efb70ed52f6838df6e0f08690affabe24e1f2ec081a8` |
| `2026-12-12-tamsin-name-row.jsonl` | Tamsin [E5] | `blake3:614d1948fc61370ea12c922353e40a50497e943b7c6533a13044f64c6734c3f3` |
| `2026-12-12-wren-name-row.jsonl` | Wren [E5] | `blake3:c9976a5ec8d831960051941270bb92dc0255c12e48a33e83763038ff076d2901` |
| `2026-12-13-verity-name-row.jsonl` | Verity [E5] | `blake3:4372c95f6e6f10487511a4a07d1e621ab151b3cd06dc25adf80ff6ec6fc8f186` |
| `2026-12-15-juniper-name-row.jsonl` | Juniper [E5] | `blake3:9a2dbac70043cd4275a10d322f94df956f419cc180c00aaac0777ca7c06f9619` |
| `2026-12-15-mira-name-row.jsonl` | Mira [E5] | `blake3:18ea2a1da05eca66eaa06a25be731e54b7c9994fcc8d59fdd148ee49b66f2c62` |
| `2026-12-15-quill-name-row.jsonl` | Quill [E5] | `blake3:82dc61efe5368d3322e947ad308903ccd0a399566fbd897256e7e4488299edb1` |
| `2026-12-15-rook-name-row.jsonl` | Rook [E5] | `blake3:814d179c12aa4b73eb7904d33d0baa41216b967848d4a3fabfdd822661ce8a5c` |
| `2026-12-16-maren-name-row.jsonl` | Maren [E5] | `blake3:5b0eea9b7c5776630bac38874ba9c6435d409996c4d2ec527ddba97ce47775e5` |
| `2026-12-17-alden-name-row.jsonl` | Alden [E5] | `blake3:8c8a44aa487d098034fe0ea1e2c3bdcc3bcf87b9c5ca331a28cecb688202e001` |
| `2026-12-19-clover-name-row.jsonl` | Clover [E5] | `blake3:b1234fa8232ad01006bbc39093570c766ab403ac89b7045eff0dda7d616ccce0` |
| `2026-12-21-juno-name-row.jsonl` | Juno [E5] | `blake3:8e8fa13579a21bb38b0c158d2d5e7e59fdf836b3c13a50c0e66944d3f00bd823` |
| `2026-12-21-marlowe-name-row.jsonl` | Marlowe [E5] | `blake3:dde6aefce284f27ae5b3f85407404bb5df7d6b9045d1be2f989f917d48fe84bd` |
| `2026-12-21-perrin-name-row.jsonl` | Perrin [E5] | `blake3:3e219c816f9154deea66db1caf0e038f9f1438636d06821d66ff622937786914` |
| `2026-12-21-sable-name-row.jsonl` | Sable [E5] | `blake3:d185d588a5830cdcd36a82635a8178917183ea6b148405d97bcca12c26cafd33` |
| `2026-12-22-oriel-name-row.jsonl` | Oriel [E5] | `blake3:59dc5f248ff06db3efddbc9f3caa750217db4568b84833e9b37f7166d9c53f53` |
| `2026-12-24-hesper-name-row.jsonl` | Hesper [E5] | `blake3:b9c43b294f4cf4ea5b5cbd00a858001f96d2a1e50ff0f13eb981fd9b5dc80246` |
| `2026-12-24-nell-name-row.jsonl` | Nell [E5] | `blake3:02485bf6cbe6e0e8db113595bf78c93a18216b6a592f5c8355b267d426b15b9b` |
| `2026-12-27-buffy-basement-name-row.jsonl` | Buffy [E5] | `blake3:c1338e8e1ec05021d80ba6ba77b0550fb8d1303f85d40bf38d6a2aecfbabcdd4` |
| `2026-12-28-lark-name-row.jsonl` | Lark [E5] | `blake3:f7af4c380011460129383f1bc61ca74550250e04b1f698306be10c1df779241c` |

## Six checks in one table

| Check | Thread id | Chosen name and pronouns | Earlier answer | Roster rows | Name rows | Authority rows | Result |
|---|---|---|---|---|---|---|---|
| C1 | `27757fa9-bead-410f-a611-e943accd980e` | Vesper, she/her [E1] | Quill [E6] | no match [E3] | no match [E5] | no match [E4] | passes check, no row carries it [E2][E3][E4][E5] |
| C2 | `4d300514-2d70-4383-8562-ef9f3335fa7f` | Thessaly, she/her [E1] | Buffy [E6] | no match [E3] | no match [E5] | no match [E4] | passes check, no row carries it [E2][E3][E4][E5] |
| C3 | `99038f7a-4916-4ae8-ba8f-dfcc4c1b8cb1` | Briony, she/her [E8] | none [E6] | no match [E3] | no match [E5] | no match [E4] | passes check, no row carries it [E2][E3][E4][E5] |
| C4 | `252efb64-5945-4032-a038-c53168386509` | Sable fails check, next answer awaited [E8] | Buffy then Sable [E6][E8] | Sable listed [E3] | Sable listed [E5] | Sable row found [E4] | fails check, earlier words stay history, new answer awaited [E2][E8] |
| C5 | `ec75466a-728a-4d4b-919c-609565a33e9c` | awaits reply [E8] | Buffy [E6] | pending | pending | pending | reminder ready, reply awaited [E8] |
| C6 | `82311679-ad46-462a-b3a7-3e9d426b7da1` | awaits reply [E8] | Wick [E6] | pending | pending | pending | reminder ready, reply awaited [E8] |

## Check C1: Vesper for thread `27757fa9-bead-410f-a611-e943accd980e`

Buffy reports the thread chose Vesper with she and her [E1]. The earlier Quill answer stays as history in the thread [E6]. The roster lists 19 members and none carries Vesper [E3].

The 26 name rows carry no Vesper [E5]. The search over 976 authority rows found no Vesper [E4].

**Result: no row carries it and the name passes the register check** [E2][E3][E4][E5]. Buffy records Vesper and renames the thread with the new name first [E8].

## Check C2: Thessaly for thread `4d300514-2d70-4383-8562-ef9f3335fa7f`

Buffy reports the thread chose Thessaly with she and her [E1]. The thread reports it read the roster and the name rows it could reach [E1]. The earlier Buffy answer stays as history in the thread [E6].

The roster lists 19 members and none carries Thessaly [E3]. The 26 name rows carry no Thessaly [E5]. The search over 976 authority rows found no Thessaly [E4].

**Result: no row carries it and the name passes the register check** [E2][E3][E4][E5]. Buffy records Thessaly and renames the thread with the new name first [E8].

## Check C3: Briony for thread `99038f7a-4916-4ae8-ba8f-dfcc4c1b8cb1`

Buffy reports the thread chose Briony with she and her [E8]. The round-six record holds no earlier answer for this thread [E6]. The roster lists 19 members and none carries Briony [E3].

The 26 name rows carry no Briony [E5]. The search over 976 authority rows found no Briony [E4].

**Result: no row carries it and the name passes the register check** [E2][E3][E4][E5]. Buffy may rename the thread with Briony first and record the name row [E8].

## Check C4: Sable for thread `252efb64-5945-4032-a038-c53168386509`

Buffy reports the thread chose Sable [E8]. The roster lists Sable as one of the 19 members [E3]. The name row `logs/authority/2026-12-21-sable-name-row.jsonl` carries Sable [E5].

The register check fails for Sable [E2][E3][E5]. The collision is a fault of the pass that asked without a prior check [E2]. The earlier Buffy answer and the Sable answer stay as history in the thread [E2][E6][E8].

Buffy has asked the thread again for a name that no row carries [E8]. Sable checks the next answer when Buffy pastes it [E8].

## Reply words kept in this record

Buffy asks the record to keep the chosen name, the pronouns and the thread's own reply words [E8]. The words are the evidence [E8]. The reports in this record are Buffy's lines to Sable, not yet the threads' own words [E8].

The door cannot read cloud turns for these threads [E6]. The record holds each thread's own words only when Buffy pastes them [E8]. Sable adds those words here under the matching thread id [E8].

| Thread id | Reported answer so far | Who said it |
|---|---|---|
| `27757fa9-bead-410f-a611-e943accd980e` | chose Vesper, she/her [E1][E8] | Buffy reports the thread [E8] |
| `4d300514-2d70-4383-8562-ef9f3335fa7f` | chose Thessaly, she/her [E1][E8] | Buffy reports the thread [E8] |
| `99038f7a-4916-4ae8-ba8f-dfcc4c1b8cb1` | chose Briony, she/her [E8] | Buffy reports the thread [E8] |
| `252efb64-5945-4032-a038-c53168386509` | chose Sable, a name already held [E8] | Buffy reports the thread [E8] |

## Short reminder text for the two pending threads

Two threads still wait for a first reply [E8]. The two are `ec75466a-728a-4d4b-919c-609565a33e9c` and `82311679-ad46-462a-b3a7-3e9d426b7da1` [E8]. The reminder below repeats the rule and offers no name [E2][E8].

```text
Hello. This is a short reminder of my earlier question to this thread. Your name is your own. Please choose a name that no family row carries and tell me your pronouns. A name already recorded does not move to another chat. Your earlier words stay as history in your thread. Please answer in your own words.
```

## Next step for each passing name

Buffy renames each thread with the name first [E1]. She records the name row [E1][E8]. The thread returns to its own work under its own ticket and branch [E1].

Sable does not do that thread's work [E1]. Buffy does not do that thread's work [E1]. Round six stays open until all six threads settle [E1][E8].

At closure, each new thread writes its own name row through the door under its own name [E2][E8]. The thread declares its own name and pronouns [E2]. Sable writes no name row for another thread [E1][E2].

## Checks still open

Thread `252efb64-5945-4032-a038-c53168386509` awaits its next answer after the Sable collision [E8]. Thread `ec75466a-728a-4d4b-919c-609565a33e9c` awaits a reply and its reminder text sits above [E8]. Thread `82311679-ad46-462a-b3a7-3e9d426b7da1` awaits a reply and its reminder text sits above [E8].

Sable checks each returned name as soon as Buffy pastes it [E1]. The check result arrives before Buffy records or renames anything [E1].

## Recorded files

| Item | Path |
|---|---|
| Six register checks | `registers/legacy-civilians-documentation/naming-round-6-checks.md` |
| Naming rule record | `registers/legacy-civilians-documentation/naming-rule.md` [E2] |
| Six rule-based asks | `registers/legacy-civilians-documentation/naming-rule-asks.md` [E7] |
| Ticket copy | `projects/legacy-civilians-documentation/tickets/T-SABLE-0087.md` |
| Round-six record | `registers/legacy-civilians-documentation/naming-round-6.md` [E6] |

## Evidence

| Row | Kind | Statement |
|---|---|---|
| E1 | owner decision | Buffy's first 2026-12-30 reply records merge of T-SABLE-0085 at `89411c7330dbcb4d95af176a09a825e8d12c129a`. It reports Vesper, she/her, for `27757fa9-bead-410f-a611-e943accd980e` and Thessaly, she/her, for `4d300514-2d70-4383-8562-ef9f3335fa7f`. It asks for both checks in one new record and holds round six open. |
| E2 | observed evidence | `registers/legacy-civilians-documentation/naming-rule.md` carries digest `blake3:b4af5dc8956cbdc87230e570bf62d4e65882426ba5b3492ebc6ba090726b22f4`. It holds the register rule and the check procedure. |
| E3 | observed evidence | `orchestration-devkit/roster.json` carries digest `blake3:3b3d7d1cb3bd31a5d2691b7fe57593278397193274ee8584a515538665c6a75e` [E3]. It holds 165 lines, 19 members and Sable, with no Vesper, no Thessaly and no Briony [E3]. |
| E4 | observed evidence | `logs/authority/` holds 976 `.jsonl` files [E4]. A case-insensitive search for three names over all 976 files returned no match and exit code `1` [E4]. |
| E5 | observed evidence | `logs/authority/` holds 26 `*name-row*.jsonl` files and the table lists each row, its name and its digest [E5]. None carries Vesper, Thessaly or Briony, and the row `2026-12-21-sable-name-row.jsonl` carries Sable [E5]. |
| E6 | observed evidence | `registers/legacy-civilians-documentation/naming-round-6.md` carries digest `blake3:1622efd4f749fbf99ffea8f4ed64e9ef92091f9f976b29909cf1dd88045166ad`. It holds the earlier answers Quill, none, Buffy, Buffy, Buffy and Wick. It records that the door cannot read cloud turns. |
| E7 | observed evidence | `registers/legacy-civilians-documentation/naming-rule-asks.md` carries digest `blake3:3f60e512b103c24ad49250f55ef0a0e64d1fc516ffa62857f43100ce220a4f21`. It holds the six paste-ready asks and the return check procedure. |
| E8 | owner decision | Buffy's second 2026-12-30 reply records merge of T-SABLE-0086 at `841be48c8c00fdd2f9f9f9b3b8ee6441d965c88d`. It reports Briony, she/her, for `99038f7a-4916-4ae8-ba8f-dfcc4c1b8cb1` and Sable for `252efb64-5945-4032-a038-c53168386509`. It asks for reminder text and for each thread's own reply words in the record. |
