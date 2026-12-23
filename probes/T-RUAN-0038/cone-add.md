# T-RUAN-0038 record: cone-add extension route

## One: work facts

| Fact | Value |
|---|---|
| Branch | `ruan/door-wall-routes` |
| Base | `e713deb3b37234a9e25de5727c8cf15bea68732a` |
| Source commit | `f98b831bd05fbac5289b9bf71a2276250ba220c3` |
| Worktree | `F:/Documents/systems_orchestration_manager/lives/ruan/remove-declared-tree` |
| Author | `Ruan <ruan@family>` |
| Route | `cone-add` |
| Route record | `probes/T-RUAN-0038/cone-add.md` |
| Break rows | `probes/T-RUAN-0038/breach-rows.md` |
| Evidence folder | `probes/T-RUAN-0038/evidence` |
| Gate folder | `probes/T-RUAN-0038/gate` |
| Build target | `lives/ruan/build/t40-build/target` |
| Built door bytes | `7692800` |
| Built door digest | `blake3:a72f58db7f090993b0e42c64e758a883c54d374870939caa68a6e2c966c4ae3d` |
| Marker digest | `blake3:70073657e0e36bd67036038483f0be3dfb64e417141abecf9f0c96485eccab51` |
| Prose gate tool digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |

I wrote the source through door `prove-write` with the worktree ticket suffix.

| Source file | Bytes | Digest |
|---|---|---|
| `main.rs` | `247033` | `blake3:cfd825c250c2ad938c208cb88046209b206afbf80eb21e5303d013231a9434f4` |
| `act.rs` | `219854` | `blake3:2bd8ac9ff289625716148190bac9de0ca075a15cafb9b6820aa1e3578c297fb5` |
| `count_objects.rs` | `6893` | `blake3:9a1ca0b974c61d0da7e705d04fc02ed694025a92989a8bebe59252fbc4150fe4` |

I used no Codex or Claude Code.

I worked only on the branch and never on `main`.

## Two: free bytes measured through the door

The diskfree artifact is `lives/ruan/build/diskfree/target/release/diskfree.exe`.

I called it through door `run --program` from the office root.

Perrin was removing three rebuildable copies on F: at the same time.

The free reading moved for his reason as well as mine.

I did not touch his tree and did not remove anything of his.

| Step | `available_to_caller_bytes` | Note |
|---|---|---|
| First build attempt start | `3929219072` | Shared target path used by office cargo config |
| After failed first build | `3854700544` | Cargo exit `101` |
| Before fixed build | `3607592960` | Target overridden to `t40-build` |
| After compile-error build | `2672996352` | First borrow error |
| After clear and final build start | `2425085952` | Build held at `1691951104` after |
| After door tests | `2699718656` | Free moved up for Perrin removal too |
| Fresh pair after tests | `3091488768` | Two fresh reads matched exactly |

The matching fresh pair printed:

```text
path=F:/ available_to_caller_bytes=3091488768 total_bytes=249304182784 total_free_bytes=3091488768
path=F:/ available_to_caller_bytes=3091488768 total_bytes=249304182784 total_free_bytes=3091488768
```

## Three: build and failed-target clearing

The first build read the office `.cargo/config.toml`.

That file points `target-dir` and `build-dir` at `F:/agent_god_build/targets/office`.

It also sets `rustc-wrapper = "kache"`.

The first rustc process failed and cargo returned an error exit.

It left about `6.7M` in the shared target path.

I did not remove that shared path. Other work may use it and this piece removes nothing of his.

I fixed the build with explicit `--config` values for `build.target-dir` and `build.build-dir`.

The build also used `debug=false`, `strip="symbols"` and `incremental=false`.

It used one target folder under `lives/ruan/build/t40-build/target`.

I cleared each failed `t40-build` target through door `remove-tree` with this ticket and a signed claim.

| Clear fact | Value |
|---|---|
| First clear files | `3` |
| First clear digest | `blake3:54e4a39d412e3a8980418c1fc8895fba6bcdeed30f730d31fe02b055d28f8a98` |
| Later clears | `666` files each |
| Later clear digest | `blake3:fb01a5843000b80da3546bd9056e544be4eeaedf73f6316337741de96e6e4476` |
| Final cargo exit | `0` |
| Installed door bytes | `7692800` |
| Installed door digest | `blake3:a72f58db7f090993b0e42c64e758a883c54d374870939caa68a6e2c966c4ae3d` |
| Marker parent | `f98b831bd05fbac5289b9bf71a2276250ba220c3` |
| Marker source digest | `blake3:219cb93e491270f2099e64b16a3a1dabed3b16e159bd1ead04c4facdcf29da4e` |
| Selftest | `450/450` held |
| Selftest log digest | `blake3:88569312a38ace480f2d1758a37f962b733839f2760c85c9d6ab3de8871bfe21` |

I installed the new door with the scratch-built door and a temporary marker.

I emitted the official marker after the source commit.

The marker check held true.

## Four: cone-add route and tests

The new code calls `git sparse-checkout add` and never `git sparse-checkout set`.

It reads the cone list before and after the add.

It returns `cone_before`, `cone_after`, `cone`, `cone_list`, `directory_listed` and `old_entries_kept`.

The `held` value is true only when three facts hold.

The add ran and the directory appears in the cone list.

Every old cone entry survives.

The route refuses an outside path with `cone-add-outside-cone-scope`.

It refuses a non-directory with `cone-add-not-a-directory`.

It refuses a missing ticket with `cone-add-ticket-absent`.

