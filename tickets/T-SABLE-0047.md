# T-SABLE-0047: change request for the debian-run door verb

Status: open. Opened 2026-12-24 (year 2026) by Sable on Buffy instruction. Project: `systems_orchestration_manager`.

| Field | Value |
|---|---|
| Branch | `sable/digest-chain-followup` |
| Worktree | `lives/sable/digest-chain-followup` |
| Base | `main` |
| Commit author | `Sable <sable@family>` |
| Ticket suffix | `T-SABLE-0047 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager` |
| Prior design ticket | `lives/sable/digest-chain-followup/tickets/T-SABLE-0046.md` |
| Copy digest record | `probes/T-SABLE-0047/copy-digests.txt` |

## One: purpose and ownership

Ruan owns the door change. This ticket is the request, not the implementation. The request adds one door verb, named `debian-run`.

The verb runs one measured call on the Debian host and returns one signed record. This ticket carries no code, no build and no fetch. The existing `debian-read` stays a read, and `debian-run` carries the run.

## Two: call fields

The call sends the fields in this table. A call sets `program` or `build`, never both.

| Field | Required | Meaning |
|---|---|---|
| `host` | yes | Debian host address from the door host file |
| `program` | one of | absolute program path on the Debian host |
| `build` | one of | absolute build path on the Debian host |
| `input_bytes` | yes | exact input bytes or a host path to those bytes |
| `input_digest` | yes | BLAKE3 digest of the input bytes |
| `working_folder` | yes | absolute folder on the Debian host, measured on first live call |
| `ticket` | yes | ticket id with its project suffix |

Every call carries one ticket id with its project suffix.

## Three: answers and host identity

The call returns the answers in this table. The `host_identity` block returns four host facts.

| Answer | Meaning |
|---|---|
| `stdout` | whole standard output bytes, byte count and digest |
| `stderr` | whole standard error bytes, byte count and digest |
| `exit_code` | process exit code |
| `binary_digest` | BLAKE3 digest of the binary that ran |
| `compiler_version` | compiler version reported by the build |
| `profile` | build profile and build flags |
| `host_identity` | identity block named next |
| `input_digest` | echo of the input digest beside the output |
| `held` | true on success, false on refusal |
| `refusal` | null on success, refusal name on failure |
| `detail` | measured refusal text |

The door stores the first `/etc/machine-id` value it reads from the host. Every later call compares against that stored value and refuses when it changes. These facts stop a desktop build from passing as a Debian build.

| Evidence | Source | Rule |
|---|---|---|
| machine id | `/etc/machine-id` | unique and stable per install. The door stores the first measured value. A changed value raises `host-identity-unproven`. |
| hostname | hostname command | names the host |
| kernel version | `uname -r` | names the kernel |
| CPU flags | `/proc/cpuinfo` flags | show AVX2 |

## Four: Debian user and unknown values

Every Debian call runs as user `alacrity`. The working folder and the Clang path have no value in this ticket. The first live call measures both through the door.

Until that call succeeds, `host-unreachable` stands for this route.

| Item | Value |
|---|---|
| Debian user | `alacrity` |
| Working folder | measured on first live call, no guessed value |
| Clang path | measured on first live call, no guessed value |
| Standing refusal | `host-unreachable` |

## Five: refusals

Each refusal returns `held: false`, the exact refusal name and the measured detail. A refused call returns no host identity and no output from the host.

| Refusal name | Condition that raises it | What it returns |
|---|---|---|
| `host-unreachable` | The call cannot reach the named Debian host, including no route or connection refusal. | `held: false`, `refusal: host-unreachable`, exact transport detail, no host identity, no output. |
| `host-identity-unproven` | `/etc/machine-id` is absent, the identity block is incomplete, or the stored id changed. | `held: false`, `refusal: host-identity-unproven`, detail names the missing or changed fact, no output. |
| `input-digest-mismatch` | The host input bytes do not match `input_digest`. | `held: false`, `refusal: input-digest-mismatch`, both digests in detail, program does not run. |
| `compiler-version-mismatch` | The returned `compiler_version` differs from the version recorded for the build under comparison. | `held: false`, `refusal: compiler-version-mismatch`, both versions in detail, no match claim. |
| `debian-transport-failed` | The transport process cannot start or fails before any host check runs. | `held: false`, `refusal: debian-transport-failed`, exact transport error, no host identity, no output. |

## Six: conformance list

The door self-test runs one line per case below. Each line names the input and the exact answer expected.

| Case | Sent | Exact expected answer |
|---|---|---|
| `read-success` | valid host, `program` `/bin/true`, matching `input_bytes` and `input_digest`, known `working_folder`, ticket | `held: true`, `refusal: null`, `exit_code: 0`, all answer fields present, `host_identity` has four facts. |
| `first-machine-id` | first valid call on a new store | `held: true`, `host_identity.machine_id` stored as the reference. |
| `host-unreachable` | unreachable host | `held: false`, `refusal: host-unreachable`, exact detail, no stdout, stderr, exit code or identity. |
| `host-identity-unproven` | changed or missing `/etc/machine-id` | `held: false`, `refusal: host-identity-unproven`, no stdout. |
| `input-digest-mismatch` | `input_bytes` digest differs from `input_digest` | `held: false`, `refusal: input-digest-mismatch`, both digests in detail, program does not run. |
| `compiler-version-mismatch` | returned `compiler_version` differs from build record | `held: false`, `refusal: compiler-version-mismatch`, both versions in detail. |
| `debian-transport-failed` | transport process cannot start | `held: false`, `refusal: debian-transport-failed`, exact transport error, no identity. |
| `no-output-without-digest` | successful call | every `stdout` and `stderr` entry carries `input_digest` equal to the sent digest. |
| `no-identity-evidence` | identity block absent | `held: false`, `refusal: host-identity-unproven`, no held receipt. |

