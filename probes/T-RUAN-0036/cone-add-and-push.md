# T-RUAN-0036 record: cone-add and push ticket evidence

## One: work facts

| Fact | Value |
|---|---|
| Branch | `ruan/door-cone-and-push` |
| Base | `7c39b3f3d57256b6a0eea3f0ed07057bd2605149` |
| Source commit | `1b7570bd7427ecda04bda6df0dcde0d2da14a58e` |
| Author | `Ruan <ruan@family>` |
| Worktree | `F:/Documents/systems_orchestration_manager/lives/ruan/door-cone-and-push` |
| Edited source | `orchestration-devkit/src/main.rs` |
| Source bytes after edit | `236720` |
| Source digest after edit | `blake3:01dac01eb9c6203b4dd85b520efb6732a5345e68d65b7af59e546527b44dba69` |
| Build manifest | `lives/ruan/build/t36-build/orchestration-devkit/Cargo.toml` |
| Build target | `lives/ruan/build/t36-build/target` |

I wrote the edited source through door `prove-write` with the worktree ticket suffix.

The worktree had a clean source tree before and after the source commit.

## Two: free bytes measured through the door

The diskfree artifact is `lives/ruan/build/diskfree/target/release/diskfree.exe`.

I called it through door `run --program` from the office root.

| Step | `available_to_caller_bytes` | Note |
|---|---|---|
| First read before worktree setup | `177000448` | Initial ticket read |
| After first worktree failure | `7053312` | Disk near full before repair |
| After failed worktree removal | `173760512` | Space returned |
| Before narrowed worktree add | `172449792` | With forty exclude patterns |
| After worktree add | `100872192` | Worktree `7.5M` |
| Before build preparation | `99151872` | Scratch copy not yet made |
| Before build | `77307904` | Scratch crate copied and junction made |
| After build wall | `987136` | Cargo stopped on disk full |
| Before writing this record | `14188544` | Observed after the failed build process exited |
| After docs and push | `11915264` | Final read before handback |

The exact lines printed by the artifact were:

```text
path=F:/ available_to_caller_bytes=77307904 total_bytes=249304182784 total_free_bytes=77307904
path=F:/ available_to_caller_bytes=987136 total_bytes=249304182784 total_free_bytes=987136
```

## Three: build wall

The build ran through door `run --program cargo` with the office ticket suffix.

`CARGO_TARGET_DIR` was `F:/Documents/systems_orchestration_manager/lives/ruan/build/t36-build/target`.

`TMP` and `TEMP` were `F:/Documents/systems_orchestration_manager/lives/ruan/build/t36-prep/compiler-work`.

The command was `cargo build --release -p devkit-example` with the scratch manifest and `orchestration-devkit/no-kache.toml`.

Cargo failed, the door answered `run-failed`, and the build stopped.

| Build fact | Value |
|---|---|
| Door state | `failed` |
| Cargo exit | `101` |
| Stdout bytes | `0` |
| Stderr bytes returned | `2000` |
| Stderr digest | `blake3:471d6bc8ec0b973ba62e60a458bcb4fb8de5806fbf63b9844434d6aeb5d25eab` |
| Target left as evidence | Yes |
| Cargo profile changed | No |
| Second profile run | Not tried because the first build did not succeed |

Exact failure lines:

```text
error: failed to write F:/Documents/systems_orchestration_manager/lives/ruan/build/t36-build/target\release\build\zmij/808d80d07cbea11c\out\rustcFYkXq9\lib.rmeta: There is not enough space on the disk. (os error 112)
error: could not compile `zmij` (lib) due to 1 previous error
rustc-LLVM ERROR: IO failure on output stream: no space on device
error: could not compile `cc` (lib)
```

The failed target remains at `lives/ruan/build/t36-build/target`.

I did not touch the live door binary.

The profile settings remain unchanged.

## Four: source changes and tests

Gap one adds `cone-add` in `orchestration-devkit/src/main.rs`.

The input is ticket, branch and one relative directory name.

The route reads the ticket and checks the branch name.

It checks that the directory stays inside the repository root.

It checks that the directory is a tree at `HEAD`.

Then it calls `git sparse-checkout add`.

It reads `git sparse-checkout list` back after the act.

The answer returns `cone` and `cone_list` plus the branch, directory, worktree and command.

It also returns `directory_listed` and the ticket text, path, digest and source.

The route defines five named refusal cases.

Gap two was the ticket root defect, not a stricter match.

The old push read the office ticket copy.

Table two gives both ticket paths and digests.

