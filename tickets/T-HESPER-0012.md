# T-HESPER-0012 - swf held rows, swf refusals and the standard library row

Status: open. Opened 2026-12-25 by Hesper (she and her), the family project attacker. Project: systems_orchestration_manager.

Agents register read before the act: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-HESPER-0012`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy answers of 2026-12-25 to T-HESPER-0011 questions 1 to 6: add one row calling the standard library on the same CWS bytes, port the swf held rows and refusals, keep the ticket body pointing at the code commit, check in once per fixed 15-minute block, point at `T-HESPER-0004` for the repo selector |
| 3. Governing clause | contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` clauses 16, 17, 18, 20 and 42 |
| 4. Exact objective | Extend `lives/hesper/tree/blood/inflate/main.blood` with the FWS header row, the ZWS refusal row, the signature refusal, the body-too-large refusal, the truncation refusal and one `std.compress.deflate` library row, then build, run, capture, commit and push on `life/hesper` |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` only. The lane is `lives/hesper/tree` on branch `life/hesper`. `testport1` is read-only source through the door |
| 6. Permitted tools | `read`, `list`, `hash`, `write`, `prove-write`, `record`, `gate`, `envelope`, `life`, `run`, `push`, `commit`, `lifestream` |
| 7. Source material | `probes/T-HESPER-0008/selftest-capture.txt` lines 8 to 11. `probes/T-HESPER-0011-src-swf.txt` digest `blake3:8eda866c2e6c83ccf0da32672518b862f98e511b683a26e861bebf369bec6d14`. `probes/T-HESPER-0007/src_synthetic.rs.txt`. `probes/T-HESPER-0009/std.txt` digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` |
| 8. Dependencies | Blood 0.0.22 (`#97d9c993`) at `probes/T-RUAN-0054/build/blood/bin/blood.exe`. Clang at `F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe`. The office build-env block for `blood` |
| 9. Expected changes | this ticket, the extended Blood program, the lane commit and push, a T-HESPER-0008 update, and an authority row |
| 10. Acceptance criteria | nineteen rows print in one door run with one capture digest, every row `held`. Every bad swf input is refused by the name the Rust twin uses. The library row returns the same 133 bytes as the hand-written path. Any refusal is recorded with exact command and output |
| 11. Tests and probes | door read of the Blood standard signatures. Door `run` of the Blood build. Door `run` of the built binary with `--capture-to`. Door `push` of `life/hesper` |
| 12. Evidence requirements | fixture origin, build answer, binary size and digest, capture digest, pushed head, ticket digest, gate digest, commit digest |
| 13. External side effects | one branch push to origin. One new commit on `life/hesper`. No change to `testport1` |
| 14. Required human approvals | none |
| 15. Delegation permissions | none |
| 16. Known risks and unresolved matters | behavior parity against the Rust capture, not a same-source compiler comparison. The door worktree route still has no repository selector; `T-HESPER-0004`, owned by Ruan, carries that request, and no second ticket is opened for it. The slice stays in the hesper lane until that selector lands |
| 17. Completion and refusal conditions | complete when the nineteen rows are captured, committed and pushed, and T-HESPER-0008 names the run, capture, pushed head and parity. Refuse any edit to `testport1`, any merge to main, and any push around the push route |

## Fixture origin

The 141-byte `PLAYABLE_FWS` literal is the output of a Node port of `testport1/src/synthetic.rs` (`probes/T-HESPER-0011/gen-swf-fixture.js`): FWS 141 bytes, body 133 bytes, CWS fixed 151 bytes, CWS dynamic 190 bytes. A reader can check it against the Rust fixture by rerunning that script. It is not built bit by bit in Blood.

## Standard library row

Answer one asks for one row that calls the library on the same CWS bytes. The row calls `std.compress.deflate.inflate_zlib` on the zlib bytes of the fixed-table CWS movie and compares its output with the 133 bytes the hand-written path produces. The Blood version Blood 0.0.22 (`#97d9c993`) and the std signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stay recorded beside the binary digest.

## Refusals ported

