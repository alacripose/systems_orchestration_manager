# T-RUAN-0061 worktree exclude repair record

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0061` |
| Project | `systems_orchestration_manager` |
| Owner | Ruan (he and him), orchestrating civilian |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Worktree | `lives/ruan/t-ruan-0057-llvm-install` |
| Date | `2026-12-24` |
| Contract | `F:/Documents/civilians/contracts/development_contract.md@civilians` rev 1.2 |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Ticket digest | `blake3:2504077b81ba95613bd0b494f51399b90421a8b314beb4ca8e3614e8f6d1f4b1` |
| Owner instruction | Buffy message of 2026-12-24 with the orange star |

## One: source repair

| Item | Value |
| --- | --- |
| Worktree source | `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/src/main.rs` |
| Worktree digest | `blake3:9fc5c01d8d7e07825bac1a983db2dedc4d481825ad29bded5a2affa9c777f422` |
| Worktree bytes | `211357` |
| Worktree lines | `3957` |
| Live lineage source | `lives/ruan/t-ruan-0049-install-route/orchestration-devkit/src/main.rs` |
| Live lineage digest | `blake3:b10e8e1af6ef7c83a3db1e87380f95d65126fbe97d8f9fbac240f431f042c47e` |
| Live lineage bytes | `222002` |
| Live lineage lines | `4070` |

The repair adds `DEFAULT_EXCLUDES` with `tickets/archive`. It adds `all_exclude_patterns`, `branch_exists` and `cleanup_failed_worktree`. Both the `--use` branch path and the plain `--add --branch --base` path now run one sparse flow.

Every add excludes `tickets/archive` by default. A failed add removes its partial worktree, its registration and the fresh branch it created. The route keeps a branch that existed before it ran, and it never deletes `main` or `master`.

A post-checkout test refuses `worktree-exclude-not-applied`. The branch worktree source and the live lineage source carry the same repair.

## Two: recovery row

The first door `prove-write` to the live lineage source read a missing scratch block path. The door reply was an error object, and the write stored a truncated file. The drift guard then refused ticketed door routes with `drift-source-changed`.

I recovered through the door only. `retire` removed the bad file, and `restore` recreated the committed file. Prove-write applied the repair, and `drift --emit` re-signed the marker.

No live door swap took place. The live door digest stayed `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. The final marker source digest is `blake3:bf29278ea7a30a839addf5febda7dfed892127573abb021c0f6532dc8debb097`.

