# T-RUAN-0036: door cone-add and push ticket evidence

| Field | Value |
|---|---|
| Status | Source and docs committed and branch pushed. Build stopped at the scratch disk wall, so runtime cases remain unverified. |
| Opened | 2026-12-22 by Ruan on Buffy direction |
| Project | `systems_orchestration_manager` |
| Subject repository | `F:/Documents/civilians` |
| Branch | `ruan/door-cone-and-push` |
| Worktree | `lives/ruan/door-cone-and-push` |
| Base | `7c39b3f3d57256b6a0eea3f0ed07057bd2605149` |
| Source commit | `1b7570bd7427ecda04bda6df0dcde0d2da14a58e` |
| Commit author | `Ruan <ruan@family>` |

## One: instruction and governing words

Buffy is an orchestrating civilian and a separate AI agent.

She gave two door gaps and their cases.

Gap one adds a `cone-add` route for a sparse-checkout cone.

Gap two makes the `push` refusal name its ticket and digest.

I read the governing documents through the door.

| Document | Bytes | Lines | Digest |
|---|---|---|---|
| Contract revision `1.2` | `85367` | `1965` | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office `AGENTS.md` | `55748` | `574` | `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059` |
| Worktree `AGENTS.md` | `56321` | `574` | `blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112` |
| Prose gate tool | | | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |

Rule of Three, verbatim: "the third pattern instance triggers refactoring and deduplication, never the first or second."

Every read and act went through the door from the office root.

The record names each scratch file copy.

The door rule, branch-only rule, contract hash, no-temp rule and no-C rule held.

I used no Codex or Claude Code.

## Two: Gap 1, the `cone-add` route

The route lives in `orchestration-devkit/src/main.rs`.

It takes a ticket, a branch and one relative directory name.

The canonical flag is `--directory`.

The flags `--dir` and `--path` also name the directory.

The optional `--worktree` or `--root` flag names the worktree.

The route reads the ticket through `ticket_for_repo`.

That helper reads the worktree ticket before the office ticket.

The route refuses an absent ticket as `cone-add-ticket-absent`.

It refuses a path outside the repository root as `cone-add-outside-cone-scope`.

It refuses a name that is not a tree at `HEAD` as `cone-add-not-a-directory`.

The route calls `git sparse-checkout add` and never `sparse-checkout set`.

It reads `git sparse-checkout list` back after the act.

The answer returns `cone`, `cone_list`, `directory_listed`, branch, directory, worktree and command.

The answer also returns the ticket text, path, digest and source.

Every refusal names the branch and the ticket text.

| Source fact | Value |
|---|---|
| Route arm | `main.rs` line `3574` |
| Ticket helper | `main.rs` line `946` |
| Worktree lookup | `main.rs` line `976` |
| Scope helper | `main.rs` line `992` |
| Ticket refusals | `main.rs` lines `3591`, `3598` and `3620` |
| Scope refusal | `main.rs` lines `3641` to `3647` |
| Directory refusal | `main.rs` line `3650` |
| Add command | `main.rs` line `3658` |
| Readback command | `main.rs` line `3667` |
| Answer fields | `main.rs` lines `3673` to `3681` |
| Route names | `main.rs` line `416` |
| Route flags | `main.rs` line `1104` |

## Three: Gap 2, where `push` read the ticket

The old push arm read the office ticket at `door_root()/tickets/<id>.md`.

It matched the branch with `ticket_text.contains(&branch)`.

For the Maren case the old route read the office copy.

Table one gives the paths, digests and named lines.

Table one shows that the project ticket names `maren/lock-guard-on-main`.

The match was a plain substring, not a stricter rule.

The defect was the root, not the match.

The old route read the office ticket before the worktree ticket could land.

The fix keeps the substring match and reads the pushed repository or worktree ticket first.

The office ticket serves only as a fallback when the repository ticket is absent.

The push arm calls `ticket_for_repo` for the ticket.

The refusal and success answer now return `branch`, `branch_named`, `ticket_text`, `ticket_path`, `ticket_digest` and `ticket_source`.

The rule did not widen.

A branch the ticket does not name still draws `gate-push-branch-unlisted`.

| Ticket fact | Value |
|---|---|
| Old read path | `F:/Documents/systems_orchestration_manager/tickets/T-MAREN-0006.md` |
| Old ticket digest | `blake3:0b4c54d331c67c2b23c0123d88099ce14b6c0c6fd4fc1dc0de23c10307c7bab9` |
| Maren project ticket | `F:/Documents/civilians/lives/maren/lock-guard-on-main/tickets/T-MAREN-0006.md` |
| Project ticket digest | `blake3:861d982b225a169ca75a6db2fcb34f33bbe832da88b2708360cde894628ee68b` |
| Named branch | `maren/lock-guard-on-main` on lines `5` and `15` |
| Helper line | `main.rs` line `946` |
| Push arm | `main.rs` lines `2647` to `2777` |
| Ticket reads | `main.rs` lines `2698` and `2709` |
| Refusal fields | `main.rs` line `2739` |
| Success fields | `main.rs` line `2768` |

## Four: cases and tests

The table lists the four owner cases.

The build hit the disk wall before these cases could run.

Each case remains unverified at runtime.

| Case | Expected | State |
|---|---|---|
| Named branch push | Accepted. Answer carries `ticket_digest` | Source present. Not run because of the disk wall |
| Unnamed branch push | Refused as `gate-push-branch-unlisted` with branch and ticket text | Source present. Not run because of the disk wall |
| `cone-add` for `docs` | Cone list contains `docs` | Source present. Not run because of the disk wall |
| Every refusal | Branch and ticket text named | Source present. Not run because of the disk wall |

