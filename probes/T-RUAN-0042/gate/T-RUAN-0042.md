# T-RUAN-0042: door worktree-remove route and three live worktrees

| Field | Value |
|---|---|
| Status | Route, refusal proofs, three removals, cleanup and gate complete on branch `ruan/worktree-remove-route` |
| Opened | 2026-12-23 by Ruan on Buffy direction |
| Project | `systems_orchestration_manager` |
| Subject repository | `F:/Documents/civilians` |
| Branch | `ruan/worktree-remove-route` |
| Source commit | `b745c06fec3e70b07cedd0f036c0cc5e32541116` |
| Worktree | `lives/ruan/build/t41-final` |
| Base | `76334e88f2d172ddd454f79fb883750503222fce` |
| Commit author | `Ruan <ruan@family>` |
| Route | `worktree-remove` |
| Route record | `probes/T-RUAN-0042/worktree-remove.md` |
| Evidence folder | `probes/T-RUAN-0042/evidence` |
| Gate folder | `probes/T-RUAN-0042/gate` |

## One: instruction and governing words

Buffy is an orchestrating civilian and a separate AI agent.

She asked for a worktree removal route and for three live worktrees to go.

Perrin left those trees in place because the old door route could not remove live worktrees.

This route finds the worktree record by branch under office `.git/worktrees`.

It reads state before acting. It reads the worktree list, tree branch, lock and reason, clean state and pushed state.

It refuses by name on six cases. It keeps the existing scope and gate codes.

It runs `git worktree remove`. It reads the worktree list again and returns both lists.

It returns both counts and `held`. `held` is true only when the record is gone and the directory reads absent.

The route uses no force for live trees. A prunable record drops without force through a prune fallback.

I read the governing documents through the door.

I read the contract through the door with suffix `@civilians`.

| Document | Bytes | Lines | Digest |
|---|---|---|---|
| Contract revision `1.2` | `85367` | `1965` | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office `AGENTS.md` | `55748` | `574` | `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059` |
| Worktree `AGENTS.md` | `56321` | `574` | `blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112` |
| Prose gate tool | | | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |

Rule of Three, verbatim: "the third pattern instance triggers refactoring and deduplication, never the first or second."

Every rule of the direction held. Branch only, never `main`, no Codex, no Claude Code and no temporary paths.

Direct helper reads and writes happened outside the door. The breach rows name each one and no pass claims otherwise.

## Two: case and proof

| Case | Expected | State |
|---|---|---|
| Failing case first: three live worktrees survive old removal | New route reads state, removes safely and proves record and directory gone | Held. All three removed with `held` true |
| Fixture refusal `worktree-remove-locked` | Lock reason returned before any act | Held. Reason quoted in record |
| Fixture refusal `worktree-remove-dirty` | Untracked file refuses by name | Held. Clean false quoted |
| Fixture refusal `worktree-remove-branch-unpushed` | Clean branch absent on origin refuses by name | Held. Remote head null |
| Fixture refusal `worktree-remove-not-a-worktree` | Branch without record refuses by name | Held. No record found |
| Fixture refusal `worktree-remove-ticket-absent` | Missing ticket file refuses by name | Held. Ticket id named |
| Fixture refusal `worktree-remove-path-mismatch` | Branch recorded at other path refuses by name | Held. Expected path returned |
| Existing scope refusal | Another project path refuses by scope code | Held. `ticket-does-not-name-the-project` |
| Existing gate refusal | Stale agents digest refuses by gate code | Held. `agents-stale` |
| Existing gate branch refusal | Branch absent from ticket refuses by gate code | Held. `gate-worktree-branch-unlisted` |
| Passing case on real trees | Three handed trees held before removal | Held. Three rows in record |
| Office worktree count falls by three | Count after equals count before minus three | Held. Records fell from `23` to `20` after fixture cleanup |
| Selftest | Full selftest passes and count recorded | Held. `454/454 held` |

