# T-RUAN-0108: land the Option B fix on the live door

Buffy accepted the proof ticket and assigned this piece. Ruan opened this ticket before any act. This ticket records the space reclaim, the live swap, the refusal proof and the live rollback.

## Inputs

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0108` |
| Proof ticket | `T-RUAN-0107` |
| Owner | Ruan |
| Door worktree | `F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0057-llvm-install` |
| Root | `F:/Documents/systems_orchestration_manager` |

## Step 1: reclaim proof copy space

Ruan recorded the full proof copy inventory before removal. The copy held the files named in the inventory table. Ruan removed the copy tree through the door under this ticket.

| Copy item | Value |
| --- | --- |
| Copy path | `probes/T-RUAN-0107/proof/copy-a` |
| Copy head | `4d42f9f23ba5d3563ffb1b53e45c894af42fc817` |
| Copy branch | `ruan/t-ruan-0057-llvm-install` |
| File count | `5710` |
| Total bytes | `488333201` |
| Inventory path | `evidence/authority/T-RUAN-0108/copy-a-inventory-t108.json` |
| Inventory digest | `blake3:9742163cc812dea87567496befec0640f07cd66e4aa1713cf2aa499d4c7a6556` |
| Removal receipt | `evidence/authority/T-RUAN-0108/remove-copy-a-receipt-t108.json` |
| Removed after | `true` |
| Free space before | time `2026-12-26T12:08:18Z`, available `305217536` bytes, used `248998965248` bytes |
| Free space after | time `2026-12-26T12:09:10Z`, available `1455992832` bytes, used `247848189952` bytes |
| Bytes freed | `1150775296` |

The copy no longer exists. Ruan removed it to recover space for the live swap. The lane stays free of a second copy tree.

## Step 2: prove the live pair before touch

Ruan proved the live pair before any touch. Table rows carry the reads and times.

| Read | Value |
| --- | --- |
| Live pair check | exit `0`, `held` true |
| Live door digest | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` |
| Live marker digest | `blake3:eca7c2d9b65ebc5f2778ec785247a1fa5ada4ee4562dc06323ae357e8407ffdd` |
| Door worktree head | `9fcdbff807d78b67abc417f7608f6c997bb43be0` |
| Branch ref | `refs/heads/ruan/t-ruan-0057-llvm-install` at `9fcdbff807d78b67abc417f7608f6c997bb43be0` |
| Seal branch before | `ruan/t102-receipts` at `1e9a0845646bc23b1ef9be4050f4431e8972f1ca` |
| Read time | `2026-12-26T12:10:07Z` |
| Free space | available `1446215680` bytes, used `247857967104` bytes |
| Pre-check receipt | `evidence/authority/T-RUAN-0108/live-pre-drift-t108.json` |

## Step 3: build the live Option B door

An earlier build from the proof copy carried the proof copy path. That binary cannot read the live source after copy removal. The binary sits in the proof lane as history.

Ruan applied the option patch source files to the live worktree source through the door. Ruan rebuilt the Option B door from the live worktree source. The build used the family small profile and one shared target dir.

| Source file | Before digest | After digest |
| --- | --- | --- |
| `orchestration-devkit/src/drift.rs` | `blake3:369d479c5faae50d62ac1654b74b34d88f9824542d97f9463eac4168ce5b720b` | `blake3:b5d1e488d7e6f65e46aa724fc2ed4dcfe416d347658f4745e0789d1adb6b40b6` |
| `orchestration-devkit/src/marker.rs` | `blake3:5c796f4bac4582c30b8d962084151564ba395fb4ad6b0576934b251f71ed165c` | `blake3:bb52b3d97df7387fdda89a51297d181bd2f36fa25392f92b2ab5067b19bef556` |
| `orchestration-devkit/src/main.rs` | `blake3:afa1588ba819d0a98328c41d33aa8ec6fc4fb02b9981c01f8ce76cbca595c07e` | `blake3:94830052e30865fe40e6e7d6e0717778bff164efbacf4bd900f2951374774745` |

| Build item | Value |
| --- | --- |
| Old proof door digest | `blake3:a5e0bc34412fc79b5d1822c806c8f7d2c48b4c0814a088a038c7a62c25e8c90d` |
| Old proof door path inside binary | `probes\T-RUAN-0107\proof\copy-a` |
| Patch source | `probes/T-RUAN-0107/option-b.patch` at `blake3:fed375ca3ef78f1f35b9e0010c86e881fdbe7b8d4c04a6e14ef7958e07715ea3` |
| Build script | `probes/T-RUAN-0108/build-live-door-t108.cmd` |
| Build exit | `0` |
| Build log digest | `blake3:ae026df44460e8327f5ad4eaf80e561e17e663b6a0b3de0d481cce9c5b9bbab4` |
| Build time | `21.77s` |
| Shared target dir | `F:/agent_god_build/targets/office` |
| Profile debug | `CARGO_PROFILE_RELEASE_DEBUG=0` |
| Profile strip | `CARGO_PROFILE_RELEASE_STRIP=symbols` |
| Profile incremental | `CARGO_PROFILE_RELEASE_INCREMENTAL=false` |
| Built door digest | `blake3:d207eaa8464491259fde2e072ba52a3d2a41189d2865161732eb2200fcfb7975` |
| Free space before build | time `2026-12-26T12:12:23Z`, available `1433554944` bytes, used `247870627840` bytes |
| Free space after build | time `2026-12-26T12:12:47Z`, available `1433477120` bytes, used `247870705664` bytes |

