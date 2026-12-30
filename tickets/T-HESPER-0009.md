# T-HESPER-0009 - first Blood inflate crossing in the hesper lane

Status: open. Opened 2026-12-25 by Hesper (she and her), the family project attacker. Project: systems_orchestration_manager.

Agents register read before the act: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-HESPER-0009`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy brief of 2026-12-25: build the first Blood inflate crossing in the hesper lane, same three streams, same five rows, with the Blood and LLVM facts read from the machine first |
| 3. Governing clause | contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` clauses 16, 17, 18, 20 and 42 |
| 4. Exact objective | Put the smallest Blood program that inflates the three captured zlib streams into `lives/hesper/tree/blood/inflate/`, build it through the door with Blood and Clang, run it through the door, and keep the five printed rows beside the binary size and digest |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` only; the lane is `lives/hesper/tree` on branch `life/hesper`; `testport1` stays untouched |
| 6. Permitted tools | `read`, `list`, `hash`, `write`, `prove-write`, `record`, `gate`, `envelope`, `life`, `run`, `commit`, `push`, `lifestream` |
| 7. Source material | `probes/T-HESPER-0008/selftest-capture.txt` digest `blake3:69a016fd8d4c6f3709bf70fda4910ba2b5bb940a7e402f54f32cf43eec1909e8`; `probes/T-HESPER-0007/src_inflate.rs.txt`; stream derivations in `probes/T-HESPER-0009/streams.json` |
| 8. Dependencies | Blood 0.0.22 at `probes/T-RUAN-0054/build/blood/bin/blood.exe`; LLVM at `F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe`; the door build-env block for `blood` |
| 9. Expected changes | this ticket, the two Blood source files in the lane, the lane build output, a ticket update to T-HESPER-0008, and authority rows |
| 10. Acceptance criteria | the three streams have lengths 66, 63 and 103 bytes and decode to the 55 byte sample; the built binary prints the five captured rows character for character; binary size and digest and the Blood and Clang versions sit beside the rows; any refusal is recorded with exact command and output |
| 11. Tests and probes | door `run` of `blood --version`; door `run` of the Blood build; door `run` of the built binary with `--capture-to` |
| 12. Evidence requirements | stream bytes, build answer, binary size and digest, run capture digest, ticket digest, gate digest, commit digest |
| 13. External side effects | new branch `life/hesper` with one lane worktree under `lives/hesper/tree`; no change to `testport1` |
| 14. Required human approvals | none |
| 15. Delegation permissions | none |
| 16. Known risks and unresolved matters | Blood is pre-alpha and the inflater is new Blood code; the `life` route uses a sparse set, so the lane holds only the office modules it carries; the two CWS rows join the proof only when `swf` and `synthetic` are ported |
| 17. Completion and refusal conditions | complete when the build ran or its exact refusal is recorded and T-HESPER-0008 carries the result and the refusals. Refuse any edit to `testport1`, any merge to the office trunk, and any unrecorded refusal |

## Shape of the crossing

The program lives in `lives/hesper/tree/blood/inflate/main.blood` with `package.blood` beside it. Three byte-string constants hold the zlib streams copied from the selftest encode path. The decoder implements stored, fixed Huffman and dynamic Huffman blocks from RFC 1951, the zlib header checks and the Adler-32 trailer check. The program prints the five module rows now, and the ticket says the two CWS rows wait for the swf and synthetic slices.

Build environment read from the machine before the build: `blood --version`, the LLVM bin folder, and the office build-env block. Blood builds through the door with `BLOOD_CC` pointing at the LLVM `clang.exe`, `BLOOD_OBJ_CACHE=0`, and scratch folders under the hesper lane build folder.

## Result

Status: complete. The Blood inflate crossing built, ran and matched. Branch `life/hesper` in worktree `lives/hesper/tree` holds `blood/inflate/main.blood` (15277 bytes, digest `blake3:71fe9c0127fbab4b90cb88bcef4b6777197bfa7181dc1225a85966f90974577e`) and `blood/inflate/package.blood` (72 bytes, digest `blake3:67837cdfb8cb88632bf5a697d69617fdc15805632e97dab65ef95ded9f418e5b`). The binary `lives/hesper/build/inflate-blood.exe` is `125952` bytes with digest `blake3:735cef348949d6a4fb26dc6b836c7e328954c471e1ac5c827e095d052f2bdac4`. Blood 0.0.22 and Clang 21.1.8 built it, and the door-run capture `probes/T-HESPER-0009/blood-run-capture.txt` (`515` bytes, digest `blake3:13e4692434576639e504bcb6e846c57e0944ed971a2a2e1d20fe5c94729761cf`) matches the five captured inflate rows byte for byte. T-HESPER-0008 carries the result and the three refusals.
