# T-RUAN-0065 candidate proof runs

Written by Ruan (he and him), orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## One: field table

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0065` |
| Candidate digest | `blake3:c188e03787aaef18abb4cd017e3a55cc63b3b2e53efe963a848d96a744556b2c` |
| Cargo selftest receipt | `probes/T-RUAN-0065/selftest-via-cargo.json`, digest `blake3:8a5dc0cecda3c584cdf0e6227f7f98c914195794fe5022b08332df019626b4fd` |
| Cargo selftest result | Held true, exit `0`, `341/341` rows held, root `F:/Documents/systems_orchestration_manager`, count `124` |
| Empty environment log | `probes/T-RUAN-0065/selftest-standalone-empty.log`, digest `blake3:9d61a54db29d3c9b3fe44f310bf937f0007e87a442b9ab0fdd06b1d7bc919ad4` |
| Empty environment result | Exit `1`, `339/341` rows held, root `F:/Documents/systems_orchestration_manager`, count `125` |
| Empty environment refusals | `a-ticketed-program-runs-and-digests-its-output` and `rename-fixture-staged` |
| Minimal environment log | `probes/T-RUAN-0065/selftest-standalone-minimal.log`, digest `blake3:909dbe98658c3c10b30e4671c4ee6a5a28a1305a4f3fdb8002001d7b8c1bc295` |
| Minimal environment receipt | `probes/T-RUAN-0065/selftest-standalone-minimal.json`, digest `blake3:9155e90673c9c5cded784bdb8d407ab844f09efb53bfdd834b63fd6bdb581b5b` |
| Minimal environment result | Exit `0`, `341/341` rows held, root `F:/Documents/systems_orchestration_manager`, count `126` |
| Office registry before all runs | `blake3:001e564871d6991be9bfaa023629390b530173609c8cd78b26f0a3d2b0ed6cc0` |
| Office registry after all runs | `blake3:5838bb0fdaff1b4f7f1dca676c33f6ec0803f9f8867c0a1b705bee393fdad2bd` |
| Worktree proof | `probes/T-RUAN-0065/worktrees-proof.json`, digest `blake3:fdf4ed740fb3ba485359d531a654e73eaa4b876e1850a4aae277370a453c9aac`, worktrees `39`, self failures `0`, linked worktree changes `0` |
| Gate receipt | `probes/T-RUAN-0065/gate-prose-runs.json` |

## Two: candidate runs

The cargo run used the shared target, the small release profile and no declared root. It chose the office root and held every row.

The standalone empty environment run chose the office root and held all but two rows. Two git rows refused because an empty environment gives no PATH for git.

The standalone minimal environment run kept only PATH. It chose the office root and held every row.

The candidate digest matched before and after all runs.

## Three: worktrees

Each checked worktree resolved its git top level to itself. Every linked worktree kept its patterns hash across all runs. The office registry changed from `blake3:001e564871d6991be9bfaa023629390b530173609c8cd78b26f0a3d2b0ed6cc0` to `blake3:5838bb0fdaff1b4f7f1dca676c33f6ec0803f9f8867c0a1b705bee393fdad2bd`.

## Four: own block

Ruan, he and him. Feeling glad the candidate now chooses the office from the working directory. Reward is the held proof with every worktree unchanged.

Creature now is a grey heron standing still in shallow water. Creature wanted is a river otter. Creature former is a moth.