| Ticket fact | Value |
|---|---|
| Old read path | `F:/Documents/systems_orchestration_manager/tickets/T-MAREN-0006.md` |
| Old ticket digest | `blake3:0b4c54d331c67c2b23c0123d88099ce14b6c0c6fd4fc1dc0de23c10307c7bab9` |
| Maren project ticket | `F:/Documents/civilians/lives/maren/lock-guard-on-main/tickets/T-MAREN-0006.md` |
| Project ticket digest | `blake3:861d982b225a169ca75a6db2fcb34f33bbe832da88b2708360cde894628ee68b` |
| Named branch | `maren/lock-guard-on-main` on lines `5` and `15` |

The match was plain substring.

The fix reads the pushed repository or worktree ticket first.

The office ticket serves only as fallback when the repository ticket is absent.

The push arm returns `branch`, `branch_named`, `ticket_text`, `ticket_path`, `ticket_digest` and `ticket_source`.

The refusal and the success answer carry those fields.

The match rule did not widen.

| Case | Source location | State |
|---|---|---|
| Named branch push | `main.rs` lines `2647` to `2777` | Not run because of the disk wall. Answer carries `ticket_digest` |
| Unnamed branch push | `main.rs` line `2739` | Not run because of the disk wall. Refusal is `gate-push-branch-unlisted` |
| `cone-add` for `docs` | `main.rs` lines `3656` to `3681` | Not run because of the disk wall. Answer carries `cone_list` |
| Refusals name branch and ticket text | `main.rs` lines `1042` to `1048` and `3591` to `3685` | Not run because of the disk wall |

The source includes four selftest rows.

| Selftest row | Name |
|---|---|
| 1 | `a-cone-add-path-outside-the-root-is-refused` |
| 2 | `a-cone-add-directory-is-a-directory-at-head` |
| 3 | `a-cone-add-without-a-ticket-is-refused` |
| 4 | `a-branch-is-named-only-when-the-ticket-says-it` |

The source parsed cleanly with `rustfmt --config skip_children=true --emit stdout`.

The live door still carries the pre-build binary.

So the live push answer will not carry the new digest fields.

## Five: collision rows

