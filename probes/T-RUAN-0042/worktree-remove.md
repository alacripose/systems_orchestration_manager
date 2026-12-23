# T-RUAN-0042 worktree-remove route record

## One: route shape

Route word: `worktree-remove`.

Inputs: `--ticket`, `--branch`, `--path`.

Source files: `orchestration-devkit/src/worktree_remove.rs` and one arm in `main.rs`.

Verb count moved from seventy-five to seventy-six. The verb lists agree in selftest.

The flag table allows `--ticket`, `--branch` and `--path` for this route.

The route finds records under office `.git/worktrees`. It reads `gitdir`, `HEAD`, `locked` and the reason.

It reads `git worktree list --porcelain` before and after.

It reads the tree branch with `rev-parse --abbrev-ref HEAD`.

It reads clean state with `git status --porcelain`.

It reads local head with `rev-parse --verify refs/heads/<branch>`.

It reads live remote head with `git ls-remote origin refs/heads/<branch>`.

It refuses on bad record, lock, clean, push, ticket or path state. Each refusal has a name.

It runs `git worktree remove <record path>` without force.

It drops a prunable record with `git worktree prune --expire now` when git remove declines a missing directory.

It returns before and after worktree lists, counts and held proof.

Held requires remove success, record gone, directory absent and branch free.

## Two: fixtures and refusals

The fixture tree sits under the build scratch fixtures folder.

| Fixture item | Value |
|---|---|
| Fixture path | `lives/ruan/build/t41-prep/fixtures/locked` |
| Fixture branch | `ruan/t41-fixture-locked` |

The ticket names the fixture branch and sparse exclude names.

| Refusal | Fixture state | Answer detail | Evidence file |
|---|---|---|---|
| `worktree-remove-locked` | Lock file with reason | Lock reason returned | `t41-refusal-locked.json` |
| `worktree-remove-dirty` | Untracked file present | Clean false returned | `t41-refusal-dirty.json` |
| `worktree-remove-branch-unpushed` | Clean branch absent on origin | Remote head null | `t41-refusal-unpushed.json` |
| `worktree-remove-not-a-worktree` | Branch without record | No record found | `t41-refusal-not-a-worktree.json` |
| `worktree-remove-ticket-absent` | Missing ticket file | Ticket id named | `t41-refusal-ticket-absent.json` |
| `worktree-remove-path-mismatch` | Wrong path for branch | Expected path returned | `t41-refusal-path-mismatch.json` |
| `ticket-does-not-name-the-project` | Path in another project | Scope code returned | `t41-refusal-scope-out.json` |
| `agents-stale` | Wrong agents digest | Gate code returned | `t41-refusal-agents-stale.json` |
| `gate-worktree-branch-unlisted` | Branch absent from ticket | Gate code returned | `t41-refusal-branch-unlisted.json` |

The lock file held the fixture reason.

The dirty fixture held an untracked file named `dirty-fixture.txt`.

The unpushed fixture had a clean tree and no remote branch.

The path mismatch fixture named the recorded branch with a different path.

The route returned `held` false on every refusal and named the code.

Scope and gate refusals kept their existing codes.

## Three: selftest rows

Added rows cover list parsing with lock and prunable fields.

They cover path compare across slash and case.

They cover the path gate outside `lives`.

They cover the missing ticket refusal.

The full selftest passed and the verb count sits in the table.

| Selftest item | Value |
|---|---|
| Selftest | `454/454 held` |
| Verbs | `76` |
| Log file | `t41-selftest.log` |

## Four: real removals

| Tree | Branch | Safe check | Route answer |
|---|---|---|---|
| `door-cone-and-push` | `ruan/door-cone-and-push` | Clean, pushed, hashes match `6b74c4128be528fe24dbe4749a8d3df38803fa5c` | Held, record gone, directory absent, branch free |
| `marlowe-watch-branch` | `ruan/marlowe-watch` | Clean, pushed, hashes match `4ff2cd4ec73e16f4cdc11e89ea77c64056542f1b` | Held, record gone, directory absent, branch free |
| `remove-declared-tree` | `ruan/worktree-remove-route` | Clean, pushed, hashes match `b745c06fec3e70b07cedd0f036c0cc5e32541116` | Held, record gone, directory absent, branch free |

Each route answer returned before and after worktree lists.

Each removal command exited zero with empty stderr.

The branch kept the same hash after each removal. No worktree list named it again.

Fresh door read of each removed tree failed with the missing path message. The third read followed a marker refresh.

The route count fell by one on each pass.

## Five: counts and bytes

Door list `.git/worktrees` gave these record counts.

| Point | Count |
|---|---|
| Opening read | `23` |
| After fixture creation | `24` |
| After first tree | `23` |
| After second tree | `22` |
| After third tree | `21` |
| After fixture cleanup | `20` |

| Free byte reading | Bytes |
|---|---|
| Build start | `3138723840` |
| After build | `2845040640` |
| After cleanup | `3022868480` |
| Net change | `-115855360` |
| Handed tree listed bytes | `37246740` |

The free byte readings sit in the table. Perrin can move F: free bytes at the same time for his own cleanup.

## Six: cleanup rows

Door `remove-tree` removed the two build targets with signed claims.

| Leftover path | Outcome | Files or size |
|---|---|---|
| `lives/ruan/build/t40-build/target` | Removed | `674` files |
| `lives/ruan/build/t41-build/target` | Removed | `674` files |
| `F:/agent_god_build/t40-ruan-git-fixture` | Refused `remove-declared-tree-git-refused`. stays | `.git` directory present |
| `F:/agent_god_build/targets/office/build` | Left. shared office build target | about `6.7 MB`, `2` entries |

Door `remove-declared-tree` refused the git fixture because it holds a `.git` directory. The fixture stays.

The shared target stays because office cargo config shares it. The shared target belongs to the office build and needs owner action if it should go.

## Seven: gate and streams

The family prose writer ran through the devkit stream on the ticket, record and breach rows.

The pinned gate ran through the devkit stream with the pinned prose gate digest.

| Item | State |
|---|---|
| Prose writer | Ran on ticket, record and breach rows |
| Pinned gate | Pass after writer run |
| Gate findings | `0` |
| Lifestream | Refused `lifestream-not-answering`. no pass |
| Debian read | Held, Debian GNU/Linux 13 trixie, host `192.168.0.15` |

The breach rows list direct helper acts. They did not change tree decisions or route proofs.

## Eight: file map

| File | Purpose |
|---|---|
| `t41-refusal-*.json` | Fixture refusal answers |
| `t41-remove-*-status-before.json` | Clean checks |
| `t41-remove-*-head-before.json` | Local head reads |
| `t41-remove-*-lsremote-office-before.json` | Live remote reads |
| `t41-remove-*-answer.json` | Route removal answers |
| `t41-remove-*-absent-read.json` | Door absent answers |
| `t41-remove-*-row.json` | Per tree rows |
| `t41-remove-three-rows.json` | Three tree summary |
| `t41-cleanup-*.json` | Leftover answers |
| `t41-shared-target-list-after.json` | Shared target listing |
| `t41-selftest.log` | Full selftest log |
| `t41-push-final.json` | Branch push answer |
| `t41-push-lsremote.json` | Remote ref read back |
| `t41-lifestream-attempt.json` | Lifestream refusal |
| `t41-debian-read.json` | Debian reading |
| `t41-gate-final-door.json` | Pinned gate answer |
| `t41-writer-*-door.json` | Writer receipts |
