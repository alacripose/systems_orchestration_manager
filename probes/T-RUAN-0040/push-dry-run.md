# T-RUAN-0040 record: push dry-run route

## One: work facts

| Fact | Value |
|---|---|
| Branch | `ruan/door-wall-routes` |
| Base | `e713deb3b37234a9e25de5727c8cf15bea68732a` |
| Source commit | `f98b831bd05fbac5289b9bf71a2276250ba220c3` |
| Worktree | `F:/Documents/systems_orchestration_manager/lives/ruan/remove-declared-tree` |
| Author | `Ruan <ruan@family>` |
| Route | `push --dry-run` |
| Route record | `probes/T-RUAN-0040/push-dry-run.md` |
| Evidence folder | `probes/T-RUAN-0040/evidence` |
| Gate folder | `probes/T-RUAN-0040/gate` |
| Built door bytes | `7692800` |
| Built door digest | `blake3:a72f58db7f090993b0e42c64e758a883c54d374870939caa68a6e2c966c4ae3d` |
| Marker digest | `blake3:70073657e0e36bd67036038483f0be3dfb64e417141abecf9f0c96485eccab51` |
| Selftest | `450/450` held |

The source files and digests match the earlier cone-add record.

I used no Codex or Claude Code and never touched `main`.

## Two: route change

The `push` route now accepts `--dry-run`.

The route declares that flag in the route flag table.

The same gate checks run before the dry run.

Those checks cover force, tags, main and the ticket branch match.

The dry run calls `git push --dry-run --porcelain` with the remote and refspec.

It parses each porcelain line into flag, from, to and summary.

The answer returns `dry_run`, `updates`, `would_update`, `head`, `stdout` and `stdout_digest`.

It writes no ref update.

A failing dry run returns `push-dry-run-failed`.

## Three: door test evidence

The baseline `run` call still refuses `git push --dry-run` with `run-script-subcommand-refused`.

The detail reads `git push can write. the door runs read-only git subcommands`.

| Case | Answer file | Result |
|---|---|---|
| Baseline `run git push --dry-run` | `evidence/t40-baseline-run-push-dry-run.json` | Held false, `run-script-subcommand-refused` |
| Named branch dry run | `evidence/t40-push-dry-run-named.json` | Held true, one planned update |
| Unlisted branch dry run | `evidence/t40-push-dry-run-unlisted.json` | Held false, `gate-push-branch-unlisted` |
| Live remote ref before | `evidence/t40-dryrun-lsremote-before.json` | Held true, empty output |
| Live remote ref after | `evidence/t40-dryrun-lsremote-after.json` | Held true, empty output |
| Remote-tracking ref before | `evidence/t40-dryrun-for-each-ref-before.json` | Held true, empty output |
| Remote-tracking ref after | `evidence/t40-dryrun-for-each-ref-after.json` | Held true, empty output |

The named dry run planned one new branch ref.

The update held flag `*`, from `refs/heads/ruan/door-wall-routes` and to the same ref.

Its summary was `[new branch]`.

The dry run searched the full ticket text and found the branch.

| Search fact | Value |
|---|---|
| `searched_bytes` | `4900` |
| `branch_offset` | `113` |

The stdout read:

```text
To https://github.com/alacripose/systems_orchestration_manager.git
*	refs/heads/ruan/door-wall-routes:refs/heads/ruan/door-wall-routes	[new branch]
Done
```

The remote and remote-tracking refs stayed absent.

The route contacted the remote but wrote no ref.

## Four: selftest and readings

| Check | Value |
|---|---|
| New selftest row | `a-push-dry-run-parses-the-planned-ref-update` held |
| Selftest log | `evidence/t40-selftest.log` |
| Selftest log digest | `blake3:88569312a38ace480f2d1758a37f962b733839f2760c85c9d6ab3de8871bfe21` |
| Lifestream attempt | Refused `lifestream-not-answering` at `192.168.0.2:8842` with os error `10061` |
| Debian read | Held true, `Debian GNU/Linux 13 (trixie)` |
| Debian host | `192.168.0.15` |

The free bytes and build facts match the earlier build record.

Perrin was removing rebuildable copies on F: during the work.

The free readings moved for his reason as well as mine.

I did not touch his tree and did not remove anything of his.

## Five: collision rows

```jsonl
{"id":"C9","kind":"prose gate refusal","route":"pinned gate on first T-RUAN-0040 gate copies","refusal":"prose-refused","detail":"4 findings across 2 files with 224 prose strings","action":"Moved search numbers into a table and removed prose ticket numbers; the gate passed with zero findings."}
{"id":"C10","kind":"stream refusal","route":"lifestream sign-in","refusal":"lifestream-not-answering","detail":"192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)","action":"Quoted the refusal and claimed no lifestream pass."}
```

## Six: prose gate and delivery

I ran the family prose writer and pinned gate through the door `script` stream.

| Gate fact | Value |
|---|---|
| Tool | `F:/Documents/prose-fundamentals/tools/family_prose_gate.py` |
| Tool digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Result | Pass with zero findings at floor one |
| Gate copies | `probes/T-RUAN-0040/gate/` |

I committed the source first on branch `ruan/door-wall-routes`.

The record, ticket, evidence and gate copies follow in the delivery commit.

Next reader line:

```text
Push --dry-run now runs the push gate, returns the planned ref update and leaves both remote refs unchanged.
```