| Door test | Answer file | Result |
|---|---|---|
| Outside path `../docs` | `evidence/t40-cone-add-outside.json` | Held false, `cone-add-outside-cone-scope` |
| Non-directory `AGENTS.md` | `evidence/t40-cone-add-not-directory.json` | Held false, `cone-add-not-a-directory` |
| Missing ticket `T-RUAN-9999` | `evidence/t40-cone-add-ticket-absent.json` | Held false, `cone-add-ticket-absent` |
| Relative directory `artifacts` | `evidence/t40-cone-add-success.json` | Held true, `artifacts` added |
| Old cone entries kept | `evidence/t40-cone-add-success.json` | `old_entries_kept` true, `42` to `43` entries |

This is the real repository sanity check for the route.

The worktree is a real repository with a sparse list.

The add extended the list by one entry and kept every old entry.

## Five: read-only ordering and real `.git` fixture

I moved the read-only root check before the AGENTS gate on writes.

This makes a read-only root answer with the read-only refusal first.

| Check | Answer file | Result |
|---|---|---|
| Write probe on read-only root with a stale ticket | `evidence/t40-test-ala-stale.json` | Held false, `scope-read-only` |
| `.git` path removal | `evidence/t40-test-git-path-refusal.json` | Held false, `remove-declared-tree-git-refused` |
| Tree with an on-disk `.git` directory | `evidence/t40-test-git-scan-refusal.json` | Held false, `remove-declared-tree-git-refused` |

I created a real `.git` directory fixture at `F:/agent_god_build/t40-ruan-git-fixture` through door `prove-write`.

It holds `.git/HEAD` and `note.txt`.

I left the fixture in place and removed nothing.

The path refusal reads:

```json
{"detail":"F:/agent_god_build/t40-ruan-git-fixture/.git is or lies inside a .git directory","held":false,"refusal":"remove-declared-tree-git-refused"}
```

The tree-scan refusal reads:

```json
{"detail":"F:/agent_god_build/t40-ruan-git-fixture holds a .git directory","held":false,"refusal":"remove-declared-tree-git-refused"}
```

The read-only refusal reads:

```json
{"detail":"F:\\ala-cities-target\\t40-ruan-write-probe.txt is under read-only declared root ala-cities-target; only list and read answer there","held":false,"refusal":"scope-read-only"}
```

## Six: collision rows

```jsonl
{"id":"C1","kind":"build wall","route":"first cargo build from worktree manifest","refusal":"rustc 0xc000012d and cargo exit 101","detail":"Office .cargo/config.toml sent output to F:/agent_god_build/targets/office/build and used kache.","action":"Overrode build.target-dir and build.build-dir to t40-build with build.rustc-wrapper removed."}
{"id":"C2","kind":"compile failure","route":"cargo build of count_objects.rs","refusal":"error E0505 cannot move out of refused because it is borrowed","detail":"Two builds stopped on the borrow error.","action":"Changed the key to an owned String, cleared each target through door remove-tree with this ticket, then rebuilt."}
{"id":"C3","kind":"door refusal","route":"prove-write to the office door path","refusal":"write-short","detail":"Access is denied. (os error 5): nothing was written, the old record stands, and the partial file is removed","action":"Quoted the refusal and retried the install; the retry held true."}
{"id":"C4","kind":"door refusal","route":"live door after source staging in old build copy","refusal":"drift-source-changed","detail":"The live door reads source under lives/ruan/build/t36-build.","action":"Restored the old copy source and built from the worktree manifest into t40-build."}
{"id":"C5","kind":"door refusal","route":"official marker after source commit","refusal":"drift-parent-changed","detail":"The marker carried base e713deb and the worktree head became f98b831.","action":"Re-emitted the official marker and the check held true."}
{"id":"C6","kind":"selftest side effect","route":"selftest pattern counter","refusal":"none","detail":"Selftest changed evidence/patterns.txt count from 122 to 123.","action":"Restored the file to HEAD bytes through door prove-write."}
{"id":"C13","kind":"prose gate refusal","route":"pinned gate on first T-RUAN-0038 gate copies","refusal":"prose-refused","detail":"8 findings across 3 files with 357 prose strings","action":"Shortened sentences, moved numbers to tables, made passive phrases active and reran the writer and gate."}
{"id":"C14","kind":"prose gate refusal","route":"pinned gate on second T-RUAN-0038 gate copies","refusal":"prose-refused","detail":"2 findings: paragraph budget and passive voice","action":"Split the paragraph and made the sentence active; the gate then passed with zero findings."}
```

## Seven: prose gate and readings

| Gate or reading | Value |
|---|---|
| Prose writer and pinned gate | Run through door `script` stream |
| Gate tool | `F:/Documents/prose-fundamentals/tools/family_prose_gate.py` |
| Gate tool digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Lifestream attempt | Refused `lifestream-not-answering` at `192.168.0.2:8842` with os error `10061` |
| Debian read | Held true, `Debian GNU/Linux 13 (trixie)` |
| Debian read digest | `blake3:d23b2bc9b14f1e18b5fa208ae2a145dfc7e09bacd1edb9063e6a6277eadc36d9` |
| Debian host | `192.168.0.15` |

The evidence file quotes the lifestream refusal.

I claim no lifestream pass.

The Debian read is in `evidence/t40-debian-read.json`.

## Eight: delivery and next reader

I committed the source first on branch `ruan/door-wall-routes`.

The records, tickets, evidence and gate copies follow in the delivery commit.

The work never touched `main`.

Next reader line:

```text
Cone-add now extends the sparse list with old entries kept and refuses outside paths, non-directories and missing tickets.
```
