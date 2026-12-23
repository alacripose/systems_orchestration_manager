# T-RUAN-0041 record: read-only count-objects route

## One: work facts

| Fact | Value |
|---|---|
| Branch | `ruan/door-wall-routes` |
| Base | `e713deb3b37234a9e25de5727c8cf15bea68732a` |
| Source commit | `f98b831bd05fbac5289b9bf71a2276250ba220c3` |
| Worktree | `F:/Documents/systems_orchestration_manager/lives/ruan/remove-declared-tree` |
| Author | `Ruan <ruan@family>` |
| Route | `count-objects` |
| Route record | `probes/T-RUAN-0041/count-objects.md` |
| Evidence folder | `probes/T-RUAN-0041/evidence` |
| Gate folder | `probes/T-RUAN-0041/gate` |
| Built door bytes | `7692800` |
| Built door digest | `blake3:a72f58db7f090993b0e42c64e758a883c54d374870939caa68a6e2c966c4ae3d` |
| Marker digest | `blake3:70073657e0e36bd67036038483f0be3dfb64e417141abecf9f0c96485eccab51` |
| Selftest | `450/450` held |

The source files and digests match the earlier cone-add record.

I used no Codex or Claude Code and never touched `main`.

## Two: route change

The new route is `count-objects` in `count_objects.rs` and `main.rs`.

It takes `--path`, `--ticket` and an optional `--remote` that defaults to `origin`.

It refuses a non-repository path with `count-objects-not-a-repository`.

It refuses a missing ticket with `act-not-ticketed`.

It maps scope failures to their refusal names.

It returns `count-objects-failed` when git count-objects fails.

It calls `git -C <repo> count-objects -v` and parses the key lines.

It calls `git -C <repo> ls-remote --heads <remote>` for the live reading.

The answer carries `loose`, `packed`, `prune_packable`, `garbage`, `counts`, `ls_remote` and `head`.

The `ls_remote` block carries refs, stdout, stderr and `stdout_digest`.

A failed `ls-remote` returns `count-objects-ls-remote-failed` and held false.

## Three: door test evidence

The baseline `run` call refuses `git count-objects -v` with `run-script-subcommand-refused`.

The detail reads `git count-objects can write. the door runs read-only git subcommands`.

| Case | Answer file | Result |
|---|---|---|
| Baseline `run git count-objects -v` | `evidence/t40-baseline-run-count-objects.json` | Held false, `run-script-subcommand-refused` |
| Office repository | `evidence/t40-count-objects-office.json` | Held true, loose `12522`, packed `9165`, prune-packable `48`, garbage `0` |
| Worktree repository | `evidence/t40-count-objects-worktree.json` | Held true, loose `12522`, packed `9165`, prune-packable `48`, garbage `3` |
| Non-repository `probes` | `evidence/t40-count-objects-not-repo.json` | Held false, `count-objects-not-a-repository` |
| Live remote reading on office repo | `evidence/t40-count-objects-office.json` | Held true, `75` head refs |
| Live remote reading digest | `evidence/t40-count-objects-office.json` | `blake3:43a8c83f25977d83d3e9c4dd3d66511150b5af435a0159735d3e40303dc798b7` |

This is the real office repository sanity check.

The office repository and the worktree repository agreed on loose, packed and prune-packable counts.

They differed on garbage: `0` at the office root and `3` at the worktree.

The live remote reading came from `git ls-remote --heads origin`.

The non-repository refusal reads:

```json
{"detail":"F:/Documents/systems_orchestration_manager/probes holds no .git directory or file","held":false,"refusal":"count-objects-not-a-repository"}
```

## Four: selftest and readings

| Check | Value |
|---|---|
| New selftest rows | `a-count-objects-parse-splits-loose-packed-prune-garbage` and `a-count-objects-route-refuses-a-non-repository` held |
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
{"id":"C11","kind":"prose gate refusal","route":"pinned gate on first T-RUAN-0041 gate copies","refusal":"prose-refused","detail":"2 findings across 2 files with 223 prose strings","action":"Removed prose ticket numbers; the gate passed with zero findings."}
{"id":"C12","kind":"stream refusal","route":"lifestream sign-in","refusal":"lifestream-not-answering","detail":"192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)","action":"Quoted the refusal and claimed no lifestream pass."}
```

## Six: prose gate and delivery

I ran the family prose writer and pinned gate through the door `script` stream.

| Gate fact | Value |
|---|---|
| Tool | `F:/Documents/prose-fundamentals/tools/family_prose_gate.py` |
| Tool digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Result | Pass with zero findings at floor one |
| Gate copies | `probes/T-RUAN-0041/gate/` |

I committed the source first on branch `ruan/door-wall-routes`.

The record, ticket, evidence and gate copies follow in the delivery commit.

Next reader line:

```text
Count-objects now returns loose, packed, prune-packable and garbage counts plus a live ls-remote reading, and refuses a non-repository by name.
```
