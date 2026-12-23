# T-RUAN-0039 record: push ticket read and offset evidence

## One: work facts

| Fact | Value |
|---|---|
| Branch | `ruan/door-wall-routes` |
| Base | `e713deb3b37234a9e25de5727c8cf15bea68732a` |
| Source commit | `f98b831bd05fbac5289b9bf71a2276250ba220c3` |
| Worktree | `F:/Documents/systems_orchestration_manager/lives/ruan/remove-declared-tree` |
| Author | `Ruan <ruan@family>` |
| Route | `push` |
| Route record | `probes/T-RUAN-0039/push-ticket-read.md` |
| Evidence folder | `probes/T-RUAN-0039/evidence` |
| Gate folder | `probes/T-RUAN-0039/gate` |
| Built door bytes | `7692800` |
| Built door digest | `blake3:a72f58db7f090993b0e42c64e758a883c54d374870939caa68a6e2c966c4ae3d` |
| Marker digest | `blake3:70073657e0e36bd67036038483f0be3dfb64e417141abecf9f0c96485eccab51` |
| Selftest | `450/450` held |

The source files and digests match the earlier cone-add record.

I used no Codex or Claude Code and never touched `main`.

## Two: route change

The new `branch_search` returns named, offset and searched bytes.

The push refusal now carries `ticket_text`, `searched_offset`, `searched_bytes` and `branch_offset`.

It also keeps `ticket_path`, `ticket_digest` and `ticket_source`.

The ticket lookup order is worktree `tickets/`, worktree archive, office `tickets/`, office archive.

The worktree ticket wins when it exists on disk.

## Three: reproducible cause case

The worktree ticket file was on disk and not committed.

The status output read:

```text
?? tickets/T-RUAN-0039.md
```

I ran `push --dry-run` with that ticket, the branch and the worktree path.

The route read the worktree ticket and found the branch.

| Field | Value |
|---|---|
| Held | `true` |
| `ticket_source` | `repo` |
| `ticket_path` | `F:/Documents/systems_orchestration_manager/lives/ruan/remove-declared-tree/tickets/T-RUAN-0039.md` |
| `branch_named` | `true` |
| `branch_offset` | `131` |
| `searched_offset` | `0` |
| `searched_bytes` | `5150` |
| Planned ref update | `refs/heads/ruan/door-wall-routes` new branch |

This settles the cause.

Cause one holds: the route reads the ticket on disk before its commit lands.

The match is a plain substring search and is not stricter than the ticket text.

A branch absent from the ticket still refuses with full search evidence.

| Case | Answer file | Result |
|---|---|---|
| Uncommitted worktree ticket names branch | `evidence/t40-push-ticket-named.json` | Held true, offset `131` of `5150` bytes |
| Ticket status before the test | `evidence/t40-ticket-status-before.json` | `?? tickets/T-RUAN-0039.md` |
| Branch absent from ticket | `evidence/t40-push-ticket-unlisted.json` | Held false, `gate-push-branch-unlisted` |
| Search evidence on absent branch | `evidence/t40-push-ticket-unlisted.json` | `searched_offset` `0`, `searched_bytes` `5150`, `branch_offset` null, full `ticket_text` |

The refusal detail reads:

```text
ruan/unlisted-t40 is not named in the ticket for this push (searched 5150 bytes from offset 0)
```

## Four: selftest and readings

| Check | Value |
|---|---|
| New selftest row | `a-ticket-search-reports-text-and-offset` held |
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
{"id":"C7","kind":"prose gate refusal","route":"pinned gate on first T-RUAN-0039 gate copies","refusal":"prose-refused","detail":"6 findings across 2 files with 232 prose strings","action":"Removed prose ticket numbers, made passive phrases active and reran the writer and gate; the gate passed with zero findings."}
{"id":"C8","kind":"stream refusal","route":"lifestream sign-in","refusal":"lifestream-not-answering","detail":"192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)","action":"Quoted the refusal and claimed no lifestream pass."}
```

## Six: prose gate and delivery

I ran the family prose writer and pinned gate through the door `script` stream.

| Gate fact | Value |
|---|---|
| Tool | `F:/Documents/prose-fundamentals/tools/family_prose_gate.py` |
| Tool digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Result | Pass with zero findings at floor one |
| Gate copies | `probes/T-RUAN-0039/gate/` |

I committed the source first on branch `ruan/door-wall-routes`.

The record, ticket, evidence and gate copies follow in the delivery commit.

Next reader line:

```text
Push refusals now return the searched ticket text, the byte range and the match offset, and worktree tickets are read before their commit lands.
```
