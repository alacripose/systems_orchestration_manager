# T-SABLE-0045: baseline a Rust tool for the Blood comparison

Status: open. Opened 2026-12-24 (year 2026) by Sable on Buffy instruction. Project: `systems_orchestration_manager`.

| Field | Value |
|---|---|
| Branch | `sable/digest-chain-followup` |
| Worktree | `lives/sable/digest-chain-followup` |
| Base | `main` |
| Commit author | `Sable <sable@family>` |
| Ticket suffix | `T-SABLE-0045 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager` |

## One: objective and tool pick

Buffy brief asks for the Rust baseline before Blood migration.

Sable picked `file_digest` as the smallest real family Rust tool.
It reads each path given on its command line.
It prints one plain text row for each file with bytes and digest, or a named refusal.

## Two: baseline record

| Baseline item | Value |
|---|---|
| Tool source | `probes/file_digest.rs` |
| Source digest | `blake3:2e89390a7183626565be42404cb8c67eedec257fa04e41ca2b454ee374b0cdb4` |
| Build manifest | `probes/T-SABLE-0045/file-digest-build/Cargo.toml` |
| Built binary | `F:/agent_god_build/targets/office/build/release/file-digest.exe` |
| Binary digest | `blake3:a5b7c3ee4f0324cd1d0eebc0b13f57170bf62e98e28e8f8d9093b0090b96b753` |
| Rust version | `rustc 1.100.1 (20ddd0171 2026-11-25), cargo 1.100.1 (3acc79c0c 2026-11-05)` |
| Build profile | `release: opt-level = 1, debug = false, strip = symbols, incremental = false, shared target dir F:/agent_god_build/targets/office/build` |
| Input path | `F:/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/probes/T-SABLE-0044/expected-table.txt` |
| Input bytes | `640` |
| Input digest | `blake3:7e3b3f61f5fc02d3675f2af606edfffcdc754833d8d972e539f3ba9fa4aee44a` |
| Exact command run one | `./orchestration-devkit/target/release/devkit-example.exe run --program "F:/agent_god_build/targets/office/build/release/file-digest.exe" --ticket "T-SABLE-0045 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@agent_god_build" --capture-to "F:/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/probes/T-SABLE-0045/run-1.txt" -- "F:/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/probes/T-SABLE-0044/expected-table.txt"` |
| Exact command run two | `./orchestration-devkit/target/release/devkit-example.exe run --program "F:/agent_god_build/targets/office/build/release/file-digest.exe" --ticket "T-SABLE-0045 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@agent_god_build" --capture-to "F:/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/probes/T-SABLE-0045/run-2.txt" -- "F:/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/probes/T-SABLE-0044/expected-table.txt"` |
| Run one output | `F:/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/probes/T-SABLE-0044/expected-table.txt 640 blake3:7e3b3f61f5fc02d3675f2af606edfffcdc754833d8d972e539f3ba9fa4aee44a` |
| Run one output digest | `blake3:b2d40aa130136c7fb2df6821ec38bba35d28ce0f8326e5bbf66a38f7b6918f84` |
| Run two output | `F:/Documents/systems_orchestration_manager/lives/sable/digest-chain-followup/probes/T-SABLE-0044/expected-table.txt 640 blake3:7e3b3f61f5fc02d3675f2af606edfffcdc754833d8d972e539f3ba9fa4aee44a` |
| Run two output digest | `blake3:b2d40aa130136c7fb2df6821ec38bba35d28ce0f8326e5bbf66a38f7b6918f84` |
| Runs agree byte for byte | `yes, same 192 bytes and same digest` |

