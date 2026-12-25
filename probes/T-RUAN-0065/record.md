# T-RUAN-0065 registry path at run time record

Written by Ruan (he and him), orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## One: field table

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0065` |
| Ticket digest | `blake3:442d6de43a2e5c7d7372476bd5ccbcb12b9633df9fe1fbb2e6969a88322804f5` |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Worktree | `lives/ruan/t-ruan-0057-llvm-install` |
| Base commit | `d5fb800e5e950e5127c7f9652d98dec9bfd74551` |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office AGENTS digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Worktree AGENTS digest | `blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4` |
| Live door digest | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Candidate digest | `blake3:c188e03787aaef18abb4cd017e3a55cc63b3b2e53efe963a848d96a744556b2c` |
| Candidate source | `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit` |
| Build target directory | `F:/agent_god_build/targets/office` |
| Build profile | Release debug 0, strip symbols, incremental false |
| Build result | Exit 0, held true, stderr digest `blake3:2fbd9161161c6ea177fe8945b9dc6e01efaf5574c0a9c8cd4c99590d55e458a5` |
| Selftest result | `probes/T-RUAN-0065/selftest-run-door.json`, digest `blake3:7d6558e5667dedbe81e7f86bdc53ec05b8e86b2695bf9af25f14c869d767a3d2` |
| Selftest log | `probes/T-RUAN-0065/selftest.log`, digest `blake3:0e39daead4e44e83b0809dc9b7da0e488d7d183f721a198b1bc639ac5e5597d1` |
| Selftest result line | Held true, exit 0, 341/341 held, zero refused rows, zero failed rows |
| Patterns check | `probes/T-RUAN-0065/patterns-check.txt`, digest `blake3:0d614850fe65d4322b969382c212f6d51f64c163cfe5a008e5c7927ebf6645f1` |
| Office registry before | `blake3:1302ea1047180e2081cf199127c3af0bd7a0b0051be7792c97a8ec2c8d086fbe` |
| Office registry after | `blake3:001e564871d6991be9bfaa023629390b530173609c8cd78b26f0a3d2b0ed6cc0` |
| Worktree 0057 patterns | `blake3:e13500fc8de631d022c86a2dab5492aab68819350cac5b193057369a4b17e023`, unchanged |
| Worktree 0049 patterns | `blake3:cec860add665850dcf5584bf8e4d2d53b1c2adb24f951cb95bb973ac6fef05f4`, unchanged |
| Gate receipt | `probes/T-RUAN-0065/gate-prose.json` |

## Two: source changes

| File | Digest | Change |
| --- | --- | --- |
| `orchestration-devkit/src/suite.rs` | `blake3:017636973e4b01b387a013a33e4e875ba88283ea7b08901f4d21e156c572d5f1` | The registry path resolves the runtime office root and its `orchestration-devkit` directory, with a root fallback. |
| `orchestration-devkit/src/act.rs` | `blake3:2be9ef706763a9a77181d40e5b8f3d766bba843e67235e1b55ffba2e21b8c403` | The program row file resolves the runtime office root, with a root fallback. |
| `orchestration-devkit/src/main.rs` | `blake3:1872660c64bc8d4d2f913a9ad1208df2ccc10b052d6be4c6055f3050c379595a` | The root fallback uses the current directory instead of the build manifest directory. |
| `orchestration-devkit/src/mcp.rs` | `blake3:407fcc2ce2e19f252cabfb473b1ae6a9d1ca64fbbf0dfd51808d5a19465f47f1` | The note answer and selftest row print the runtime root and registry path. |
| `orchestration-devkit/scope/programs.json` | `blake3:ea655eae7356500b397c5004ae171d609fe865bec5a41750107f21de4e79dd3a` | The candidate row names the rebuilt candidate digest. |

## Three: proof of the fix

The candidate selftest ran through the live door on the declared route. The office root came from the `DEVKIT_ROOT` value.

The run returned held true and exit 0. The selftest log reports 341/341 rows held.

The selftest row printed root `F:/Documents/systems_orchestration_manager`. The selftest row printed registry `F:/Documents/systems_orchestration_manager/orchestration-devkit/evidence/patterns.txt`.

The office registry changed from `blake3:1302ea1047180e2081cf199127c3af0bd7a0b0051be7792c97a8ec2c8d086fbe` to `blake3:001e564871d6991be9bfaa023629390b530173609c8cd78b26f0a3d2b0ed6cc0`. Every linked worktree kept an identical hash.

The build worktree kept `blake3:e13500fc8de631d022c86a2dab5492aab68819350cac5b193057369a4b17e023`. The live-door worktree kept `blake3:cec860add665850dcf5584bf8e4d2d53b1c2adb24f951cb95bb973ac6fef05f4`. No worktree registry changed.

The office and build program table copies share digest `blake3:ea655eae7356500b397c5004ae171d609fe865bec5a41750107f21de4e79dd3a`. The live-door table in the other worktree carries digest `blake3:fe227346123587b1dd5b9102aeb909e7a92db9c5d66521b423f1e7843b3d3cc5`.

Its commit lands under its own ticket on its lane.

## Four: what stays held

The live door digest stays `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372`. The marker step waits for Ala under its own ticket. Its own ticket removes the leftover probe file.

## Five: own block

Ruan, he and him. Feeling steady and glad the chosen root now prints in one line. Reward is the office registry taking the write while every worktree registry stayed unchanged.

Creature now is a grey heron standing still in shallow water. Creature wanted is a river otter. Creature former is a moth.