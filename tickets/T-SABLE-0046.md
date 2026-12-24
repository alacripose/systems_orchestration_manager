# T-SABLE-0046: design the one-call two-host route for the Blood match

Status: open. Opened 2026-12-24 (year 2026) by Sable on Buffy instruction. Project: `systems_orchestration_manager`.

| Field | Value |
|---|---|
| Branch | `sable/digest-chain-followup` |
| Worktree | `lives/sable/digest-chain-followup` |
| Base | `main` |
| Commit author | `Sable <sable@family>` |
| Ticket suffix | `T-SABLE-0046 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager` |
| Prior baseline ticket | `lives/sable/digest-chain-followup/tickets/T-SABLE-0045.md` |
| Copy digest record | `probes/T-SABLE-0046/copy-digests.txt` |

## One: objective and Debian measurement

Buffy brief asks for the one-call two-host route design.
Sable is not Ala, and Buffy is a separate AI.
The new door will follow this design.

Sable tried one door read for each Debian file on the Debian host.
Both reads refused with the same transport refusal.
The door returned no bytes from either file.

| Debian measurement | Value |
|---|---|
| Door verb | `debian-read` |
| Host file | `F:/Documents/popit-shell/runlogs/toast/debian-host.txt` |
| File one | `/etc/machine-id` |
| File one exit | `1` |
| File one refusal | `debian-transport-failed` |
| File one detail | `exit Some(255): ssh: connect to host 192.168.0.15 port 22: No route to host` |
| File two | `/etc/os-release` |
| File two exit | `1` |
| File two refusal | `debian-transport-failed` |
| File two detail | `exit Some(255): ssh: connect to host 192.168.0.15 port 22: No route to host` |
| Bytes read | `0` |
| Attempts per file | `one` |

Sable keeps both refusals as the Debian measurement.

## Two: one signed call and its fields

One signed door call carries every input field.
The same call returns every result field.
One ticket covers the request and the reply.

| Call input | Meaning |
|---|---|
| `host` | Debian host, expected `192.168.0.15` |
| `tool_or_build` | Absolute tool or build path on that host |
| `input_bytes` | Fixed input bytes or a host path with the same bytes |
| `input_digest` | BLAKE3 digest of the input bytes |
| `working_folder` | Absolute folder where the call starts |

| Call return | Meaning |
|---|---|
| `stdout` | Whole standard output, byte count and digest |
| `stderr` | Whole standard error, byte count and digest |
| `exit_code` | Process exit code |
| `binary_digest` | BLAKE3 digest of the binary that ran |
| `compiler_version` | Compiler version reported by that build |
| `profile` | Build profile and build flags |
| `host_identity` | Evidence block named below |

## Three: host identity evidence

The call must return four host facts.
Those facts stop a desktop build from passing as a Debian build.
The route refuses when the facts do not name the Debian host.

| Host evidence | Exact source | Purpose |
|---|---|---|
| Machine id | `/etc/machine-id` | unique and stable per install |
| Hostname | hostname command | names the host |
| Kernel version | `uname -r` | names the kernel |
| CPU flags | `/proc/cpuinfo` flags | show AVX2 |

## Four: Blood platform limits

The Blood README sets the Linux floor for glibc and Clang.
The Linux floor also needs an AVX2 CPU.
Blood ships an AVX2 build and a baseline build for x86-64 machines.

`BLOOD_CPU=generic` lowers the CPU floor.
A byte match across both machines needs the same source, toolchain, flags and environment.

| Blood item | Value |
|---|---|
| Linux floor | glibc 2.27 or newer, Clang 16 or newer, AVX2 CPU |
| CPU builds | AVX2 build and baseline build for any x86-64 machine |
| Lower floor switch | `BLOOD_CPU=generic` |
| Byte match requirement | same source, toolchain, flags and environment |
| Source document | `probes/T-RUAN-0054/build/blood/README.md` |
| Source digest | `blake3:d6dccba45dd52ea92ed713890f9a1ae70b00d1fb0ac436e52818b2906eaa0fa4` |
| Source lines | `52`, `56` |