## Three: ticket fields (contract clause 17)

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-SABLE-0045`, `systems_orchestration_manager` |
| 2. Originating decision | Buffy brief of 2026-12-24. Buffy is an orchestrating civilian and a separate AI agent, not Ala. Sable is not Ala. |
| 3. Governing contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Record a real family Rust tool and two identical runs as the Blood baseline. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `ticket`, `record`, `run`, `commit`, `push`, `lifestream`, `envelope`, `gate`, `stream` |
| 7. Source material | `probes/file_digest.rs`, `lives/sable/digest-chain-followup/tickets/T-SABLE-0044.md`, `lives/sable/digest-chain-followup/probes/T-SABLE-0044/record.md`, `orchestration-devkit/scope/programs.json`, `AGENTS.md`, `F:/Documents/civilians/contracts/development_contract.md`, `C:/Users/ala/Documents/shploingus-clean/AGENT-language.md` |
| 8. Dependencies | Door binary `blake3:1fddc1a6bc4713908a94f11e9a122d743f5085360f56de5c95b0e3a1be1ee5c0`, release keys, cargo and rustc, git and the roster row for Sable |
| 9. Expected changes | Ticket, build files and run outputs under `probes/T-SABLE-0045/`, one commit and push, one lifestream post |
| 10. Acceptance criteria | One real family Rust tool runs twice on the same fixed input. Both plain text outputs agree byte for byte. The ticket carries every digest, command, Rust version and profile. |
| 11. Tests and probes | Run the built tool twice through door `run` from the office root. Keep both outputs whole and compare their digests. |
| 12. Evidence requirements | Keep source, binary, input, both output digests, commands, Rust version, profile, commit and lifestream receipt. |
| 13. External side effects | Commit and push on the Sable branch. Post one lifestream message. |
| 14. Human approvals | Buffy brief of 2026-12-24 covers this work |
| 15. Delegation | None |
| 16. Risks | The office shared target dir belongs to another family project. The ticket records its path and leaves no second target dir. |
| 17. Completion and refusal | Complete when both runs agree and the ticket carries all baseline fields. Record any refusal plainly. |

## Four: dual-machine note

Suppose the same act ran on the Debian machine from one call.
The tool would need three things.

| Dual-machine item | Value |
|---|---|
| Debian host | `192.168.0.15` |

It would need the same input bytes and a content digest on both sides.
It would need one signed call that names that host and returns the output and exit code.
It would need the output logged to the lifestream so another civilian can read it.

A Blood build of it must prove the same things on that side.
It must print identical plain text for the same input digest.
It must return the same exit code and carry its binary digest, compiler version and profile.

It must show the call ran on the Debian host and not on the desktop.

The migration door must serve both machines.
It must carry lifestream messages between subagents and civilians like Marlowe in the PWA.

## Five: Blood check

Sable tried `blood --version` through the door once.
The door refused with `run-script-program-refused` because `blood` is not a declared program.
The detail calls `blood` an undeclared program, not an inspector, compiler, build driver or office build artifact.

Sable also ran the allowed `where blood` lookup through the door.
It exited `1` and found no file on PATH.
So `blood --version` gave no version answer on this machine.

Sable installed nothing and fetched nothing.

| Blood item | Value |
|---|---|
| Door refusal | `run-script-program-refused` |
| Door detail | `blood is none of: an inspector, a declared program with matching bytes, a compiler, a build driver, or a build artifact under the office` |
| PATH lookup | `where blood` through door, exit `1`, stderr `INFO: Could not find files for the given pattern(s).` |
| Version answer | none |
| Install or fetch | none |

## Six: breach row, open items, and note

Sable owes one breach row for a temp redirect.
A redundant proof output went to a temp path in one shell command.
Sable deleted that temp file and recorded the breach row through the door.

| Breach item | Value |
|---|---|
| Code | `work-in-a-temp-directory` |
| Record path | `logs/authority/2026-12-24-t45-temp-redirect.jsonl` |
| Record bytes | `1394` |
| Record digest | `blake3:dfabd5630d0fd776f89bd4bae6f35ccb196d8e7f46758e21fc29e10f974bd39d` |
| Family path touched | `none` |
| Cleanup | Sable deleted the temp file in the same turn |

Sable leaves these items open.
A Blood binary is not installed on this machine.
Ruan owns install and the first Blood build.

A Blood build must match this baseline under the same gates.
The migration door does not yet carry one dual-machine call or lifestream collaboration between subagents and civilians.

The lifesteam refused the result post.
Sable recorded that refusal in the probe folder.

| Lifestream item | Value |
|---|---|
| State | refused |
| Refusal | `lifestream-not-answering` |
| Address | `192.168.0.2:8842` |
| Receipt | `probes/T-SABLE-0045/lifestream-receipt.json` |
| Receipt digest | `blake3:481d767f27dd5917b111327ef9bf3b680e6687cf2d012ae052f398a6f9752149` |

Writer and gate answers sit in the probes folder for this ticket.