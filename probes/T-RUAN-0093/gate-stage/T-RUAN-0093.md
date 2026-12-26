# T-RUAN-0093 Make the candidate door answer help with a usage line

Ruan (he and him) opened this ticket as orchestrating civilian for Buffy. Project: `systems_orchestration_manager`.

Agents register: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
| --- | --- |
| 1. Ticket ID and project | `T-RUAN-0093`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of `2026-12-26` for `T-RUAN-0093`. |
| 3. Governing clause | Contract revision `1.2` clauses `11`, `16`, `17` and `18`. |
| 4. Exact objective | Make the candidate door answer `-h`, `--help`, `help` and `help <subcommand>` with a usage line on standard output. Keep usage errors as errors. Run checks, update readiness, gate, commit and push. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals`, `F:/agent_god_build/targets/office`, `C:/Users/ala/Documents/shploingus-clean` |
| 6. Permitted tools | Door `read`, `list`, `hash`, `envelope`, `script`, `run`, `program-refresh`, `record`, `commit`, `push` and `lifestream` routes. No `swap`, install, live marker write or route change. |
| 7. Branch and worktree | `ruan/t-ruan-0057-llvm-install`, `lives/ruan/t-ruan-0057-llvm-install` |
| 8. Source material | Branch candidate source `orchestration-devkit/src/main.rs`, candidate binary, T90 staging page, earlier lane receipts. |
| 9. Dependencies | Release keys, pinned prose gate, Rust toolchain and the WSL Debian carrier. |
| 10. Expected changes | Candidate help handling, binary refresh, registry refresh, check logs, evidence copies, readiness update, ticket and receipts. |
| 11. Acceptance criteria | Help exits `0` with a `Usage:` line on standard output and empty standard error. Hash check stays unchanged and unknown subcommand keeps its live refusal shape. Selftest stays `346/346 held`, readiness line records the met condition and gate passes at zero findings. |
| 12. Tests and probes | Candidate help check, hash check, unknown refusal check, selftest with `DEVKIT_ROOT`, optional help checks and the pinned gate. |
| 13. Evidence requirements | Keep opening files, receipts for patch, build, refresh, checks, evidence copies, readiness, gates, commit, push and check-ins. |
| 14. External side effects | Candidate binary refresh, program registry refresh, branch evidence copies, staging page text change, branch commit and push. No live door swap, live marker write or route change. |
| 15. Required human approvals | Buffy instruction of `2026-12-26` covers this piece. Ala alone approves the live door swap. |
| 16. Delegation permissions | None |
| 17. Known risks and unresolved matters | The lifestream endpoint refuses connections. Check-ins stay as refusal receipts with text and time. The live swap waits for Ala word. |
| 18. Completion and refusal conditions | Complete when candidate help checks pass, selftest stays held, readiness line updates, gate passes and push holds. Stop on any live change. |

## One: docket, opening and inputs

Ruan opened the ticket through the door script route. The lane folder holds the opening files and the evidence. The office and branch ticket copies match.

| Opening item | Value |
| --- | --- |
| Opening lane | `probes/T-RUAN-0093` |
| Opening body | `probes/T-RUAN-0093/t93-ticket-opening.md` |
| Opening script | `probes/T-RUAN-0093/open_t93.py` |
| Opening script digest | `blake3:41128c567c76258c03da3a510bbd097312994f7228d836705bebc6d762f85b2e` |
| Opening proof | `probes/T-RUAN-0093/proof-open-t93.json` |
| Opening receipt | `probes/T-RUAN-0093/open-t93-receipt.json` |
| Office ticket copy | `tickets/T-RUAN-0093.md` |
| Branch ticket copy | `lives/ruan/t-ruan-0057-llvm-install/tickets/T-RUAN-0093.md` |
| Opening bytes | `3101` |
| Opening ticket digest | `blake3:8babb7b9a6defbf398c02af1f05600ab12c012d4ee3d4f06768b8979f2406607` |
| Ticket copies match | true |

Ruan read the contract and language files through a door script before the work. The read receipt holds every file digest.

| Input file | Bytes | Digest |
| --- | --- | --- |
| `F:/Documents/civilians/contracts/development_contract.md` | `85367` | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| `F:/Documents/systems_orchestration_manager/AGENTS.md` | `56377` | `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` |
| `F:/Documents/systems_orchestration_manager/lives/ruan/t-ruan-0057-llvm-install/AGENTS.md` | `55845` | `blake3:44d18e7577cec3d5ebe360d72282973c58b8fa8b6a323cd3f4a0b496e20cb8c4` |
| `C:/Users/ala/Documents/shploingus-clean/AGENT-language.md` | `2952` | `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a` |
| Inputs read receipt | `probes/T-RUAN-0093/inputs-read-receipt.json` | `read-inputs-raw-t93.json` |

## Two: source change

Ruan patched branch `main.rs` through a door script and added help handling. The patch runs before the flag rule, marker gate and dispatch. Unknown subcommand refusal keeps its shape and usage errors stay on standard error.

| Source item | Value |
| --- | --- |
| Source file | `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/src/main.rs` |
| Before digest | `blake3:c2b5ed73adddc1fdafc9ca60c87213721b5dcb9792f17a5279d421aeb04fdaf5` |
| Before bytes | `225929` |
| After digest | `blake3:afa1588ba819d0a98328c41d33aa8ec6fc4fb02b9981c01f8ce76cbca595c07e` |
| After bytes | `227205` |
| Line ending | LF, zero CRLF |
| Patch script | `probes/T-RUAN-0093/patch_main_help_t93.py` |
| Patch script digest | `blake3:24e2c53e2d861fdded497b336c0976f063c2ba64e64c9859655447a457eb20a0` |
| Patch proof | `probes/T-RUAN-0093/proof-patch-main-help-t93.json` |
| Patch receipt | `probes/T-RUAN-0093/source-patch-receipt.json` |
| Help forms made work | `-h`, `--help`, `help`, `help <subcommand>` |
| Help behavior | One `Usage:` line first, then the existing subcommand list |
| Unknown subcommand refusal | `REFUSED unknown-subcommand: ... not a subcommand; the subcommands are: ...` |
| Usage error text | `error: unknown subcommand: ...` on standard error, exit code `2` |

Ruan made every optional help form work. `-h` and `--help` answer at the end of any command line and do nothing else. `help`, `help <subcommand>` and `help <unknown>` answer or fail as listed in the table.

## Three: build and registration

Ruan built the candidate with the door `run` route on `cargo.exe`. The build wrote to the shared candidate target folder with the small release profile. Ruan did not touch the office door.

| Build item | Value |
| --- | --- |
| Build route | Door `run --program cargo.exe` with profile environment |
| Target folder | `F:/agent_god_build/targets/office` |
| Manifest | `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/Cargo.toml` |
| Config | `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/no-kache.toml` |
| Profile debug setting | `CARGO_PROFILE_RELEASE_DEBUG=false`, no full debug info |
| Profile strip setting | `CARGO_PROFILE_RELEASE_STRIP=symbols`, stripped symbols |
| Profile incremental setting | `CARGO_PROFILE_RELEASE_INCREMENTAL=false`, `CARGO_INCREMENTAL=0` |
| Build receipt | `probes/T-RUAN-0093/build-cargo-run-receipt.json` |
| Build exit and state | `0`, held true |
| Earlier attempt receipt | `probes/T-RUAN-0093/build-candidate-receipt.json` |
| Earlier attempt result | WSL `cmd.exe` refused with `OSError: Exec format error` |
| Candidate before bytes | `7532544` |
| Candidate before digest | `blake3:293509cffa4fbc069e47d6abffc20f81d0df196752c5546e83900f6d05a8b44d` |
| Candidate after bytes | `7539200` |
| Candidate after digest | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` |
| Earlier refresh attempt | `probes/T-RUAN-0093/program-refresh-claim-t93.json`, refusal `program-refresh-proof-absent`, held false |
| Refresh proof | `probes/T-RUAN-0093/proof-program-refresh-t93.json` |
| Refresh receipt | `probes/T-RUAN-0093/program-refresh-receipt.json` |
| Registered digest after refresh | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` |
| Refresh registry file | `lives/ruan/t-ruan-0049-install-route/orchestration-devkit/scope/programs.json` |

Ruan ran `program-refresh` with a ticket and proof after the candidate digest changed. The door route updated its own registry file at the place shown in the table. That file is the door route target and stays outside the branch commit.

## Four: real-world candidate checks

Ruan ran every check through the door in the required order. The candidate answers help, keeps the hash result, refuses unknown words and holds selftest.

| Check | Exact command | Exit | Result | Output digest | Evidence |
| --- | --- | --- | --- | --- | --- |
| Help flag | `run --program candidate-devkit-example.exe --ticket T-RUAN-0093 -- --help` | `0` | held true, `Usage:` first, empty standard error, 741 bytes | `blake3:982fb80e4a4492caf60a87b97fa631264973713ff9bff2d461ed273b3f79080f` | `probes/T-RUAN-0093/candidate-help-full.json` |
| Hash check | `run --program candidate-devkit-example.exe --ticket T-RUAN-0093 -- hash AGENTS.md` | `0` | held true, `blake3:f61f1c47f71af7445715680ba60b54b53ad944e6f89183e39ee2974cf9630756` | `blake3:5c45898dfa9013471d4085c73f16924060c0835c51f0078cef43b84f02abb305` | `probes/T-RUAN-0093/candidate-hash-full.json` |
| Unknown subcommand | `run --program candidate-devkit-example.exe --ticket T-RUAN-0093 -- frobnicate` | `1` | held false, `run-failed`, `REFUSED unknown-subcommand`, empty standard output | `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262` | `probes/T-RUAN-0093/candidate-unknown-full.json` |
| Selftest | `run --program candidate-devkit-example.exe --ticket T-RUAN-0093 --env DEVKIT_ROOT=F:/Documents/systems_orchestration_manager --capture-to probes/T-RUAN-0093/candidate-selftest-devkitroot.log -- selftest` | `0` | held true, `346/346 held`, 44479 bytes | `blake3:9774e94eb56d3de040741b0de680f93a028186ba382573c1fb07f17529b7618b` | `probes/T-RUAN-0093/candidate-selftest-devkitroot.log` |
| Short help | `run --program candidate-devkit-example.exe --ticket T-RUAN-0093 -- -h` | `0` | held true, `Usage:` first, empty standard error | `blake3:982fb80e4a4492caf60a87b97fa631264973713ff9bff2d461ed273b3f79080f` | `probes/T-RUAN-0093/candidate-h-short-full.json` |
| Help verb | `run --program candidate-devkit-example.exe --ticket T-RUAN-0093 -- help` | `0` | held true, `Usage:` first, empty standard error | `blake3:982fb80e4a4492caf60a87b97fa631264973713ff9bff2d461ed273b3f79080f` | `probes/T-RUAN-0093/candidate-help-verb-full.json` |
| Help for verb | `run --program candidate-devkit-example.exe --ticket T-RUAN-0093 -- help hash` | `0` | held true, `Usage: devkit-example hash [options]` first | `blake3:439c3654c8ce19e486e5c9348a054ab132499151f9b3c765da03412c3b5574b5` | `probes/T-RUAN-0093/candidate-help-hash-full.json` |
| Help after verb | `run --program candidate-devkit-example.exe --ticket T-RUAN-0093 -- hash --help` | `0` | held true, `Usage:` first, no hash side effect | `blake3:982fb80e4a4492caf60a87b97fa631264973713ff9bff2d461ed273b3f79080f` | `probes/T-RUAN-0093/candidate-hash-help-full.json` |
| Help for unknown verb | `run --program candidate-devkit-example.exe --ticket T-RUAN-0093 -- help frobnicate` | `2` | held false, `run-failed`, `error: unknown subcommand` | `blake3:a0bcbfa0350ce7fe8a52a4b698433ba75e83f6d4ac795b6c387f00901836e852` | `probes/T-RUAN-0093/candidate-help-unknown-full.json` |
| Live door unknown word | `devkit-example frobnicate` | `1` | `REFUSED unknown-subcommand`, empty standard output | `blake3:412644c2e692b51ecde49df3764591d42379251dc4d85f6eae27e83451e72fb5` | `probes/T-RUAN-0093/live-door-unknown-stderr.txt` |

The candidate help line meets the readiness condition. The unknown subcommand refusal keeps the live door shape.

| Candidate findings item | Value |
| --- | --- |
| Candidate command findings lane record | `probes/T-RUAN-0093/candidate-command-findings.json` |
| Candidate command findings branch copy | `lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0093/candidate-command-findings.json` |

## Five: readiness line on T90 staging page

Ruan updated the readiness line on all four T90 staging copies through a door script. The line states that the candidate meets the help condition with the exact command and exit code. The old candidate digest stays as a mismatched row with its reason.

| Readiness item | Value |
| --- | --- |
| Office staging page | `probes/T-RUAN-0090/final-ticket.md` |
| Office ticket copy | `tickets/T-RUAN-0090.md` |
| Branch ticket copy | `lives/ruan/t-ruan-0057-llvm-install/tickets/T-RUAN-0090.md` |
| Branch gate-stage page | `lives/ruan/t-ruan-0057-llvm-install/probes/T-RUAN-0090/gate-stage/T-RUAN-0090.md` |
| Staging bytes | `22393` |
| Staging digest | `blake3:690f45ebcc85d750832847d887c520f4fef4439d8a35b46bc39d49b71a90ab4c` |
| Staging CRLF | `0` |
| Update script | `probes/T-RUAN-0093/update_staging_readiness_t93.py` |
| Update script digest | `blake3:4f76ca79fbe96fee5d062d1431459afa3aafa430ad131ac819af3e6c8d08ab31` |
| Update proof | `probes/T-RUAN-0093/proof-update-staging-readiness-t93.json` |
| Update receipt | `probes/T-RUAN-0093/t90-readiness-help-receipt.json` |
| Old candidate digest row | `blake3:293509cffa4fbc069e47d6abffc20f81d0df196752c5546e83900f6d05a8b44d`, kept mismatched with reason |
| Old runbook and README digest row | `blake3:8d60e0406b326a96195bdd42338c9a778beb5f8455232b8fae6fc1b4323da98a`, kept mismatched with reason |
| Help condition state | condition holds, met |
| Exact help command in readiness line | `candidate-devkit-example.exe --help`, exit `0` |
| Staging gate state | pass |
| Staging gate findings | `0` |
| Staging gate prose strings | `499` |
| Staging gate raw receipt | `probes/T-RUAN-0093/gate-t90-raw-t93.json` |
| Staging gate stdout digest | `blake3:b6bac69a427a2371d06030ea80f2da57d3537a154923636c11b5f92b6feac404` |

## Six: branch evidence copies

Ruan copied the candidate command findings and T93 evidence into branch evidence byte for byte. Every copy matches its source bytes and carries zero CRLF.

| Evidence group | Count | Match | CRLF | Receipt |
| --- | --- | --- | --- | --- |
| Earlier issued candidate findings | `1` | true | `0` | `probes/T-RUAN-0093/evidence-copy-receipt-t93.json` |
| Candidate checks and receipts | `15` | true | `0` | `probes/T-RUAN-0093/evidence-copy-receipt-t93.json` |
| Check-ins and Debian receipt | `5` | true | `0` | `probes/T-RUAN-0093/evidence-copy-more-receipt-t93.json` |
| Branch evidence root | `lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0093/` | none | none | `copy_evidence_t93.py` |
| Earlier findings branch copy | `lives/ruan/t-ruan-0057-llvm-install/evidence/authority/T-RUAN-0092/candidate-command-findings.json` | true | `0` | `blake3:adb840f086876990661c55402403f7077c5b3134568fb570d52477c15643a287` |
| Earlier findings copy proof | `probes/T-RUAN-0093/evidence-copy-receipt-t93.json` | none | none | held true |
| Candidate help branch copy digest | `blake3:7089651fd43193db9e2d7234a2f96ad33df33032a9dbca173851b3fe9f20d73e` | none | none | `probes/T-RUAN-0093/evidence-copy-receipt-t93.json` |
| Candidate selftest branch copy digest | `blake3:9774e94eb56d3de040741b0de680f93a028186ba382573c1fb07f17529b7618b` | none | none | `probes/T-RUAN-0093/evidence-copy-receipt-t93.json` |
| Debian carrier branch copy digest | `blake3:5e3db9ba4ab74bce84259c948838f2e7c2e7c53b133d3a63b1c3239c1d99f186` | none | none | `probes/T-RUAN-0093/evidence-copy-more-receipt-t93.json` |
| Raw live-door logs | lane only, not branch evidence | none | none | commit prose check refuses tool-output semicolons |

## Seven: lifestream check-ins and Debian carrier

Ruan made one check-in attempt to Marlowe and one to Oriel through the lifestream route. The endpoint refused both connections with the same text, and Ruan recorded each refusal without retry. No lifestream MCP command or stream ran because the route did not answer.

| Check-in item | Value |
| --- | --- |
| Check-in time | `2026-12-26T05:14:28Z` |
| Marlowe receipt | `probes/T-RUAN-0093/checkin-marlowe.json` |
| Marlowe raw receipt | `probes/T-RUAN-0093/checkin-marlowe-raw.json` |
| Marlowe refusal | `lifestream-not-answering` |
| Oriel receipt | `probes/T-RUAN-0093/checkin-oriel.json` |
| Oriel raw receipt | `probes/T-RUAN-0093/checkin-oriel-raw.json` |
| Oriel refusal | `lifestream-not-answering` |
| Exact refusal text | `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)` |
| Retry after refusal | none |

Ruan ran one Debian carrier check through the WSL Debian path before any Debian claim. Debian answered with its own release name, Python version and kernel.

| Debian carrier item | Value |
| --- | --- |
| Carrier | Door script through WSL Debian python3 |
| Debian release | Debian GNU/Linux 13 (trixie) |
| Debian ID | `debian`, version `13` |
| Python version | `3.13.5` |
| Kernel release | `6.18.33.2-microsoft-standard-WSL2` |
| OS release digest | `blake3:718b6f9482167fc8ab10b7b05007212a7a3e68401f1f2850aa90ebdf7cf87765` |
| Carrier receipt | `probes/T-RUAN-0093/debian-carrier-receipt.json` |
| Carrier script | `probes/T-RUAN-0093/debian_carrier_t93.py` |
| Carrier proof | `probes/T-RUAN-0093/proof-debian-carrier-t93.json` |

## Eight: gate, live state and branch records

Ruan gated both the T90 staging page and this final ticket with the pinned family prose gate. The live door and live marker digests stayed unchanged.

| Record item | Value |
| --- | --- |
| Gate pin | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Gate proof | `probes/T-RUAN-0093/proof-gate-t93.json` |
| T93 gate raw receipt | `probes/T-RUAN-0093/gate-t93-raw.json` |
| T93 gate state | pass |
| T93 gate findings | `0` |
| T90 gate raw receipt | `probes/T-RUAN-0093/gate-t90-raw-t93.json` |
| T90 gate state | pass |
| T90 gate findings | `0` |
| Live door before | `orchestration-devkit/target/release/devkit-example.exe`, `7217664` bytes, `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Live door after | `orchestration-devkit/target/release/devkit-example.exe`, `7217664` bytes, `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` |
| Live marker before | `orchestration-devkit/devkit-marker.json`, `816` bytes, `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943` |
| Live marker after | `orchestration-devkit/devkit-marker.json`, `816` bytes, `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943` |
| Live unchanged proof | `true` |
| Commit identity | `Ruan <ruan@family>` |
| Branch | `ruan/t-ruan-0057-llvm-install` |
| Worktree | `lives/ruan/t-ruan-0057-llvm-install` |
| Commit message | `probes/T-RUAN-0093/commit-message-t93.txt` |
| Commit receipt | `probes/T-RUAN-0093/commit-receipt-93.json` |
| Push receipt | `probes/T-RUAN-0093/push-receipt-93.json` |
| Sync script | `probes/T-RUAN-0093/sync_t93_ticket.py` |
| Sync proof | `probes/T-RUAN-0093/proof-sync-t93.json` |
| Sync receipt | `probes/T-RUAN-0093/sync-ticket-receipt.json` |
| Merge | none |
| Live swap | not done, waits for Ala word |

## Nine: completion

Ruan completed the candidate help line, the real-world checks, the readiness update and the branch evidence copies. The candidate meets the help condition and the selftest stays held. Ruan stops at staging, leaves live state unchanged and waits for Ala word.