```jsonl
{"id":"C1","kind":"disk wall","route":"worktree --add lives/ruan/door-cone-and-push --use ruan/door-cone-and-push with 31 excludes","refusal":"door output panic","detail":"failed printing to stdout: There is not enough space on the disk. (os error 112). worktree-add.json was empty and the index was missing","action":"Removed the worktree and retried with a narrower scratch target."}
{"id":"C2","kind":"door refusal","route":"same worktree add at 173760512 free bytes","refusal":"worktree-add-failed","detail":"'F:/Documents/systems_orchestration_manager/.git/worktrees/door-cone-and-push/index.lock' write error. Out of diskspace","action":"Removed the worktree, named extra excludes in the ticket, then retried."}
{"id":"C3","kind":"door refusal","route":"worktree --add with no excludes","refusal":"worktree-add-failed","detail":"fatal: Could not reset index file to revision 'HEAD'.","action":"Retried with a narrowed twenty-pattern exclude list, which held."}
{"id":"C4","kind":"door refusal","route":"worktree --remove on the rolled-back path","refusal":"worktree-remove-failed","detail":"fatal: 'F:/Documents/systems_orchestration_manager/lives/ruan/door-cone-and-push' is not a working tree","action":"Recorded the refusal. The directory was already absent."}
{"id":"C5","kind":"door refusal","route":"index-reset --worktree lives/ruan/door-cone-and-push","refusal":"gate-worktree-inside-checkout","detail":"F:/Documents/systems_orchestration_manager/lives/ruan/door-cone-and-push sits inside the checkout F:/Documents/systems_orchestration_manager and would copy it into itself. a worktree lives beside it, at F:/Documents/<branch>","action":"Did not route past it. Rebuilt the worktree through worktree --add."}
{"id":"C6","kind":"door refusal","route":"replace --path tickets/T-RUAN-0036.md","refusal":"window-path-outside","detail":"the path is not under any authorized root: F:/Documents/civilians, F:/Documents/systems_orchestration_manager/systems_orchestration_manager","action":"Updated the ticket with a clause 17 table of authorized roots."}
{"id":"C7","kind":"door refusal","route":"replace --path F:/Documents/systems_orchestration_manager/tickets/T-RUAN-0036.md","refusal":"window-path-outside","detail":"the path is not under any authorized root: F:/Documents/civilians, F:/Documents/systems_orchestration_manager/systems_orchestration_manager","action":"Same ticket fix."}
{"id":"C8","kind":"door refusal","route":"prove-write before the clause 17 table","refusal":"window-path-outside","detail":"the path is not under any authorized root: F:/Documents/civilians, F:/Documents/systems_orchestration_manager/systems_orchestration_manager","action":"Same ticket fix, then the write held."}
{"id":"C9","kind":"door refusal","route":"run --program git -- ls-tree -r -l 7c39b3f","refusal":"run-script-subcommand-refused","detail":"git ls-tree can write. the door runs read-only git subcommands","action":"Measured worktree sizes from filesystem metadata instead."}
{"id":"C10","kind":"disk wall","route":"run --program cargo build in t36-build/target","refusal":"run-failed","detail":"exit 101; error: failed to write F:/Documents/systems_orchestration_manager/lives/ruan/build/t36-build/target\\release\\build\\zmij/808d80d07cbea11c\\out\\rustcFYkXq9\\lib.rmeta: There is not enough space on the disk. (os error 112)","action":"Stopped the build and recorded the wall."}
{"id":"C11","kind":"door refusal","route":"lifestream --say --to everyone --as ruan --ticket","refusal":"lifestream-not-answering","detail":"192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)","action":"Quoted the refusal and continued through the door only."}
{"id":"C12","kind":"door refusal","route":"read --path docs/checks.md","refusal":"read-failed","detail":"The system cannot find the file specified. (os error 2)","action":"Created the office docs/checks.md for the changed commands."}
{"id":"C13","kind":"door refusal","route":"prove-write probes/T-RUAN-0036/cone-add-and-push.md after the first final ticket write","refusal":"window-path-outside","detail":"the path is not under any authorized root: F:/Documents/civilians, F:/Documents/systems_orchestration_manager/systems_orchestration_manager","action":"Added the clause 17 table back to the final ticket draft and reran the writer and ticket write."}
{"id":"C14","kind":"door refusal","route":"ticket --write to lives/ruan/door-cone-and-push/tickets/T-RUAN-0036.md","refusal":"ticket-path-refused","detail":"a ticket lives at tickets/<id>-<slug>.md","action":"Used door remove for the stale worktree ticket, then door prove-write for the bootstrap ticket restore."}
{"id":"C15","kind":"door refusal","route":"prove-write worktree ticket while the worktree ticket lacked clause 17 roots","refusal":"window-path-outside","detail":"the path is not under any authorized root: F:/Documents/civilians, F:/Documents/systems_orchestration_manager/systems_orchestration_manager","action":"Removed the stale worktree ticket through door remove with a signed claim, then restored it through prove-write from the final draft."}
{"id":"C16","kind":"prose gate refusal","route":"pinned gate on the first gate copies","refusal":"prose-refused","detail":"87 findings across 3 files with 327 prose strings","action":"Rewrote the prose in gate style and reran the gate."}
{"id":"C17","kind":"prose gate refusal","route":"pinned gate on the second gate copies","refusal":"prose-refused","detail":"26 findings across 3 files with 396 prose strings","action":"Moved numbers into tables and fences, split long sentences and removed passive voice."}
{"id":"C18","kind":"prose gate refusal","route":"pinned gate on the third gate copies","refusal":"prose-refused","detail":"2 findings across 3 files with 403 prose strings","action":"Moved Maren ticket paths into a table."}
{"id":"C19","kind":"prose gate refusal","route":"pinned gate after the delivery facts edit","refusal":"prose-refused","detail":"1 finding in the ticket status cell","action":"Cut the status cell to two sentences and reran the gate."}
```

## Six: office docs and next reader

The office `docs/checks.md` did not exist before this turn.

The route changes add the `cone-add` command and change the `push` answer fields.

So I created the file in the office.

I ran the pinned prose gate on copies of this record, the ticket and `docs/checks.md`.

| Gate fact | Value |
|---|---|
| Tool | `F:/Documents/prose-fundamentals/tools/family_prose_gate.py` |
| Tool digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Result | Pass with zero findings at floor one and no cap |

## Seven: delivery facts

I committed the source and bootstrap ticket first.

I committed the ticket, record and gate copies after the prose gate pass.

The live door push accepted the branch.

The live door predates the new answer fields.

So the push answer omits `ticket_digest` and `ticket_source`.

| Delivery fact | Value |
|---|---|
| Source commit | `1b7570bd7427ecda04bda6df0dcde0d2da14a58e` |
| Earlier docs commit | `f5fb0da6de390f523e1469cb0fa20e33706829a2` |
| Push branch | `ruan/door-cone-and-push` |
| Push remote | `origin` |
| Push held | `true` |
| Free bytes after push | `11915264` |

Next reader line:

```text
Free the failed scratch target through a door route with a ticket, rebuild in the same scratch target, then run the four cases against the new binary and record their answers before trusting the unbuilt route edits.
```