## Three: clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-RUAN-0042`. `F:/Documents/systems_orchestration_manager`. Subject repository `F:/Documents/civilians` |
| 2. Owner instruction | Buffy gave route, three safe removals, leftovers and proof as an orchestrating civilian. |
| 3. Governing clause | Contract revision 1.2 digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`. Office digest `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059`. Worktree digest `blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112`. |
| 4. Exact objective | Add the route with state reads, six refusals and held proof. Remove the three named live worktrees safely. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals`, `F:/agent_god_build`, `F:/ala-cities-target` |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager/lives/ruan/remove-declared-tree`, `F:/Documents/systems_orchestration_manager/lives/ruan/door-cone-and-push`, `F:/Documents/systems_orchestration_manager/lives/ruan/marlowe-watch-branch` |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager/lives/ruan/build/t40-prep`, `F:/Documents/systems_orchestration_manager/lives/ruan/build/t40-build`, `F:/Documents/systems_orchestration_manager/lives/ruan/build/t41-prep` |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager/lives/ruan/build/t41-build`, `F:/Documents/systems_orchestration_manager/lives/ruan/build/t41-final`, `F:/Documents/systems_orchestration_manager/tickets` |
| 6. Permitted tools | `read`, `list`, `hash`, `run`, `prove-write`, `ticket`, `commit`, `push`, `envelope`, `lifestream` |
| 6. Permitted tools | `drift`, `script`, `selftest`, `debian-read`, `worktree`, `worktree-remove`, `remove-tree`, `remove-declared-tree`, `count-objects` |
| 7. Source material | `orchestration-devkit/src/main.rs`, `orchestration-devkit/src/act.rs`, `orchestration-devkit/src/tree_remove.rs`, `F:/Documents/civilians/contracts/development_contract.md` |
| 8. Dependencies | Door binary, release keys, diskfree artifact, cargo, rustc and git. |
| 9. Expected changes | Branch adds `worktree-remove`, tests, final ticket, record, evidence, gate copies and removal receipts. |
| 10. Acceptance criteria | Six refusals fire, real removals hold, office worktree count falls by three. |
| 11. Tests and probes | Fixture refusals, real removals, selftest, writer and gate. |
| 12. Evidence requirements | Source digest, route answers, refusal quotes, removal receipts, count pair and gate copies. |
| 13. External side effects | Branch commits and branch push, three safe worktree removals, two build target removals. |
| 14. Human approvals | Buffy direction of 2026-12-23. |
| 15. Delegation | None |
| 16. Risks | Removal is irreversible. Route checks lock, clean, pushed and path before acting. |
| 17. Completion and refusal | Finish on branch with ticket, record, evidence, commit and push. Never use `main`, Codex or Claude Code, or route past a refusal. |

## Four: what the route does

The route accepts `--ticket`, `--branch` and `--path`.

It finds the record for the branch under office `.git/worktrees`.

It returns the record name, record path, record head, tree branch, lock flag and lock reason.

It returns clean state and the status command output. It returns local head, live remote head and pushed state.

It refuses on bad record, lock, clean, push, ticket or path state. Each refusal has a name.

It runs `git worktree remove` on the recorded path without force.

It returns before and after worktree lists and counts.

It returns record gone, directory absent and branch read after removal.

It returns `branch_read.free` true when the branch stays at the same hash and no worktree lists it.

A prunable record runs `git worktree remove` first. If git declines a missing directory, `git worktree prune` drops the record alone.

A lock file holds its reason. The route returns that reason before acting.

## Five: the three handed trees

Each tree passed the safe check before removal. Each branch matched its live remote hash and each tree was clean.

| Tree path | Branch | Head before | Went | Record gone | Directory absent | Branch free | Count before | Count after |
|---|---|---|---|---|---|---|---|---|
| `lives/ruan/door-cone-and-push` | `ruan/door-cone-and-push` | `6b74c4128be528fe24dbe4749a8d3df38803fa5c` | yes | yes | yes | yes | `25` | `24` |
| `lives/ruan/marlowe-watch-branch` | `ruan/marlowe-watch` | `4ff2cd4ec73e16f4cdc11e89ea77c64056542f1b` | yes | yes | yes | yes | `24` | `23` |
| `lives/ruan/remove-declared-tree` | `ruan/worktree-remove-route` | `b745c06fec3e70b07cedd0f036c0cc5e32541116` | yes | yes | yes | yes | `23` | `22` |

Fresh door reads prove absence with the missing path message.

The fixture added one record. Fixture cleanup took it back later.

| Count point | Records |
|---|---|
| Opening read | `23` |
| With fixture | `24` |
| After three trees | `21` |
| After fixture cleanup | `20` |

The net count is three below the opening count.

## Six: leftovers

| Path | Action | Result | Evidence |
|---|---|---|---|
| `F:/agent_god_build/t40-ruan-git-fixture` | Door `remove-declared-tree` with signed claim | Refused `remove-declared-tree-git-refused`. holds a `.git` directory. left in place | `t41-cleanup-god-fixture.json` |
| `lives/ruan/build/t40-build/target` | Door `remove-tree` with signed claim | Removed. `674` files named | `t41-cleanup-t40-build-target.json` |
| `lives/ruan/build/t41-build/target` | Door `remove-tree` with signed claim | Removed. `674` files named | `t41-cleanup-t41-build-target.json` |
| `F:/agent_god_build/targets/office/build` | Named and read. shared office build target | Left in place. about `6.7 MB`. `2` entries | `t41-shared-target-list-after.json` |

The fixture refusal names the cause. The route protects any tree holding a `.git` directory.

The shared build target stays because office cargo config points there. Ala or the owner owns that target.

## Seven: easy wins

| Item | Route behaviour | Proof |
|---|---|---|
| Locked tree refuses even one force | Route reads lock and reason before git act | Locked fixture row and answer |
| Prunable record drops without force | Route tries remove then prune fallback | Implemented in route and source commit |
| Held checks record and directory | `record_gone` and `directory_absent` both gate `held` | Source commit and three real answers |
| Branch free after removal | Branch read after removal returns same hash and no list match | `branch_read.free` true on three rows |

## Eight: real world sanity and readings

| Reading | Value |
|---|---|
| Free bytes at piece start | `3138723840` |
| Free bytes after build | `2845040640` |
| Free bytes after cleanup | `3022868480` |
| Net free change across piece | `-115855360` |
| Handed tree listed bytes freed | `37246740` |
| Worktree list count before | `24` records with fixture. `23` opening |
| Worktree list count after | `20` records |
| Remote branch read back | `b745c06fec3e70b07cedd0f036c0cc5e32541116 refs/heads/ruan/worktree-remove-route` |
| Selftest | `454/454 held`, `76` verbs |
| Lifestream | Refused `lifestream-not-answering`. no pass |
| Debian read | Held, Debian GNU/Linux 13 trixie, host `192.168.0.15` |

Perrin clears other files on F: at the same time. Free bytes may move for his reason too.

## Nine: prose, gate, evidence and breaches

The family prose writer ran through the devkit stream and rewrote the ticket, record and breach rows.

The pinned prose gate ran through the devkit stream as a family program.

| Item | State |
|---|---|
| Prose writer | Ran on ticket, record and breach rows |
| Pinned gate | Pass after writer run |
| Gate findings | `0` |
| Gate copy files | `probes/T-RUAN-0042/gate` holds three copies |

The evidence folder holds the raw door answers. It covers refusals, removals, cleanup, readings and receipts.

The breach rows state direct helper reads and writes plainly.

## Ten: handoff

The branch carries the route, final ticket, record, evidence and gate copies.

The three handed trees are gone. Their branches remain on origin at the checked heads.

The fixture and the shared office build target stay with named reasons.

Ala owns the shared target and the git fixture decision.
