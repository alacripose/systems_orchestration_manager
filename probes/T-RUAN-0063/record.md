# T-RUAN-0063 lineage worktree-route repair record

Written by Ruan (he and him), orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4@systems_orchestration_manager`.

## One: field table

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0063` |
| Ticket digest | `blake3:0810dd46ee153644d02f39434c8e30332f8b0799d199b8c07c94b44425d87336` |
| Branch | `ruan/t-ruan-0063-0049-lineage-repair` |
| Worktree | `F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0063-lineage-repair` |
| Base commit | `d4ffe16c61f2d6cf671eba1254d4393077170589` |
| Source file | `orchestration-devkit/src/main.rs` |
| Source digest | `blake3:b10e8e1af6ef7c83a3db1e87380f95d65126fbe97d8f9fbac240f431f042c47e` |
| Source bytes | `222002` |
| Source lines | `4070` |
| Candidate binary | `F:/agent_god_build/targets/office/release/devkit-example.exe` |
| Candidate digest | `blake3:9d10aad943c7f6639b2acc8de13b38c96f369515fb274b2ca57fbb16f47cf8d9` |
| Live door digest | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |

## Two: source state

The lineage source carries the same repair as the other branch. The repair adds the default archive exclude, the failed-branch cleanup and the plain add sparse path. The diff against base carries only the worktree route changes.

The source hash matches the repaired lineage source that built the candidate.

| Evidence | Value |
| --- | --- |
| Diff stat | `orchestration-devkit/src/main.rs`, 236 lines changed, 172 insertions, 64 deletions |
| Base source | `orchestration-devkit/src/main.rs` at base commit |
| Repaired source digest | `blake3:b10e8e1af6ef7c83a3db1e87380f95d65126fbe97d8f9fbac240f431f042c47e` |
| Candidate match | Repaired source in `lives/ruan/t-ruan-0049-install-route` has the same digest |
| Selftest log | `probes/T-RUAN-0063/selftest.log`, copied from `probes/T-RUAN-0061/selftest.log` |
| Selftest log digest | `blake3:22cd197575387ce031ea046ba4c514fa07228d0f32a29e302bda6f49e92db60d` |

## Three: prose gate

| Evidence | Value |
| --- | --- |
| Writer ticket receipt | `probes/T-RUAN-0063/writer-ticket-0063.json` |
| Writer record receipt | `probes/T-RUAN-0063/writer-record-0063.json` |
| Gate receipt | `probes/T-RUAN-0063/gate-prose.json` |

## Four: landing and held state

The branch commits the repaired source and its evidence. The candidate build source matches the committed source in this branch.

The live door stays at the same digest. The drift marker stays as signed in the prior ticket.