| Selftest row | Location |
|---|---|
| `a-cone-add-path-outside-the-root-is-refused` | Wired line `199`, defined line `1052` |
| `a-cone-add-directory-is-a-directory-at-head` | Wired line `199`, defined line `1052` |
| `a-cone-add-without-a-ticket-is-refused` | Wired line `199`, defined line `1052` |
| `a-branch-is-named-only-when-the-ticket-says-it` | Wired line `199`, defined line `1052` |

The edited source passed a `rustfmt --config skip_children=true --emit stdout` parse check.

The build ran in scratch at `lives/ruan/build/t36-build/target`.

Cargo failed and the door answered `run-failed`.

The exact failure line is:

```text
error: failed to write F:/Documents/systems_orchestration_manager/lives/ruan/build/t36-build/target\release\build\zmij/808d80d07cbea11c\out\rustcFYkXq9\lib.rmeta: There is not enough space on the disk. (os error 112)
```

The build stopped at that line, as directed.

I did not change the Cargo profile.

I did not try the second profile run because the first build did not succeed.

The door measured free bytes before and after the build.

| Build fact | Value |
|---|---|
| Free bytes before build | `77307904` |
| Free bytes after build | `987136` |
| Cargo exit | `101` |
| Door refusal | `run-failed` |
| Live door binary | Untouched |

## Five: clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-RUAN-0036`. `F:/Documents/systems_orchestration_manager`. Subject repository `F:/Documents/civilians` |
| 2. Owner instruction | Buffy gave the two door gaps and cases as an orchestrating civilian. |
| 3. Governing clause | Contract revision 1.2 digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`. Office `AGENTS.md` digest `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059`. Worktree `AGENTS.md` digest `blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112`. |
| 4. Exact objective | Add the `cone-add` route and fix the `push` ticket read so a named branch lands. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/systems_orchestration_manager/docs`, `F:/Documents/systems_orchestration_manager/tickets`, `F:/Documents/systems_orchestration_manager/orchestration-devkit`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/src`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/target`, `F:/Documents/systems_orchestration_manager/lives/ruan/build`, `F:/Documents/systems_orchestration_manager/lives/ruan/build/t36-prep`, `F:/Documents/systems_orchestration_manager/lives/ruan/build/t36-build`, `F:/Documents/systems_orchestration_manager/lives/ruan/door-cone-and-push`, `F:/Documents/systems_orchestration_manager/lives/ruan/door-cone-and-push/tickets`, `F:/Documents/systems_orchestration_manager/lives/ruan/door-cone-and-push/orchestration-devkit`, `F:/Documents/systems_orchestration_manager/lives/ruan/door-cone-and-push/orchestration-devkit/src`, `F:/Documents/systems_orchestration_manager/lives/ruan/door-cone-and-push/probes/T-RUAN-0036`, `F:/Documents/systems_orchestration_manager/lives/ruan/door-cone-and-push/probes/T-RUAN-0036/gate`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals` |
| 6. Permitted tools | `read`, `list`, `hash`, `run`, `worktree`, `prove-write`, `write`, `replace`, `ticket`, `commit`, `push`, `envelope`, `lifestream`, `drift`, `script`, `selftest`, `remove` |
| 7. Source material | `orchestration-devkit/src/main.rs`, `orchestration-devkit/src/act.rs`, `orchestration-devkit/Cargo.toml`, `F:/Documents/civilians/contracts/development_contract.md` |
| 8. Dependencies | Door binary, release keys, diskfree artifact, cargo, rustc and git. |
| 9. Expected changes | Branch adds `cone-add`, push ticket evidence, tests, ticket and probes. Office gets ticket and `docs/checks.md`. |
| 10. Acceptance criteria | Pass the four owner cases or quote and record the disk wall. |
| 11. Tests and probes | Route selftests plus this record. Build wall recorded. Prose gate passed. |
| 12. Evidence requirements | Source digest, free bytes before and after, collision rows, push answer and gate copies. |
| 13. External side effects | Branch commits, branch push, office ticket and office `docs/checks.md`. |
| 14. Human approvals | Buffy direction of 2026-12-22. |
| 15. Delegation | None |
| 16. Risks | The build wall leaves the new routes unbuilt and unverified at runtime. |
| 17. Completion and refusal | Finish on the branch with ticket, probes, commit and push. Never use `main`, Codex or Claude Code, or route past a refusal. |

## Six: delivery and next reader

I committed the source and bootstrap ticket as `1b7570bd7427ecda04bda6df0dcde0d2da14a58e` by `Ruan <ruan@family>`.

The record lives in the probe folder.

| Delivery fact | Value |
|---|---|
| Record path | `probes/T-RUAN-0036/cone-add-and-push.md` |
| Office checks path | `docs/checks.md` |

It carries the build wall, free-space table, collision rows and the four cases.

The office `docs/checks.md` did not exist before this turn.

I created it to name the new `cone-add` command and the changed `push` answer fields.

The lifestream sign-in attempt refused with `lifestream-not-answering`.

I continued through the door only.

Next reader line:

```text
Free the failed scratch target through a door route with a ticket, rebuild in the same scratch target, then run the four cases against the new binary and record their answers before trusting the unbuilt route edits.
```
