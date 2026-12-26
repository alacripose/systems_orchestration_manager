# T-RUAN-0107: implement Option B in an isolated lane and prove it

Buffy approved the Option B proposal as the deciding line. She assigned this piece to Ruan. Ruan writes the patch in the lane and proves it on copies.

No live swap runs. No seal lands. No live door or marker byte changes.

## Inputs

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0107` |
| Approved source | `T-RUAN-0106` |
| Owner | Ruan |
| Door worktree | `F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0057-llvm-install` |
| Root | `F:/Documents/systems_orchestration_manager` |

## Code pin read through the door

Ruan read three source files through the door. The read receipts sit in the lane.

| File | Door read digest | Pin line |
| --- | --- | --- |
| `orchestration-devkit/src/drift.rs` | `blake3:369d479c5faae50d62ac1654b74b34d88f9824542d97f9463eac4168ce5b720b` | Line `176` defines `check_text`. Line `212` pushes `drift-parent-changed` over `parent.clone()` and `parent_now`. |
| `orchestration-devkit/src/marker.rs` | `blake3:5c796f4bac4582c30b8d962084151564ba395fb4ad6b0576934b251f71ed165c` | Line `52` and line `53` set `parent_now` from `head_commit(repo_root(CARGO_MANIFEST_DIR))`. |
| `orchestration-devkit/src/main.rs` | `blake3:afa1588ba819d0a98328c41d33aa8ec6fc4fb02b9981c01f8ce76cbca595c07e` | Line `3750` and line `3751` set `repo_now` from the same worktree head. |

The live marker pins its parent to the door worktree head. A new commit in that worktree moves the head and breaks the pair.

## Option B patch

The patch changes three files in the copy. It touches `drift.rs`, `marker.rs` and `main.rs`.

| Patch item | Value |
| --- | --- |
| Patch path | `probes/T-RUAN-0107/option-b.patch` |
| Patch digest | `blake3:fed375ca3ef78f1f35b9e0010c86e881fdbe7b8d4c04a6e14ef7958e07715ea3` |
| Patch bytes | `21477` |

The new marker field is `accepted_head_commit`. Both signing keys sign that line with the other marker fields. `--emit` accepts an optional `--accepted-head` value.

The default accepted head is the current branch head. The emit route refuses an accepted head outside the branch history.

The check keeps the exact `parent_commit` rule for a legacy marker. A marker with `accepted_head_commit` passes when the branch head contains the accepted head. The check asks git with `merge-base --is-ancestor`.

A branch head that misses the accepted head returns `drift-accepted-head-lost`. A rewritten accepted-head line breaks the signature and returns `drift-marker-unsigned`.

## Build

Ruan applied the patch to the copy source with `git apply`. The new door built from the copy source. The build used the family small profile in the shared target dir.

| Build item | Value |
| --- | --- |
| Build exit | `0` |
| Build log digest | `blake3:31f11cf4773dca7f841cb56fd3e27800a2e273af37dfb13d23fb77841f38a08b` |
| New door | `probes/T-RUAN-0107/proof/new-door.exe` |
| New door digest | `blake3:a5e0bc34412fc79b5d1822c806c8f7d2c48b4c0814a088a038c7a62c25e8c90d` |
| Build source digest | `blake3:6ae6932c06a80cbc62bacc06fdc0f231404e2bfc74ce0ebe7e460d9744cf5787` |
| Shared target dir | `F:/agent_god_build/targets/office` |
| Profile debug | `CARGO_PROFILE_RELEASE_DEBUG=0` |
| Profile strip | `CARGO_PROFILE_RELEASE_STRIP=symbols` |
| Profile incremental | `CARGO_PROFILE_RELEASE_INCREMENTAL=false` |
| Live door after build | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` |
| Live marker after build | `blake3:eca7c2d9b65ebc5f2778ec785247a1fa5ada4ee4562dc06323ae357e8407ffdd` |

The live door digest and live marker digest did not change.

## Proof copy and real commit

The proof copy sits in the proof folder. It is a single-branch git clone of the door worktree branch.

The copy has its own `.git` directory. Its objects point at the main object store by an alternates file.

| Copy item | Value |
| --- | --- |
| Copy path | `probes/T-RUAN-0107/proof/copy-a` |
| Clone head | `9fcdbff807d78b67abc417f7608f6c997bb43be0` |
| New marker digest | `blake3:7d80429a2fa6a7da2b94905f0887424d34b1f0c4afbde89eaaa97c090532130d` |
| Accepted head | `9fcdbff807d78b67abc417f7608f6c997bb43be0` |
| Marker branch head | `9fcdbff807d78b67abc417f7608f6c997bb43be0` |
| Marker source digest | `blake3:6ae6932c06a80cbc62bacc06fdc0f231404e2bfc74ce0ebe7e460d9744cf5787` |

Ruan emitted the new marker into the copy with the new door. The emit and the pre-commit check both exited `0` and held true.

Ruan set `core.hooksPath` to the relative value `.githooks` in the copy `.git/config`. A relative hook path resolves in each worktree. Ruan then made one real commit in the copy as `Ruan <ruan@family>`.