## Step 4: swap the live door with rename and move

Ruan staged the built door in the lane and compared digests. The first swap attempt failed after the live door name moved aside. The staging folder did not exist yet.

Ruan created the staging folder and moved the new door into the live name. The old bytes stayed in the aside file. The new live door digest matched the staged digest.

| Swap item | Value |
| --- | --- |
| Swap start time | `2026-12-26T12:13:42Z` |
| Swap done time | `2026-12-26T12:13:54Z` |
| Swap start free space | available `1433481216` bytes, used `247870701568` bytes |
| Swap done free space | available `1421619200` bytes, used `247882563584` bytes |
| Old live door digest | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` |
| Aside path | `orchestration-devkit/target/release/devkit-example.pre-t108.exe` |
| Aside digest | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` |
| New live door digest | `blake3:d207eaa8464491259fde2e072ba52a3d2a41189d2865161732eb2200fcfb7975` |
| Kept old door copy | `probes/T-RUAN-0108/kept/live-door-before-t108.exe` at `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` |
| Kept old marker copy | `probes/T-RUAN-0108/kept/old-marker-t108.json` at `blake3:eca7c2d9b65ebc5f2778ec785247a1fa5ada4ee4562dc06323ae357e8407ffdd` |
| First move failure | `mv` exit `1` after the aside rename |
| Swap recovery | Ruan staged the built binary, compared digests and moved it into the live name |
| Door refusal `drift-source-changed` | count `2`, both during the patched-source window before the new marker |
| Door refusal note | One `script` call and one `swap_in` call met the old marker after the source patch |

## Step 5: write the new marker and check the pair

Ruan wrote the new marker after the door swap. The door digest read after swap was the new digest.

The marker read before swap was the old digest. The emit wrote the accepted head and both signatures.

| Marker item | Value |
| --- | --- |
| Emit time | `2026-12-26T12:14:02Z` |
| Emit exit | `0` |
| Emit receipt | `evidence/authority/T-RUAN-0108/emit-new-live-marker-t108.json` |
| New marker digest | `blake3:959c199e7f57a9b22c234430a9111c950ca84612d9e666fbdf551f9a1d67c75e` |
| Marker bytes | `882` |
| Accepted head | `9fcdbff807d78b67abc417f7608f6c997bb43be0` |
| Parent commit | `9fcdbff807d78b67abc417f7608f6c997bb43be0` |
| Door digest | `blake3:d207eaa8464491259fde2e072ba52a3d2a41189d2865161732eb2200fcfb7975` |
| Source digest | `blake3:05251abbe8c73170755666543ad197465f256a5a5b1345239e8c19e7a3e545d9` |
| Post-emit check | exit `0`, `held` true |
| Post-emit check receipt | `evidence/authority/T-RUAN-0108/live-post-drift-t108.json` |
| Post-emit free space | time `2026-12-26T12:14:02Z`, available `1421545472` bytes, used `247882637312` bytes |

## Step 6: prove the refusal on a copied marker

Ruan copied the live marker into the lane refusal folder. Ruan changed the accepted head in the copied marker only. The check refused the copied marker by name.

The live marker digest stayed the same before and after the check.

| Refusal item | Value |
| --- | --- |
| Original copy digest | `blake3:959c199e7f57a9b22c234430a9111c950ca84612d9e666fbdf551f9a1d67c75e` |
| Broken copy digest | `blake3:deef17c955f4056b6a81526c40380f0e3b76066c41e0f8026c458061d0029a06` |
| Broken field | `accepted_head_commit` set to `02e347f75786fdcb7d5412b2126f339ba6e0e094` |
| Check exit | `1` |
| Refusal | `drift-marker-unsigned` |
| Detail | `the marker's own envelope refuses: signature-invalid` |
| Live marker before | `blake3:959c199e7f57a9b22c234430a9111c950ca84612d9e666fbdf551f9a1d67c75e` |
| Live marker after | `blake3:959c199e7f57a9b22c234430a9111c950ca84612d9e666fbdf551f9a1d67c75e` |
| Check receipt | `evidence/authority/T-RUAN-0108/refusal-copy-drift-t108.json` |
| Read time | `2026-12-26T12:14:53Z` |
| Free space | available `1409331200` bytes, used `247894851584` bytes |

## Step 7: prove the rollback on the live pair

Ruan restored the old source, old marker and old door to the live pair. The old check returned exit zero and held true. The old answer matched the pre-swap answer byte for byte.