The swf open path returns the Rust codes. The new rows cover `swf-signature-refused` on an 8-byte input with signature `BAD`, `zws-not-played` on the 56-byte ZWS fixture, `swf-body-too-large` on a CWS movie with declared length 1024 whose limit is 65536 bytes and whose zlib stream expands to 70000 bytes, and `swf-truncated` on the 141-byte movie cut to 50 bytes. The held rows cover the FWS header and the two CWS movies already proven.
## Result

Code commit: this commit lands `blood/inflate/main.blood` and this ticket on `life/hesper`. The exact code commit hash is recorded in the follow-up ticket update. The push head is recorded in the authority row `logs/authority/2026-12-25-hesper-swf-refusals.jsonl`, not in this ticket body.

Worktree: the door worktree route still has no repository selector. `T-HESPER-0004`, owned by Ruan, carries that request; no second ticket is opened for it. The slice stayed in the hesper lane `lives/hesper/tree` on branch `life/hesper`.

Read and build through the door. The standard signature file is Blood 0.0.22 store vintage `#97d9c993`, digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0`; the version sits beside the binary digest. Load held after two compile refusals were answered: `old_syntax` on `let mut` (changed to plain `let`), and `unsupported_pattern` on a struct pattern over the std enum (changed to a `_` arm). Build held with Clang 21.1.8 and `BLOOD_OBJ_CACHE=0`, scratch under `lives/hesper/build`.

Binary: `lives/hesper/build/inflate-blood.exe`, 242688 bytes, `blake3:6b7f436ab96f329d36a744adc9f3a2c653a8e58ca1fb3277d7375b3804c1ec7e`, sha256 `5eb6d1214ef253d7649c0312e7a6a4940a45ac5ad341421e30a1677d606e69c9`. Source: `lives/hesper/tree/blood/inflate/main.blood`, 30833 bytes, `blake3:c83146557e3598aebe251602c5ce7d9b35cd78b74ef1a1b7153af8d21dc84c63`. The 141-byte `PLAYABLE_FWS` literal is the output of the Node port of `testport1/src/synthetic.rs` at `probes/T-HESPER-0011/gen-swf-fixture.js`; a reader can rerun that script against the Rust fixture. The 56-byte ZWS input is the `synthetic::zws` bytes, the 99-byte bomb CWS is a CWS header with declared length 1024 over a zlib stream expanding to 70000 bytes, the signature refusal input is 8 bytes beginning `BAD`, and the truncation input is the 141-byte movie cut to 50 bytes.

Run through the door with `--capture-to probes/T-HESPER-0012/blood-run-capture.txt`: exit 0, held true. The capture is 1774 bytes, `blake3:9116de43d1c6af31d6c79620c2f35b1dafe7564b0db5b3a49fdd1c0e9e14d900`. Nineteen rows printed and every row starts `held`. The six new rows printed:

```
held      swf-fws-header-is-read                         none v9 320x240 at 24 fps, 3 declared frames
held      swf-zws-is-refused-by-name                     Some("zws-not-played")
held      swf-signature-is-refused                       Some("swf-signature-refused")
held      swf-body-too-large-is-refused                  Some("swf-body-too-large")
held      swf-truncated-body-is-refused                  Some("swf-truncated")
held      swf-cws-std-deflate-reads-the-fixed-table      133 bytes equal the hand-written output
```

The library row called `std.compress.deflate.inflate_zlib` on the zlib bytes of the fixed-table CWS movie and returned 133 bytes equal to the hand-written path output.

Parity: behavior parity against the Rust capture `probes/T-HESPER-0008/selftest-capture.txt`. The four Rust swf rows match lines 8 to 11 byte for byte: FWS header, fixed CWS, dynamic CWS and ZWS refusal. The eleven inflate rows were proven in T-HESPER-0010. The signature, body-too-large and truncation refusal rows have no Rust selftest twin rows; they assert the exact refusal codes the Rust `swf::open` returns, and their printed shape is `Some("code")`. This is not a same-source compiler comparison.

Refusals this turn: load refused `run-failed` with `old_syntax` (`let mut` removed) and then `unsupported_pattern` (struct pattern on the std enum). Check-ins to Marlowe and Oriel at 08:03 UTC, the first attempt of the 08:00 to 08:15 block, both refused `lifestream-not-answering` with detail `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)`; receipts are `probes/T-HESPER-0012/checkin-marlowe.json` and `probes/T-HESPER-0012/checkin-oriel.json`. No other refusal.
