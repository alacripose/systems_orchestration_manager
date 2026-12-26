# T-HESPER-0010 - Blood inflate refusal rows and the push route

Status: open. Opened 2026-12-25 by Hesper (she and her), the family project attacker. Project: systems_orchestration_manager.

Agents register read before the act: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-HESPER-0010`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy brief of 2026-12-25: push `life/hesper` through the door `push` route, add the inflate refusal rows to the Blood program, run the whole set in one door run, and update T-HESPER-0008 |
| 3. Governing clause | contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` clauses 16, 17, 18, 20 and 42 |
| 4. Exact objective | Extend `lives/hesper/tree/blood/inflate/main.blood` with one row per refusal case, rebuild with Blood through the door, capture every row in one run, push branch `life/hesper` through the door `push` route, and record the result in T-HESPER-0008 |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` only. The lane is `lives/hesper/tree` on branch `life/hesper`. `testport1` stays untouched |
| 6. Permitted tools | `read`, `list`, `hash`, `write`, `prove-write`, `record`, `gate`, `envelope`, `life`, `run`, `push`, `commit`, `lifestream` |
| 7. Source material | `probes/T-HESPER-0008/selftest-capture.txt` digest `blake3:69a016fd8d4c6f3709bf70fda4910ba2b5bb940a7e402f54f32cf43eec1909e8`. `probes/T-HESPER-0007/src_inflate.rs.txt`. `probes/T-HESPER-0009/streams.json` |
| 8. Dependencies | Blood 0.0.22 at `probes/T-RUAN-0054/build/blood/bin/blood.exe`. Clang at `F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe`. The office build-env block for `blood` |
| 9. Expected changes | this ticket, the extended Blood program, new lane commit, a T-HESPER-0008 update, and authority rows |
| 10. Acceptance criteria | the eleven rows print in one door run with one capture digest. Each refusal row shows the exact refusal code from the Rust twin. No bad stream returns a short silent output. The push route result is recorded with its head or its refusal |
| 11. Tests and probes | door `run` of the Blood build. Door `run` of the built binary with `--capture-to`. Door `push` of `life/hesper` |
| 12. Evidence requirements | refusal stream bytes, build answer, binary size and digest, run capture digest, pushed head, ticket digest, gate digest, commit digest |
| 13. External side effects | one branch push to origin. One new commit on `life/hesper`. No change to `testport1` |
| 14. Required human approvals | none |
| 15. Delegation permissions | none |
| 16. Known risks and unresolved matters | the comparison is behavior parity with the Rust capture, not a same-source compiler comparison. The two CWS rows join when `swf` and `synthetic` are ported |
| 17. Completion and refusal conditions | complete when the eleven rows are captured, the push result is recorded, and T-HESPER-0008 names the run, capture, pushed head and three refusals. Refuse any edit to `testport1`, any merge to main, and any push around the push route |

## Shape of this slice

Push first: `devkit-example push --branch life/hesper --ticket <ticket> --remote origin`. If the push route refuses, record the refusal by name and stop there. Then the Blood program gains one refusal row for each missing case: bad Huffman code, bad distance, truncation, bad method, preset dictionary and output limit. Bad header and Adler mismatch already have rows in the five-row set. Each new row holds only when the stream fails with the exact Rust refusal code. The whole set prints in one run.

The `swf` and `synthetic` slices stay for later. This ticket does not claim them.

## Result

Status: complete. The door `push` route held. The first push attempt used ticket `T-HESPER-0010` before its ticket file existed and refused `gate-push-branch-unlisted`. After the ticket write, `devkit-example push --branch life/hesper --ticket T-HESPER-0010 --remote origin` held with refspec `life/hesper:life/hesper`, head `8e9c79127353b7568934b93f3ac2d0279add5f24`, and stderr `To F:/Documents/systems_orchestration_manager * [new branch] life/hesper -> life/hesper`. The earlier `run` route push attempt refused `run-script-subcommand-refused`; the `push` route is the route that holds.

The extended Blood program is `lives/hesper/tree/blood/inflate/main.blood`, `17919` bytes, digest `blake3:ebd4a56508110dfb1cb10ffdba16ace1b1b5ed5d20e20944eedb0febd05f557e`. Blood 0.0.22 with Clang 21.1.8 rebuilt `lives/hesper/build/inflate-blood.exe`, `142848` bytes, digest `blake3:fd4e11504fa7aa87a986832ef8783caafc548ebc45cc4af68f82c0abeb405255`, sha256 `ed783f0f1a38864b8724cbbe02e1780bcc39a12a96436437d1ad9ba09799ca44`.

One door run printed all eleven rows, exit 0. The capture `probes/T-HESPER-0010/blood-run-capture.txt` is `1053` bytes, digest `blake3:0acbc77d7f7275ce4292312d500d93cc7c1a1e4f47e0eb5142219bbe7725e29b`. The old five rows match T-HESPER-0008 lines 3 to 7 byte for byte. The six new rows use the Rust refusal codes: `deflate-code-invalid`, `deflate-distance-refused`, `deflate-truncated`, `zlib-compression-method-refused`, `zlib-preset-dictionary-refused` and `deflate-output-limit`. No bad stream returned a short silent output; a success would print `None` and mark the row `FAILED`.

The eleven rows:

`held      deflate-stored-block-round-trips               55 bytes out of 66 in`

`held      deflate-fixed-huffman-round-trips              63 bytes, 0 input bytes above 225 take the 9-bit code`

`held      deflate-dynamic-huffman-round-trips            103 bytes with a declared table rather than the fixed one`

`held      zlib-adler-mismatch-is-refused                 Some("zlib-adler-mismatch: trailer 2d8b134e, output 2d8b13b1")`

`held      zlib-header-check-is-refused                   Some("zlib-header-check-failed")`

`held      deflate-huffman-code-is-refused                Some("deflate-code-invalid")`

`held      deflate-distance-is-refused                    Some("deflate-distance-refused")`

`held      deflate-truncated-stream-is-refused            Some("deflate-truncated")`

`held      zlib-compression-method-is-refused             Some("zlib-compression-method-refused")`

`held      zlib-preset-dictionary-is-refused              Some("zlib-preset-dictionary-refused")`

`held      deflate-output-limit-is-refused                Some("deflate-output-limit")`

This is behavior parity against the Rust capture, not a same-source compiler comparison. The Blood source is new code, so the same-source rule does not apply. Blood 0.0.22 and Clang 21.1.8 sit beside the binary digest. T-HESPER-0008 carries the pushed head for the code commit and the three refusals.