Ruan then restored the new source, new marker and new door. The new check returned exit zero and held true. The new answer matched the post-swap answer byte for byte.

| Rollback item | Value |
| --- | --- |
| Old door digest | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` |
| Old marker digest | `blake3:eca7c2d9b65ebc5f2778ec785247a1fa5ada4ee4562dc06323ae357e8407ffdd` |
| Old source digests | `drift.rs` `blake3:369d479c…`, `marker.rs` `blake3:5c796f4b…`, `main.rs` `blake3:afa1588b…` |
| Old check exit | `0`, `held` true |
| Old answer diff against pre-check | exit `0` |
| Old check receipt | `evidence/authority/T-RUAN-0108/rollback-old-pair-drift-t108.json` |
| Rollback start time | `2026-12-26T12:15:07Z` |
| Rollback start free space | available `1409191936` bytes, used `247894990848` bytes |
| Old check time | `2026-12-26T12:15:08Z` |
| New door digest | `blake3:d207eaa8464491259fde2e072ba52a3d2a41189d2865161732eb2200fcfb7975` |
| New marker digest | `blake3:959c199e7f57a9b22c234430a9111c950ca84612d9e666fbdf551f9a1d67c75e` |
| New source digests | `drift.rs` `blake3:b5d1e488…`, `marker.rs` `blake3:bb52b3d9…`, `main.rs` `blake3:94830052…` |
| New check exit | `0`, `held` true |
| New answer diff against post-check | exit `0` |
| New check receipt | `evidence/authority/T-RUAN-0108/live-post-rollback-drift-t108.json` |
| Reapply start time | `2026-12-26T12:15:17Z` |
| Reapply free space | available `1409122304` bytes, used `247895060480` bytes |
| Final aside path | `orchestration-devkit/target/release/devkit-example.pre-t108.exe` at `blake3:7ae25fcd…` |
| Final door worktree head | `9fcdbff807d78b67abc417f7608f6c997bb43be0` |
| Final tracked source status | `M orchestration-devkit/src/drift.rs`, `M orchestration-devkit/src/marker.rs`, `M orchestration-devkit/src/main.rs` |

## Step 8: check-in, refusals and seal batch

Ruan checked in with Marlowe and Oriel. Both calls refused with the lifystream refusal. Each peer counts one refusal.

| Check-in item | Value |
| --- | --- |
| Check-in time | `2026-12-26T12:15:41Z` |
| Marlowe result | `lifestream-not-answering`, exit `1`, count `1` |
| Oriel result | `lifestream-not-answering`, exit `1`, count `1` |
| Endpoint detail | `192.168.0.2:8842` refused the connection with os error `10061` |
| Check-in log | `evidence/authority/T-RUAN-0108/checkin-time-t108.log` |
| Check-in free space | time `2026-12-26T12:15:46Z`, available `1409122304` bytes, used `247895060480` bytes |
| Door refusal `script-failed` | count `1`, the prose gate refused run before the passing run |
| Door refusal total | count `3`, names `drift-source-changed` and `script-failed` |

Ruan added the door batch tickets, probes and evidence to the seal branch worktree. The batch carries the proposal ticket, its design ticket, the proof ticket and this ticket.

Ruan committed the batch as the family identity and pushed the seal branch. No merge runs. Raw claim text and raw stderr notes stay in the door worktree copy.

| Seal item | Value |
| --- | --- |
| Seal branch | `ruan/t102-receipts` |
| Seal branch before | `1e9a0845646bc23b1ef9be4050f4431e8972f1ca` |
| Batch tickets | `tickets/T-RUAN-0105.md`, `tickets/T-RUAN-0106.md`, `tickets/T-RUAN-0107.md`, `tickets/T-RUAN-0108.md` |
| Batch probes | `probes/T-RUAN-0105/`, `probes/T-RUAN-0107/`, `probes/T-RUAN-0108/` |
| Batch evidence | `evidence/authority/T-RUAN-0105/`, `evidence/authority/T-RUAN-0107/`, `evidence/authority/T-RUAN-0108/` |
| Hook setting | `core.hooksPath=.githooks` in the seal worktree config |
| Push route | door `push --branch ruan/t102-receipts --remote origin` |
| Seal commit first attempt | hook exit `1`, `15` prose findings on raw text notes |
| Raw text notes | excluded from the seal branch, kept in the door worktree copy |
| Merge | none |

## Prose gate

Ruan ran the final ticket through the pinned gate.

| Gate item | Value |
| --- | --- |
| Gate script digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Gate exit | `0` |
| Gate state | `pass` |
| Gate findings | `0` |
| Gate receipt | `probes/T-RUAN-0108/gate-raw-t108.json` |
| Gate receipt copy | `evidence/authority/T-RUAN-0108/gate-raw-t108.json` |

## Limits

This piece proves the live swap, one copied-marker refusal and the live rollback on this machine. It does not prove the seal branch merge or any merge.

The live worktree source carries the option patch as tracked changes without a commit. A later revert of those source files breaks the pair. Another process could move free space or branch refs between reads.
