# T-HESPER-0013 - close the swf slice: remaining refusals, bad body and library refusal row

Status: open. Opened 2026-12-25 by Hesper (she and her), the family project attacker. Project: systems_orchestration_manager.

Agents register read before the act: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-HESPER-0013`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy answers of 2026-12-25 to T-HESPER-0012 questions 1 to 4: add the library broken-stream row and the CWS bad-body row, port the remaining swf refusals, strip pushed heads from T-HESPER-0008 so tickets point at the code commit and the authority row |
| 3. Governing clause | contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` clauses 16, 17, 18, 20 and 42 |
| 4. Exact objective | Extend `lives/hesper/tree/blood/inflate/main.blood` with the remaining swf refusals, the bad-body CWS row and one `std.compress.deflate` broken-stream row, then build, run, capture, commit and push on `life/hesper`; strip pushed heads from T-HESPER-0008 |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` only. Lane `lives/hesper/tree` on branch `life/hesper`. `testport1` is read-only source through the door |
| 6. Permitted tools | `read`, `list`, `hash`, `write`, `prove-write`, `record`, `gate`, `envelope`, `life`, `run`, `push`, `commit`, `lifestream` |
| 7. Source material | `probes/T-HESPER-0011-src-swf.txt` digest `blake3:8eda866c2e6c83ccf0da32672518b862f98e511b683a26e861bebf369bec6d14`. `probes/T-HESPER-0008/selftest-capture.txt`. `probes/T-HESPER-0012/main.blood` |
| 8. Dependencies | Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8. Office build-env block for `blood` |
| 9. Expected changes | this ticket, the extended Blood program, the lane commit and push, the T-HESPER-0008 pushed-head strip and update, an authority row |
| 10. Acceptance criteria | all rows print in one door run with one capture digest, every row `held`. Every swf refusal code the Rust `swf::open` returns is refused by name here. The library row names the std error that answers the hand-written refusal. Any refusal is recorded with exact command and output |
| 11. Tests and probes | door read of the standard signatures. Door `run` of the Blood build. Door `run` of the built binary with `--capture-to`. Door `push` of `life/hesper` |
| 12. Evidence requirements | fixture bytes, build answer, binary size and digest, capture digest, ticket digest, gate digest, commit digest, authority row |
| 13. External side effects | one branch push to origin. Commits on `life/hesper`. No change to `testport1` |
| 14. Required human approvals | none |
| 15. Delegation permissions | none |
| 16. Known risks and unresolved matters | behavior parity against the Rust capture, not a same-source compiler comparison. Tag-body refusal port covers the open-time checks for RemoveObject, SetBackgroundColor, RemoveObject2, PlaceObject header fields, DefineSprite inner stream and the ExportAssets table. Shape, text, action and sound tag readers are tolerant or named unsupported in Rust, not open refusals. The worktree route still has no repository selector; T-HESPER-0004 carries that request and the slice stays in the lane |
| 17. Completion and refusal conditions | complete when all rows are captured, committed and pushed, T-HESPER-0008 carries no pushed head, and the authority row names the pushed head. Refuse any edit to `testport1`, any merge to main, and any push around the push route |

## Fixture origin

The 141-byte `PLAYABLE_FWS` literal is the output of the Node port of `testport1/src/synthetic.rs` at `probes/T-HESPER-0011/gen-swf-fixture.js`. For the new tag-refusal fixtures the script `probes/T-HESPER-0013/build-main3.js` builds valid FWS headers with one bad tag each: a 1-byte `SetBackgroundColor` for `reader-end`, a 1-byte `ExportAssets` for `exports-truncated`, a 2-byte `ExportAssets` with count 1 and no id for `exports-id-truncated`, and a 5-byte `ExportAssets` whose name lacks a NUL for `exports-name-unterminated`. The bad-body CWS is a CWS header declaring 141 over the 66-byte bad-Adler stream for `swf-body-refused`.

## FileLength and Adler check

In a SWF, `FileLength` counts the 8-byte header, so a CWS body must inflate to exactly `FileLength - 8`; the synthetic movie declares 141 and inflates to 133. The Adler-32 trailer is the only big-endian number in a compressed movie, and the hand-written `zlib` reads it big-endian and compares it with its output. The Rust `read_header` maps a bad Adler to `swf-body-refused` and has no separate FileLength-equality refusal, so Blood does not invent one; the fixture script checks the 141 = 8 + 133 relation for the held CWS movie.

## Remaining refusals and the library row

The remaining `swf::open` refusal codes are `swf-body-refused`, `reader-end`, `exports-truncated`, `exports-id-truncated` and `exports-name-unterminated`; all five get rows. The library row calls `std.compress.deflate.inflate_zlib` on the bad-Adler stream and prints the std error name beside the hand-written refusal name, so the ticket records which std error answers `zlib-adler-mismatch`.
## Result

Code commit: this commit lands `blood/inflate/main.blood` and this ticket body on `life/hesper`. The exact code commit hash is recorded in the follow-up ticket update. The push head is recorded in the authority row `logs/authority/2026-12-25-hesper-swf-closure.jsonl`, not in this ticket body.

Worktree: the door worktree route still has no repository selector. `T-HESPER-0004`, owned by Ruan, carries that request; the slice stayed in the hesper lane `lives/hesper/tree` on branch `life/hesper`.

Read and build through the door. The standard signature file is Blood 0.0.22 store vintage `#97d9c993`, digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0`; the version sits beside the binary digest. Load held after two compile refusals were answered, both `run-failed` with `old_syntax` on `let mut` in the new tag checks. Build held with Clang 21.1.8 and `BLOOD_OBJ_CACHE=0`, scratch under `lives/hesper/build`.

