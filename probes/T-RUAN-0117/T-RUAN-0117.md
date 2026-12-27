# T-RUAN-0117: narrow SWF asset gate and read the history sweep

Buffy opened this ticket for Ruan before any branch or commit. The repository is public. Ala named the gate's purpose on 27 December.

This ticket replaces the wide scope with a narrow rule and proves that rule by hand.

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0117` |
| Owner | Ruan |
| Root | `F:/Documents/systems_orchestration_manager` |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office AGENTS digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Language digest | `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a` |
| Status | open |

## Scope and layout

Ala set the rule on 27 December. The job covers only the swf files, their copyrighted content and their images from that project. It does not ban game file families like vpk or dll.

The `projects/swf-cell-runtime` folder in the manager is the model for every project run through the door. It published to `https://github.com/alacripose/swf-cell-runtime`. Every family project made since the cell runtime belongs in a `projects/` folder.

A project published outside the orchestration manager folders from the door is noncompliant. The gate keeps that project folder normal and never refuses the folder name.

## Goal

The gate has three targets and only these three targets. It refuses `.swf` files in the manager tree and in what a project publishes from the door. It refuses the copyrighted SWF content extracted from those files: the `projects/swf-cell-runtime/input/` tree and its contents.

It refuses images from that same project's SWF extraction. The image rule keys on the extraction source path, not on being an image. The gate refuses nothing else.

`.vpk`, `.dll`, `.exe` and every other game file the family ships stay allowed. The rule drops the earlier 91-entry image allowlist and the earlier game-file family category completely.

## Gate files

| File | State | Bytes | Digest |
| --- | --- | --- | --- |
| `tools/asset_gate.sh` | new narrow gate | `1453` | `blake3:22fa39ee381c2920ba7e1695daf4479a3f7db891dfad56b78de55b51abff3763` |
| `tools/asset_allowlist.tsv` | removed | `0` | absent |
| `.github/workflows/ci.yml` | adds the `asset-gate` job beside `secrets-gate` and `path-rule` | `12612` | `blake3:e8fb889ad683df3856be08275fa708cbb5c59afa25a19ce5facad5bbdc4a2173` |

The existing `secrets-gate` job checks the full history for keys, tokens and private keys. It also checks that the two key files stay untracked and greps for PEM keys. The existing `path-rule` job greps scripts and configs and prints its refusal line.

The new `asset-gate` job checks paths changed from the pull request base or push base. It checks all tracked files when it has no base. The job calls `bash tools/asset_gate.sh` on that path list.

## Gate rule

`tools/asset_gate.sh` accepts explicit path arguments. With no arguments it asks git for the tracked files. Each refusal prints `asset-gate-refused: <reason> <file>` and the gate exits `1`.

A clean run prints `asset-gate-held: true` and exits `0`. Every other path passes this gate. The gate holds no list of allowed images.

`.vpk`, `.dll`, `.exe` and other game files pass.

| Reason | Target | Match |
| --- | --- | --- |
| `swf-file` | Target 1 | the path ends in `.swf` |
| `swf-extraction-input` | Target 2 | the path is `projects/swf-cell-runtime/input` or lies under it, and is not an image |
| `swf-extraction-image` | Target 3 | the path lies under `projects/swf-cell-runtime/input/` and has an image extension |

## Hand proof through the door

All proof commands ran through the named door binary under this ticket. The proof receipts live in Ruan's lane.

| Case | Named path | Exit | Gate output | Target hit |
| --- | --- | --- | --- | --- |
| good `.vpk` | `evidence/example.vpk` | `0` | `asset-gate-held: true checked=1 refused=0` | none |
| good `.dll` | `evidence/example.dll` | `0` | `asset-gate-held: true checked=1 refused=0` | none |
| named `.swf` | `projects/swf-cell-runtime/input/swf1.swf` | `1` | `asset-gate-refused: swf-file projects/swf-cell-runtime/input/swf1.swf` and `asset-gate-refused: swf-extraction-input projects/swf-cell-runtime/input/swf1.swf` and `asset-gate-held: false checked=1 refused=1` | Target 1 and Target 2 |
| named input path | `projects/swf-cell-runtime/input/BTD5Dfree/Bloons TD 5 Deluxe/META-INF/AIR/application.xml` | `1` | `asset-gate-refused: swf-extraction-input projects/swf-cell-runtime/input/BTD5Dfree/Bloons TD 5 Deluxe/META-INF/AIR/application.xml` and `asset-gate-held: false checked=1 refused=1` | Target 2 |
| named image from extraction | `projects/swf-cell-runtime/input/BTD5Dfree/Bloons TD 5 Deluxe/More Awesomeness/Wallpapers/Tech Tree Wallpaper/Tech Tree Wallpaper 1920x1080.jpg` | `1` | `asset-gate-refused: swf-extraction-image projects/swf-cell-runtime/input/BTD5Dfree/Bloons TD 5 Deluxe/More Awesomeness/Wallpapers/Tech Tree Wallpaper/Tech Tree Wallpaper 1920x1080.jpg` and `asset-gate-held: false checked=1 refused=1` | Target 3 |
| full tracked tree | all tracked paths | `1` | `asset-gate-held: false checked=8424 refused=113` | Target 1, Target 2 and Target 3 |

