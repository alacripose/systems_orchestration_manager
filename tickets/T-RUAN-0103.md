# T-RUAN-0103: seal T-RUAN-0102 receipts on a second branch

Buffy decided this seal after she accepted the live swap. Ala gives no further word. The live pair stays as it is.

Ruan opened this ticket in the door worktree before the gated amendment. The door worktree head stays at `9fcdbff…`.

## One: what this ticket does

This ticket seals the live receipts from the accepted swap on a second branch. The door worktree keeps its head and its original evidence copy. No commit runs in the door worktree.

### Inputs

| Item | Value |
| --- | --- |
| Decision | Buffy seal decision after the accepted swap |
| Parent ticket | `T-RUAN-0102` at `9fcdbff807d78b67abc417f7608f6c997bb43be0` |
| Door worktree | `F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0057-llvm-install` |
| Second worktree | `F:/Documents/systems_orchestration_manager/lives/ruan/t102-receipts` |
| Seal branch | `ruan/t102-receipts` |
| Base commit | `9fcdbff807d78b67abc417f7608f6c997bb43be0` |
| Live door digest | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` |
| Live marker digest | `blake3:eca7c2d9b65ebc5f2778ec785247a1fa5ada4ee4562dc06323ae357e8407ffdd` |
| Dirty tracked file | `tickets/T-RUAN-0102.md` in the door worktree |
| Gate pin | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Door worktree evidence copy | `lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0102/`, kept as is |
| Seal branch evidence copy | `evidence/authority/T-RUAN-0102/` on branch `ruan/t102-receipts` |
| Raw text notes on seal branch | None. Repo prose hook refuses raw text evidence. T-RUAN-0101 stop moved such notes to the root lane. |
| Cleanup | None. `.previous`, rollback copy and marker backups stay untouched. |

### R2 recorded in T-RUAN-0102

Ruan wrote row R2 into the parent ticket in the door worktree. The gated amendment changes one tracked file and keeps HEAD at `9fcdbff…`. The ticket edit runs under the pinned prose gate.

| Item | Value |
| --- | --- |
| Row | R2 in `tickets/T-RUAN-0102.md` |
| Ticket | `T-RUAN-0102` |
| Step | `3` install |
| Route | old door install |
| Refusal | `envelope-malformed` |
| Detail | `expected value at line 1 column 1` |
| Cause | proof file path passed where the route reads envelope text |
| Live pair after refusal | unchanged, live door `d96e3afe…`, live marker `95d7259a…` |
| Amendment result | one tracked file changed, head stays `9fcdbff…` |

Row R2 records the first install call. It passed the proof file path while the route read envelope text. The live pair did not change before the retry.

## Two: seal steps in order

### Step 1: prove the pair before any move

| Check | Exact command | Expected answer |
| --- | --- | --- |
| Pair check | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe drift --check --path F:/Documents/systems_orchestration_manager/orchestration-devkit/devkit-marker.json --ticket '<ROOT_TOKEN>'` | Exit `0`, `held` true, parent `9fcdbff…`. |
| Live door digest | Live door `hash` on the live door path with `'<ROOT_TOKEN>'`. | Exit `0`, `blake3:7ae25fcd…`. |
| Live marker digest | Live door `hash` on `orchestration-devkit/devkit-marker.json` with `'<ROOT_TOKEN>'`. | Exit `0`, `blake3:eca7c2d9…`. |
| Door worktree head | `git -C F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0057-llvm-install rev-parse HEAD` | `9fcdbff807d78b67abc417f7608f6c997bb43be0`. |

### Step 2: create the sibling worktree

Ruan creates the sibling worktree on the new branch. The command runs from the office root. The door worktree stays untouched.

| Check | Exact command | Expected answer |
| --- | --- | --- |
| Add worktree | `git worktree add -b ruan/t102-receipts F:/Documents/systems_orchestration_manager/lives/ruan/t102-receipts 9fcdbff807d78b67abc417f7608f6c997bb43be0` | Exit `0`. |
| New worktree head | `git -C F:/Documents/systems_orchestration_manager/lives/ruan/t102-receipts rev-parse HEAD` | `9fcdbff807d78b67abc417f7608f6c997bb43be0`. |
| New worktree branch | `git -C F:/Documents/systems_orchestration_manager/lives/ruan/t102-receipts branch --show-current` | `ruan/t102-receipts`. |
| Door worktree head | `git -C F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0057-llvm-install rev-parse HEAD` | `9fcdbff807d78b67abc417f7608f6c997bb43be0`. |

### Step 3: copy evidence and seal the branch

Ruan copies the parent evidence files into the second worktree. The copy carries every JSON and MD receipt. The door commit takes named paths and leaves every raw text note out.

| Check | Exact command | Expected answer |
| --- | --- | --- |
| Copy evidence | Copy `evidence/authority/T-RUAN-0102/` JSON and MD files from the door worktree to the second worktree. | Every copied file matches its source digest. |
| Copy records | Copy the gated parent ticket, this ticket and the seal gate records into the second worktree. | Every copied file matches its source digest. |
| Seal commit | Run door `commit` in the second worktree with `--name Ruan --email ruan@family`, a signed proof and named `--stage` paths. | Exit `0`, `held` true, new commit head. |
| Push branch | Run door `push --branch ruan/t102-receipts --remote origin` from the second worktree. | Exit `0`, `held` true, `refusal` null. |
| No merge | No merge command runs. | The branch stays unmerged. |

### Step 4: remove the folder and prove the pair again

Ruan removes the second worktree folder after the push. The branch stays. The door worktree stays at its head.

| Check | Exact command | Expected answer |
| --- | --- | --- |
| Remove worktree | `git worktree remove F:/Documents/systems_orchestration_manager/lives/ruan/t102-receipts` | Exit `0`. |
| Branch remains | `git branch --list ruan/t102-receipts` | The branch name appears. |
| Pair check | Live door `drift --check` on the live marker with `'<ROOT_TOKEN>'`. | Exit `0`, `held` true, parent `9fcdbff…`. |
| Door worktree head | `git -C F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0057-llvm-install rev-parse HEAD` | `9fcdbff807d78b67abc417f7608f6c997bb43be0`. |
| Door worktree status | `git -C F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0057-llvm-install status --short` | One tracked change in `tickets/T-RUAN-0102.md`, plus untracked evidence. |
| Live digests | Live door `hash` on door and marker with `'<ROOT_TOKEN>'`. | Door `7ae25fcd…`, marker `eca7c2d9…`. |

## Three: limits

The seal does not prove cleanup, rollback or behavior after a door worktree commit. The live pair depends on the door worktree head and the live files. Any new commit in the door worktree or removal of a backup could break the pair.

## Four: records and branch

Ruan gates this ticket and the amendment with the pinned prose gate. Ruan commits as `Ruan <ruan@family>` on the seal branch only. Ruan pushes the seal branch with `held` true and does not merge.

| Gate or record item | Value |
| --- | --- |
| Gate pin | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Gate stage folder | `probes/T-RUAN-0103/gate-stage/` |
| Door worktree head | `9fcdbff807d78b67abc417f7608f6c997bb43be0`, unchanged |
| Seal branch | `ruan/t102-receipts`, pushed and unmerged |
| Cleanup | none, waits for its own ticket |
