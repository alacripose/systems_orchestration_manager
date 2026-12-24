# T-RUAN-0057 LLVM install and build-output cleanup

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0057` |
| Project | `systems_orchestration_manager` |
| Owner | Ruan, orchestrating civilian |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Worktree | `lives/ruan/t-ruan-0057-llvm-install` |
| Date | `2026-12-24` |
| Contract | `F:/Documents/civilians/contracts/development_contract.md@civilians` rev 1.2 |
| Contract digest | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office AGENTS digest | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| Record | `probes/T-RUAN-0057/record.md` |

## One: governing words and contract

Buffy directed this ticket for Ruan. Clause 16 governs this piece.

The contract read held at the byte count. Its digest matched the field table.

## Two: build-output cleanup

This ticket clears old generated output on the family drive. Sources, tickets, logs, evidence records, gate files and the Blood binary stay.

The dry-run list records every path and size before any removal. Each removal item carries its own signed door proof and result row.

| Cleanup rule | Value |
| --- | --- |
| Allowed classes | `target` trees, object caches, linker scratch, probe `build` trees, duplicate extracted archives |
| Kept classes | Sources, tickets, logs, evidence records, gate files, Blood binary |
| Dry-run file | `probes/T-RUAN-0057/dry-run.md` |
| Cleanup rows | `probes/T-RUAN-0057/cleanup.jsonl` |
| Door | `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example.exe` |

## Three: portable LLVM and Blood build

The LLVM pin matches the Blood Windows CI version. This ticket adds the fetch route to `orchestration-devkit/routes.json` first.

The fetch route downloads the archive through the door. The door verifies the archive digest before any unpack.

The unpack keeps only the compiler binaries, runtime headers and licence. Each kept file gets a size and digest row.

The Blood build reruns with the same command and variables. The output and refusal stay in the record.

| Item | Value |
| --- | --- |
| LLVM version | `21.1.8` |
| Archive | `clang+llvm-21.1.8-x86_64-pc-windows-msvc.tar.xz` |
| Archive URL | `https://github.com/llvm/llvm-project/releases/download/llvmorg-21.1.8/clang+llvm-21.1.8-x86_64-pc-windows-msvc.tar.xz` |
| Archive SHA-256 | `749d22f565fcd5718dbed06512572d0e5353b502c03fe1f7f17ee8b8aca21a47` |
| Archive bytes | `942572476` |
| Route name | `llvm-21.1.8-windows-x64` |
| Tool root | `F:/agent_god_build/tools/llvm-21.1.8` |
| Kept files | `bin/clang.exe`, `bin/lld-link.exe`, `lib/clang/21/`, `LICENSE.TXT` |
| Blood target dir | `F:/agent_god_build/targets/office/blood` |
| Blood command | `blood --db F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/blood-db build probe.main --release -o F:/Documents/systems_orchestration_manager/probes/T-RUAN-0054/build/target/hello.exe` |
| Blood variables | `BLOOD_CC=F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe`, `BLOOD_OBJ_CACHE=0` |

## Four: toolchain path check

The door checks the Visual Studio and Windows SDK paths. This check reads outside the allowed SDK trees. A breach row records that read.

| Item | Value |
| --- | --- |
| VS path | `C:/Program Files/Microsoft Visual Studio/2022/Community/VC/Tools/MSVC/14.44.35207` |
| SDK path | `C:/Program Files (x86)/Windows Kits/10/Include/10.0.26100.0` |
| Build env declaration | `orchestration-devkit/scope/build-env.json` |
| Breach rows | `probes/T-RUAN-0057/breach-rows.jsonl` |

## Five: ticket fields (contract clause 17)

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0057`, `systems_orchestration_manager` |
| 2. Originating decision | Buffy message of `2026-12-24` for Ruan. |
| 3. Governing contract | Revision 1.2 at `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Clear old generated output, install portable LLVM, verify VS and SDK, and rerun the Blood build. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/agent_god_build`, `F:/Documents/deadlock-model-forge-bridge`, `F:/Documents/prose-fundamentals`, `F:/Documents/civilians`, `C:/Program Files/Microsoft Visual Studio/2022/Community/VC/Tools/MSVC/14.44.35207`, `C:/Program Files (x86)/Windows Kits/10/Include/10.0.26100.0` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `prove-write`, `envelope`, `run`, `script`, `remove-tree`, `remove-list`, `remove`, `fetch`, `record`, `worktree`, `commit`, `push` |
| 7. Source material | Contract, office AGENTS.md, routes register, build-env declaration, previous ticket and record. |
| 8. Dependencies | Door, release keys, prose writer and gate, git worktree, declared fetch route. |
| 9. Expected changes | Ticket, record, routes register update, cleanup evidence, toolchain files, branch commit and push. |
| 10. Acceptance criteria | Measured cleanup rows, archive digest match, kept file digests, build output or refusal recorded, and routes register committed. |
| 11. Tests and probes | Door reads and lists, signed removals, digest check, kept file hashes, Blood build run, gate passes. |
| 12. Evidence requirements | Dry-run list, cleanup rows, free bytes, archive digest, kept files, build output, gates, commits. |
| 13. External side effects | Generated output deletions, one archive download, toolchain install, and one branch commit and push. |
| 14. Human approvals | Buffy instruction of `2026-12-24`. |
| 15. Delegation | None. |
| 16. Risks | Disk space, C: breach row, and Blood build refusal. |
| 17. Completion and refusal | Record every measurement or exact refusal with the missing piece named. |

## Six: landing

Family prose writers run on every prose string. The pinned gate then runs on the changed files.

Commit as `Ruan <ruan@family>` on the branch named above. Push the branch through the door.

## Seven: sparse worktree exclusions

The worktree uses door `--exclude` patterns.

```
projects
lives
logs
runlogs
evidence
artifacts
docs
legacy-devkit
registers
upload.cloud-attachments.freebuff.publish.scratch.work
build
probes/T-RUAN-0054/build
```