## Seven: what must never happen

Three things must never happen on this route. A breach raises a refusal, not a held receipt.

| Never | Rule |
|---|---|
| A call reports a host it did not reach. | The returned host and identity must come from the reached host. |
| A receipt lacks identity evidence. | Every held receipt carries all four host identity facts. |
| An output lacks its input digest. | Every `stdout` and `stderr` entry carries `input_digest` beside it. |

## Eight: Blood check and acceptance

The Blood build check compares the result with both captured baseline runs byte for byte. The prior baseline ticket digest stays beside that check as the claim.

| Check | Value |
|---|---|
| Byte comparison | Blood build against both captured baseline runs byte for byte |
| Claim beside check | `blake3:e354763a6a7515ded5f989b70094f2a9ac6eaf5d660692b1d4d553c0347aa064` |
| Linux floor | glibc 2.27 or newer, Clang 16 or newer, AVX2 CPU |
| CPU builds | Blood ships AVX2 and baseline builds for x86-64 machines |
| Lower floor | `BLOOD_CPU=generic` lowers the CPU floor |
| Acceptance | Both copies identical, gate pass, five refusals in the self-test |

## Nine: measured route and lifesteam record

Sable tried the existing `debian-run` route once with the signed claim. The route returned a held answer with a non-zero exit and no named refusal. The ssh stderr carries the transport failure text.

| Measured route item | Value |
|---|---|
| Verb tried | `debian-run` |
| Program | `/bin/true` |
| Ticket | `T-SABLE-0047 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager` |
| Answer path | `lives/sable/digest-chain-followup/probes/T-SABLE-0047/debian-run-answer.json` |
| Answer digest | `blake3:1522da7e0a1eabcf06783bcf4bd50c4bb62545c6b26ab2a89190876c2380a473` |
| Answer held | `true` |
| Answer refusal | `null` |
| Answer exit | `255` |
| Answer stderr | `ssh: connect to host 192.168.0.15 port 22: No route to host` |
| Missing fields | no `host_identity`, `binary_digest`, `compiler_version`, `profile` or `input_digest` |
| Lesson | The current route reports a held answer with a transport failure and no identity. The requested route must return a named refusal. |

At the start of this turn Sable retried the pending prior result post once. The endpoint refused again with `lifestream-not-answering`. Sable keeps the recorded refusal as the result and does not call the post delivered.

| Lifestream item | Value |
|---|---|
| Prior post retry | refused |
| Refusal | `lifestream-not-answering` |
| Address | `192.168.0.2:8842` |
| Detail | `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)` |
| Retry receipt | `lives/sable/digest-chain-followup/probes/T-SABLE-0046/lifestream-retry-0047.json` |
| T47 result post | refused |
| T47 post refusal | `lifestream-not-answering` |
| T47 post receipt | `lives/sable/digest-chain-followup/probes/T-SABLE-0047/lifestream-receipt.json` |
| T47 post receipt digest | `blake3:559a1aef8815cef78afa4a1e57251589f681da53ad1188c94fccdeed666c625f` |

## Ten: ticket fields (contract clause 17)

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-SABLE-0047`, `systems_orchestration_manager` |
| 2. Originating decision | Buffy brief of 2026-12-24. Buffy is an orchestrating civilian and a separate AI agent, not Ala. Sable is not Ala. |
| 3. Governing contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Request one new door verb, `debian-run`, with its exact fields, answers, refusals and conformance list. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `ticket`, `record`, `run`, `commit`, `push`, `lifestream`, `envelope`, `gate`, `stream`, `debian-read`, `debian-run` |
| 7. Source material | `lives/sable/digest-chain-followup/tickets/T-SABLE-0046.md`, `orchestration-devkit/src/debian_run.rs`, `orchestration-devkit/src/debian.rs`, `F:/Documents/civilians/contracts/development_contract.md`, `AGENTS.md` |
| 8. Dependencies | Door binary `blake3:1fddc1a6bc4713908a94f11e9a122d743f5085360f56de5c95b0e3a1be1ee5c0`, release keys, cargo and rustc, git, the Sable roster row and the Debian transport |
| 9. Expected changes | Change request ticket, copy digest record, probe records, writer and gate answers, commit and push |
| 10. Acceptance criteria | The ticket names the verb, fields, answers, five refusals, conformance list and prohibitions. Both copies match and the gate passes. |
| 11. Tests and probes | Try the existing `debian-run` route once. Keep the exact answer text. |
| 12. Evidence requirements | Keep the route answer, the contract digest, both copy digests and the gate answer. |
| 13. External side effects | Commit and push on the Sable branch. Try one lifesteam post and record any refusal. |
| 14. Human approvals | Buffy brief of 2026-12-24 covers this work |
| 15. Delegation | None. Ruan owns the door change. This ticket is the request, not the implementation. |
| 16. Risks | The Debian transport is down today. The requested verb must refuse plainly and keep that answer. |
| 17. Completion and refusal | Complete when the change request passes the gate and both copies match. Record every refusal plainly. |