The tree holds no tracked `.vpk` file. The tracked `.dll` files all sit inside the extraction `input` tree.

This proof passes named `.vpk` and `.dll` paths outside that tree. The gate does not match either file family.

## What the tree carries now

The audit counts and sums bytes only. It lists no file contents.

| Bucket | `.swf` files | Extraction `input` tree | Images from extraction |
| --- | --- | --- | --- |
| Office tree outside `projects/` | `0` files, `0` bytes | `0` files, `0` bytes | `0` files, `0` bytes |
| `projects/swf-cell-runtime/` | `41` files, `245971708` bytes | `113` files, `333316210` bytes | `41` files, `37727418` bytes |
| Other projects under `projects/` | `0` files, `0` bytes | `0` files, `0` bytes | `0` files, `0` bytes |

The extraction `input` tree holds all `41` `.swf` files and all `41` images. Those sets overlap the input paths. The audit also counted `5` `.dll` files tracked in the whole tree, all inside the extraction `input` tree.

## History sweep reading only

The history reading is for Ala. No rewrite ran. No comment or message went to any pull request.

| Reading | Value |
| --- | --- |
| Game-file history commits | `7`, all on `origin/main` |
| History commits carrying images | `55` |
| Refs containing a game commit | `247` of `248` (`112` remote, `135` local) |
| Worktrees whose head contains a game commit | `45` of `45` |
| Open pull request heads containing a game commit | `27` of `27` |

| Commit | Date | Game files | Images | Subject |
| --- | --- | --- | --- | --- |
| `d78486a5df7c3603c9f3aec5e5b46a2938a9e19f` | `2026-12-04` | `10` | `134` | Session state: intermediate frame captures retired |
| `a320908607e5ab74b3905805fdab069a2afa0bbc` | `2026-12-03` | `123` | `89` | Windows change the verdict |
| `a6d981d116e36a1db513f9bd6a7d1368f58a37aa` | `2026-12-03` | `347` | `358` | Grey squares replaced with named refusals |
| `82fb8c7b695e0c8886f35c7156f890eff464bbe7` | `2026-12-03` | `1` | `1` | The bitmap path |
| `bb56bb4679ec6d26cbd390b49b3a2023adbcb594` | `2026-12-03` | `1` | `1` | The loader is a sprite |
| `aff961bc0ac7279c16226b27244edfd26feeabf8` | `2026-12-03` | `344` | `344` | The AVM1 control flow is already ported |
| `60bc794731b5d555014426d4fa1e1f479a88953f` | `2026-12-03` | `355` | `369` | Frames are verifiable now |

The seven commits all sit on `origin/main`. Lattice wrote them between 3 December and 4 December. A future rewrite touches every ref and worktree above.

It also touches the three tracked workflow files. It touches the landing page writer `tools/landing.py` of `deadlock-classic` and its page `site/index.html`. The landing page ticket names the writer and page.

One safe order is to freeze new merges and pushes first. Then record all ref and PR heads and rewrite a mirror of the full history. Then update all lane worktrees, the pull request heads and the three workflows.

Finally repoint the landing page writer and regenerate its page.

The current `main` tree still holds the extraction input tree. A rewrite must remove it from `main` and every head that carries it.

## Proof limits and receipts

The hand proof covers the gate script, the three reasons and the full tracked tree. It also covers the counts and bytes and the history reading.

It does not cover a GitHub Actions run. The repository CI cannot run while the account billing block stands, so CI is not proof. No history rewrite ran and no pull request merge ran.

| Receipt | Path |
| --- | --- |
| gate build | `probes/T-RUAN-0117/evidence/gate-build-v3-t117.json` |
| gate proof | `probes/T-RUAN-0117/evidence/gate-proof-v3-t117.json` |
| audit | `probes/T-RUAN-0117/evidence/asset-audit-v3-t117.json` |
| history | `probes/T-RUAN-0117/evidence/history-game-images-t117.json` |
| pull requests | `probes/T-RUAN-0117/evidence/check-more-t117.json` |
| check-in Marlowe | `probes/T-RUAN-0117/evidence/checkin-marlowe-t117.json` |
| check-in Oriel | `probes/T-RUAN-0117/evidence/checkin-oriel-t117.json` |