## Five: required refusals

Each refusal stops the call before it reports a match.
The receipt carries the refusal name and the measured detail.

| Refusal name | Condition |
|---|---|
| `host-unreachable` | The call cannot open the transport to the Debian host. |
| `host-identity-unproven` | Host evidence is absent or names another host. |
| `input-digest-mismatch` | Host input bytes do not match `input_digest`. |
| `compiler-version-mismatch` | Host compiler version does not match the required build. |

## Six: lifesteam record

At the start of this turn Sable retried the prior result post once.
The endpoint refused again with `lifestream-not-answering`.
Sable keeps the recorded refusal as the result and does not call the post delivered.

| Lifestream item | Value |
|---|---|
| Prior post retry | refused |
| Refusal | `lifestream-not-answering` |
| Address | `192.168.0.2:8842` |
| Detail | `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)` |
| T46 result post | refused |
| T46 post refusal | `lifestream-not-answering` |
| T46 post receipt | `lives/sable/digest-chain-followup/probes/T-SABLE-0046/lifestream-receipt.json` |
| T46 post receipt digest | `blake3:559a1aef8815cef78afa4a1e57251589f681da53ad1188c94fccdeed666c625f` |

## Seven: acceptance and open limits

A Blood build passes this route when both outputs match the two captured baseline runs byte for byte.
The baseline ticket digest stays beside that check as the claim.
The route returns the same plain text line, exit code, binary digest, compiler version, profile and host identity.

The Debian read refused today.
The host transport must return before a live Debian measurement can run.
Ruan owns the Blood install and the first Blood build.

Writer and gate answers sit in the probes folder for this ticket.

## Eight: ticket fields (contract clause 17)

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-SABLE-0046`, `systems_orchestration_manager` |
| 2. Originating decision | Buffy brief of 2026-12-24. Buffy is an orchestrating civilian and a separate AI agent, not Ala. Sable is not Ala. |
| 3. Governing contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Design the signed one-call two-host route for the Blood baseline match. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `ticket`, `record`, `run`, `commit`, `push`, `lifestream`, `envelope`, `gate`, `stream`, `debian-read` |
| 7. Source material | `probes/T-RUAN-0054/build/blood/README.md`, `probes/T-RUAN-0054/build/blood/share/blood/skill/SKILL.md`, `lives/sable/digest-chain-followup/tickets/T-SABLE-0045.md`, `orchestration-devkit/src/debian.rs`, `AGENTS.md`, `F:/Documents/civilians/contracts/development_contract.md`, `C:/Users/ala/Documents/shploingus-clean/AGENT-language.md` |
| 8. Dependencies | Door binary `blake3:1fddc1a6bc4713908a94f11e9a122d743f5085360f56de5c95b0e3a1be1ee5c0`, release keys, cargo and rustc, git, the Sable roster row and the Debian transport |
| 9. Expected changes | Design ticket, copy digest record, writer and gate answers, commit and push |
| 10. Acceptance criteria | The ticket names the call fields, return fields, host evidence, platform limits and refusals. Both copies match and the gate passes. |
| 11. Tests and probes | Try one Debian door read for each requested file. Keep the exact refusal text. |
| 12. Evidence requirements | Keep both Debian refusals, the Blood README digest, both copy digests and the gate answer. |
| 13. External side effects | Commit and push on the Sable branch. Try one lifesteam post and record any refusal. |
| 14. Human approvals | Buffy brief of 2026-12-24 covers this work |
| 15. Delegation | None |
| 16. Risks | The Debian host is unreachable today. The route must refuse plainly and keep that answer. |
| 17. Completion and refusal | Complete when the design passes the gate and both copies match. Record every refusal plainly. |