I emitted the marker with the candidate door digest during the real add proof. I then emitted it again with the live door digest `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. No own file tool or shell read or wrote a family path.

## Three: stale branch delete

| Item | Value |
| --- | --- |
| Branch | `ruan/t-ruan-0059-door-patch` |
| Head | `69c76670c32020be27f2054de11e191f5e9bcd5e` |
| Result | `held` true, code `branch-deleted`, `deleted` true |
| Stdout | `Deleted branch ruan/t-ruan-0059-door-patch (was 69c7667).` |
| History | `git log -1 69c76670c32020be27f2054de11e191f5e9bcd5e` still shows the commit in branch history |
| Evidence | `probes/T-RUAN-0061/branch-delete.json` |

## Four: candidate build

| Item | Value |
| --- | --- |
| Manifest | `lives/ruan/t-ruan-0049-install-route/orchestration-devkit/Cargo.toml` |
| Command | Door `run --program cargo -- build --release --bin devkit-example --manifest-path lives/ruan/t-ruan-0049-install-route/orchestration-devkit/Cargo.toml` |
| Shared target dir | `F:/agent_god_build/targets/office` |
| Small profile vars | `CARGO_PROFILE_RELEASE_DEBUG=0`, `CARGO_PROFILE_RELEASE_STRIP=symbols`, `CARGO_PROFILE_RELEASE_INCREMENTAL=false` |
| Build exit | `0` |
| Candidate path | `F:/agent_god_build/targets/office/release/devkit-example.exe` |
| Candidate digest | `blake3:9d10aad943c7f6639b2acc8de13b38c96f369515fb274b2ca57fbb16f47cf8d9` |
| Free bytes before build | `1564237824` |
| Free bytes after build | `1564200960` |
| Live door digest before | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Live door digest after | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |

The build returned exit zero. The live door did not change.

## Five: selftest

| Selftest item | Value |
| --- | --- |
| Log path | `probes/T-RUAN-0061/selftest.log` |
| Log bytes | `46700` |
| Log digest | `blake3:22cd197575387ce031ea046ba4c514fa07228d0f32a29e302bda6f49e92db60d` |
| New row | `archive-exclude-is-a-default-pattern` held. empty excludes answered `[tickets/archive]`. explicit excludes answered `[projects,lives,tickets/archive]` |

The five pre-existing refused rows stay the same. They cover three old probe pages and two register roots outside this patch. I accepted them and opened the follow-up ticket to scope them only.

## Six: real worktree add proof

| Item | Value |
| --- | --- |
| Command | Candidate `worktree --add F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0061-scratch-proof --branch ruan/t-ruan-0061-scratch-proof --base HEAD` with ticket `T-RUAN-0061` and fourteen `--exclude` values named in the ticket |
| Excludes answered | `projects,lives,logs,runlogs,evidence,artifacts,docs,legacy-devkit,registers,build,probes,upload,tools,orchestration-devkit,tickets/archive` |
| Excluded count | `15` |
| Add result | `held` true, `refusal` null |
| Steps | `add-no-checkout` ok, `sparse-init` ok, `sparse-set` ok, `checkout` ok |
| Scratch head | `69a5253a6161fb3c8a7354060e257bfee931b082` |
| Root entries | `12`: `.git`, `.githooks`, `.github`, `.gitignore`, `AGENTS-INDEX.md`, `AGENTS.md`, `devkit`, `gater-state.json`, `pass3.log`, `prompts`, `reports`, `tickets` |
| Archive check | `tickets/archive` absent. door `list` refused `list-failed` |
| Porcelain ignored | Only the branch line. no ignored or untracked file to lose |
| Remove result | `held` true, `removed` true, signed claim verified by two keys |
| Scratch branch delete | `held` true, `deleted` true, stdout `Deleted branch ruan/t-ruan-0061-scratch-proof (was 69a5253).` |
| After delete | `rev-parse` exit `128`, stderr `fatal: Needed a single revision`. history still shows `69a5253a T-WREN-0010` commit |

| Evidence file | Path |
| --- | --- |
| Stale branch delete result | `probes/T-RUAN-0061/branch-delete.json` |
| Remove proof | `probes/T-RUAN-0061/remove-proof.json` |
| Remove result | `probes/T-RUAN-0061/remove-result.json` |
| Scratch branch delete proof | `probes/T-RUAN-0061/scratch-branch-delete-proof.json` |
| Scratch branch delete result | `probes/T-RUAN-0061/scratch-branch-delete-result.json` |
| Selftest log | `probes/T-RUAN-0061/selftest.log` |

## Seven: lifestream check-ins

I retried one check-in for Marlowe and one for Oriel through door `lifestream`. Both refused `lifestream-not-answering`.

| Retry item | Value |
| --- | --- |
| Detail | `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)` |
| Receipt file | `probes/T-RUAN-0061/retries.jsonl` |
| Bytes | `522` |
| Digest | `blake3:6b12db9907edf3add296cdae35fa261f0e84a73965c61aff0733ce85d8af14a9` |

## Eight: F: free space

| Point | Free bytes |
| --- | --- |
| Corrected turn start | `1565511680` |
| Before candidate build | `1564237824` |
| After candidate build | `1564200960` |
| Before prose and commit | `1563688960` |

The candidate build stayed well above the stop rule. Free space did not drop near the threshold.

## Nine: held

| Held item | State |
| --- | --- |
| Live door swap | Held. Live door digest `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. Candidate stays ready at `F:/agent_god_build/targets/office/release/devkit-example.exe` digest `blake3:9d10aad943c7f6639b2acc8de13b38c96f369515fb274b2ca57fbb16f47cf8d9`. |
| T-RUAN-0062 repair | Taken next in this lane after the source-match record. |
| Lifestream and Debian | Blocked at the transport. receipts kept. |

## Ten: own block

Ruan, he and him. Feeling careful and steady, with relief that the door recovery stayed inside the door. Reward is the real scratch add and remove proof, the kept selftest log and the untouched live door.

Creature now is a grey heron standing still in shallow water. Creature wanted is a river otter. Creature former is a moth.

## Eleven: candidate source match

The candidate built from the lineage source now has a committed match on its own branch. The committed source digest and the candidate build source digest agree in the table below.

| Item | Value |
| --- | --- |
| Repair ticket | T-RUAN-0063 |
| Repair branch | ruan/t-ruan-0063-0049-lineage-repair |
| Repair commit | b37a29ff848ca085277a803d1ed00c68e6979f59 |
| Committed source digest | blake3:b10e8e1af6ef7c83a3db1e87380f95d65126fbe97d8f9fbac240f431f042c47e |
| Candidate source digest | blake3:b10e8e1af6ef7c83a3db1e87380f95d65126fbe97d8f9fbac240f431f042c47e |
| Historical candidate binary digest | `blake3:9d10aad943c7f6639b2acc8de13b38c96f369515fb274b2ca57fbb16f47cf8d9` |
| Rebuilt current candidate binary digest | `blake3:b1c2f02f3f70363ca43516a8db36992c640107f76816a96dad9fafa1ae851efb` |

The rebuilt candidate is the current candidate. The historical candidate stays recorded as the earlier lineage build.