| Commit read | Value |
| --- | --- |
| Commit exit | `0` |
| Parent before commit | `9fcdbff807d78b67abc417f7608f6c997bb43be0` |
| Tree before commit | `44d340577bd72cadb7b8e9e7a6d73fe93bb018db` |
| New head | `4d42f9f23ba5d3563ffb1b53e45c894af42fc817` |
| New tree | `675e4d36ab8cea8027ad71419bcd3b9366a0702b` |
| Branch ref after commit | `refs/heads/ruan/t-ruan-0057-llvm-install` at `4d42f9f23ba5d3563ffb1b53e45c894af42fc817` |
| Parent of new head | `9fcdbff807d78b67abc417f7608f6c997bb43be0` |
| Marker accepted head | `9fcdbff807d78b67abc417f7608f6c997bb43be0` |
| Marker branch head | `4d42f9f23ba5d3563ffb1b53e45c894af42fc817` |
| Hook line | `prose-gate-evidence-exempt: gate, hook and evidence only` |
| Post-commit check | exit `0`, `held` true |

The commit added a proof file under `probes/`. The new door read the pair after the commit. The pair stayed held.

## Refusal proof

Ruan made two copies break the pin on purpose. Both checks returned exit `1` and a named refusal.

| Break | Refusal | Value |
| --- | --- | --- |
| New marker copy with accepted head changed to `02e347f75786fdcb7d5412b2126f339ba6e0e094` | `drift-marker-unsigned` | The envelope answer was `signature-invalid`. |
| Copy branch ref moved back to `02e347f75786fdcb7d5412b2126f339ba6e0e094` | `drift-accepted-head-lost` | Carried accepted head `9fcdbff807d78b67abc417f7608f6c997bb43be0`, measured branch head `02e347f75786fdcb7d5412b2126f339ba6e0e094`. |

Ruan then put the copy branch ref back to the proof head. The check returned exit `0` and held true again.

## Rollback proof

Ruan kept the old door bytes and old marker bytes before the build. Ruan put them back in the rollback copy lane. The kept, restored and live digests all match.

The old door read the old pair with exit `0` and held true. Its answer matches the pre-change check answer byte for byte.

| Rollback copy | Value |
| --- | --- |
| Kept folder | `probes/T-RUAN-0107/proof/kept/` |
| Rollback copy | `probes/T-RUAN-0107/proof/rollback-copy/` |
| Kept door digest | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` |
| Restored door digest | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` |
| Live door digest | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` |
| Kept marker digest | `blake3:eca7c2d9b65ebc5f2778ec785247a1fa5ada4ee4562dc06323ae357e8407ffdd` |
| Restored marker digest | `blake3:eca7c2d9b65ebc5f2778ec785247a1fa5ada4ee4562dc06323ae357e8407ffdd` |
| Live marker digest | `blake3:eca7c2d9b65ebc5f2778ec785247a1fa5ada4ee4562dc06323ae357e8407ffdd` |
| Old door check | exit `0`, `held` true |
| Old answer match | byte for byte |

## Prose gate

Ruan ran the final ticket through the pinned gate.

| Gate item | Value |
| --- | --- |
| Gate script digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Gate exit | `0` |
| Gate state | `pass` |
| Gate findings | `0` |
| Gate receipt | `probes/T-RUAN-0107/gate-raw-t107.json` |
| Gate receipt copy | `evidence/authority/T-RUAN-0107/gate-raw-t107.json` |

## Live facts and refusals

The live pair held before the lane work. Table rows carry the facts and times.

| Read | Value |
| --- | --- |
| Live pair before edits | exit `0`, `held` true, parent `9fcdbff807d78b67abc417f7608f6c997bb43be0` |
| Door worktree head | `9fcdbff807d78b67abc417f7608f6c997bb43be0` |
| Tracked worktree status | `M tickets/T-RUAN-0102.md` |
| Seal branch | `ruan/t102-receipts` at `1e9a0845646bc23b1ef9be4050f4431e8972f1ca` |
| Free space before | time `2026-12-26T11:42:13Z`, available `1581404160` bytes, used `247722778624` bytes |
| Free space after | time `2026-12-26T11:52:38Z`, available `332935168` bytes, used `248971247616` bytes |
| Free space delta | available `-1248468992` bytes |
| Door refusal count | `1`, name `agents-stale` |
| Door refusal note | First marker emit used the root register token over a copy worktree path. The emit then passed with the branch register token. |
| Drift refusal note | Both drift refusal rows belong to the proof, not to door errors. |
| Checkin time | `2026-12-26T11:52:38Z` |
| Marlowe checkin | `lifestream-not-answering` exit `1` |
| Oriel checkin | `lifestream-not-answering` exit `1` |
| Lifestream endpoint | `192.168.0.2:8842` refused the connection |

## No seal and no push

Ruan sealed no receipt this turn. Ruan committed and pushed nothing outside the proof copy. The door worktree branch and the seal branch keep their heads.

## Limits

This piece proves the new door on one copy of the door worktree. It also proves one real commit in that copy. It does not prove the live swap or a new live marker.

It does not prove a seal batch or a push. The copy clone uses an alternates file for objects. It does not stand alone without the main object store.

The live door worktree still carries untracked files. Another process could move free space or branch refs between reads.