Binary: `lives/hesper/build/inflate-blood.exe`, 253440 bytes, `blake3:b7a549a5ed47f18dcffd0b7838d062365012c3e0097e168cbe15e2ee34055e4f`, sha256 `c79e6fd6d6d3e2625e0e2d781f1d854d961c66bf862dd6ed0988527f811673d8`. Source: `lives/hesper/tree/blood/inflate/main.blood`, 36409 bytes, `blake3:b4849cbadf8c441c9c29083c343280c34882fab1bc8b6372eb870acc12e92a8a`. The fixtures come from `probes/T-HESPER-0013/build-main3.js`: four FWS movies with a valid header and one bad tag each, the 74-byte bad-body CWS over the bad-Adler stream, and the 141-byte synthetic movie literal from `probes/T-HESPER-0011/gen-swf-fixture.js`.

Run through the door with `--capture-to probes/T-HESPER-0013/blood-run-capture.txt`: exit 0, held true. The capture is 2294 bytes, `blake3:50296161f231204affb886752e07d5a9eb9b9c60fee108c2c0deb9091bcfeef3`. Twenty-five rows printed and every row starts `held`. The six new rows printed:

```
held      swf-bad-body-is-refused                        Some("swf-body-refused")
held      swf-reader-end-is-refused                      Some("reader-end")
held      swf-exports-truncated-is-refused               Some("exports-truncated")
held      swf-exports-id-truncated-is-refused            Some("exports-id-truncated")
held      swf-exports-name-unterminated-is-refused       Some("exports-name-unterminated")
held      swf-cws-std-deflate-refusal-is-named           ChecksumMismatch answers zlib-adler-mismatch
```

The library row called `std.compress.deflate.inflate_zlib` on the bad-Adler stream. The std error `ChecksumMismatch` answers the hand-written refusal name `zlib-adler-mismatch`. The previous library row still holds with 133 equal bytes on the fixed CWS movie.

Parity: behavior parity against the Rust capture `probes/T-HESPER-0008/selftest-capture.txt`. The first nineteen rows are unchanged; the four Rust swf rows still match lines 8 to 11 byte for byte. The new swf refusal rows assert the exact refusal codes the Rust `swf::open` returns, and their printed shape is `Some("code")`; no Rust selftest twin rows exist for them. The full `swf::open` refusal code set is covered: `swf-truncated`, `swf-signature-refused`, `swf-body-too-large`, `swf-body-refused`, `zws-not-played`, `reader-end`, `exports-truncated`, `exports-id-truncated` and `exports-name-unterminated`. This is not a same-source compiler comparison.

Refusals this turn: load refused `run-failed` with `old_syntax` twice on `let mut` in the new checks. Check-ins to Marlowe and Oriel at 08:20 UTC, the first attempt of the 08:15 to 08:30 block, both refused `lifestream-not-answering` with detail `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)`; receipts are `probes/T-HESPER-0013/checkin-marlowe.json` and `probes/T-HESPER-0013/checkin-oriel.json`. No other refusal.
