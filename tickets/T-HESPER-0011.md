# T-HESPER-0011 - Blood standard library read, then the swf and synthetic slice

Status: open. Opened 2026-12-25 by Hesper (she and her), the family project attacker. Project: systems_orchestration_manager.

Agents register read before the act: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-HESPER-0011`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy brief of 2026-12-25: read the Blood 0.0.22 compression module through the door, decide and record why the next module uses or keeps the hand-written inflate, then port `swf` and `synthetic` so the two CWS rows join the proof |
| 3. Governing clause | contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` clauses 16, 17, 18, 20 and 42 |
| 4. Exact objective | Extend `lives/hesper/tree/blood/inflate/main.blood` with the synthetic movie and SWF open path, build and run through the door, capture all thirteen rows in one run, commit and push on `life/hesper` |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` only. The lane is `lives/hesper/tree` on branch `life/hesper`. `testport1` is read-only source through the door |
| 6. Permitted tools | `read`, `list`, `hash`, `write`, `prove-write`, `record`, `gate`, `envelope`, `life`, `run`, `push`, `commit`, `lifestream` |
| 7. Source material | `probes/T-HESPER-0008/selftest-capture.txt` digest `blake3:69a016fd8d4c6f3709bf70fda4910ba2b5bb940a7e402f54f32cf43eec1909e8`. `C:/Users/ala/Documents/testport1/src/swf.rs` digest `blake3:8eda866c2e6c83ccf0da32672518b862f98e511b683a26e861bebf369bec6d14`. `C:/Users/ala/Documents/testport1/src/synthetic.rs` digest from `probes/T-HESPER-0007/src_synthetic.rs.json`. `probes/T-HESPER-0009/std.txt` digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` |
| 8. Dependencies | Blood 0.0.22 at `probes/T-RUAN-0054/build/blood/bin/blood.exe`. Clang at `F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe`. The office build-env block for `blood` |
| 9. Expected changes | this ticket, the extended Blood program, the lane commit and push, a T-HESPER-0008 update, and authority rows |
| 10. Acceptance criteria | the thirteen rows print in one door run with one capture digest. The two CWS rows match lines 9 and 10 of the Rust capture byte for byte. The ticket records what the standard library covers and why the hand-written inflate stays. Any refusal is recorded with exact command and output |
| 11. Tests and probes | door read of the Blood standard signatures. Door `run` of the Blood build. Door `run` of the built binary with `--capture-to`. Door `push` of `life/hesper` |
| 12. Evidence requirements | standard library findings, synthetic fixture bytes, build answer, binary size and digest, run capture digest, pushed head, ticket digest, gate digest, commit digest |
| 13. External side effects | one branch push to origin. One new commit on `life/hesper`. No change to `testport1` |
| 14. Required human approvals | none |
| 15. Delegation permissions | none |
| 16. Known risks and unresolved matters | the comparison is behavior parity against the Rust capture, not a same-source compiler comparison. The synthetic movie bytes are embedded from the Rust fixture port. The door worktree route has no repo selector and free space is under 800 MB, so the slice stays in the hesper lane |
| 17. Completion and refusal conditions | complete when the thirteen rows are captured, committed and pushed, and T-HESPER-0008 names the run, capture, pushed head and parity. Refuse any edit to `testport1`, any merge to main, and any push around the push route |

## Standard library read from the machine

The read came through the door from `probes/T-RUAN-0054/build/blood/share/blood/skill/std.sig`, part of the Blood 0.0.22 install shipped with the `blood` binary (store vintage `#97d9c993`). The compression surface has three modules: `std.compress.deflate`, `std.compress.gzip` and `std.compress.zstd`.

`std.compress.deflate` covers raw DEFLATE and the zlib wrapper. It provides `inflate_raw`, `inflate_into`, `inflate_consumed`, `inflate_zlib`, `inflate_zlib_into`, `inflate_zlib_consumed` and `adler32` for reading, and `deflate`, `deflate_level`, `deflate_zlib`, `deflate_zlib_level` for writing. Its error enum is `Malformed`, `Truncated`, `OutputTooLarge`, `ChecksumMismatch`, `BlockLimit` and `UnsupportedDictionary`, and its options carry `max_out`, `max_blocks` and `size_hint`.

`std.compress.gzip` covers gzip inside one module: `decompress`, `decompress_into`, `compress`, `compress_level`, a streaming `Decoder` and a file `Reader`. Its error enum is `BadMagic`, `Corrupt`, `Truncated`, `ChecksumMismatch` and `OutputTooLarge`.

`std.compress.zstd` covers Zstandard frames with `decompress`, `compress`, options, dictionaries and header inspection. It does not cover SWF at all.

There is no separate zlib module: zlib is the `inflate_zlib` and `deflate_zlib` pair inside `std.compress.deflate`. The library can read both forms used in the row set, raw DEFLATE and zlib, and can write both. It cannot produce the exact fixed-literal and dynamic-literal blocks the Rust synthetic fixture uses: its writer exposes a compression level, not a block-type choice, and its error enum does not carry the Rust refusal names such as `deflate-code-invalid` or `zlib-adler-acl-mismatch`.

## Decision and reason

The next module keeps the hand-written inflate and the hand-written encoder. The reason has three parts. First, the two CWS rows need byte-exact synthetic movies of 151 and 190 bytes; only the fixed-literal and dynamic-literal encoders from `src/inflate.rs` produce those sizes. Second, the eleven existing rows prove failure names that map to the Rust refusal strings; the standard library returns one `Malformed` value for several of them, so calling it would either lose those names or need a second refusal table. Third, using the library for CWS decompression would create a second inflate path next to the proven one. The standard library stays a recorded dependency for a later slice, with its version and signature digest written beside the binary digest.

## Shape of the slice

Synthetic: the Rust `synthetic::playable` movie is 141 bytes in `FWS` form with a 133-byte body after the 8-byte header. Its tag stream carries one `DefineShape3` and three `ShowFrame` tags. The Blood program holds the 141 fixture bytes as a literal produced from the Rust generator and builds `CWS` with the fixed-literal and dynamic-literal encoders, then opens each movie through a ported `swf::open`: signature check, signature-specific body (plain or `zlib`), SWF rect and frame rate and frame count, tag walk, frame and shape counts. The two CWS rows are appended after the eleven rows, so the full set is thirteen rows in one capture.

The door worktree route takes `--add <path> --branch <name> --base <ref> --ticket <id>` and has no repository selector for `testport1`. The lane stays `lives/hesper/tree` on branch `life/hesper`.

## Result

Worktree: the door worktree route still has no repository selector (usage `worktree --add <path> --branch <name> --base <ref> --ticket <id>`), so the slice stayed in the hesper lane `lives/hesper/tree` on branch `life/hesper`.

Read and build through the door. The standard signature file read: `probes/T-RUAN-0054/build/blood/share/blood/skill/std.sig`, 535865 bytes, digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0`; the version beside it is Blood 0.0.22 store vintage `#97d9c993`. Load through the door: exit 0, held true. Build through the door with Clang 21.1.8 and `BLOOD_OBJ_CACHE=0`, scratch under `lives/hesper/build`: exit 0, held true.

Binary: `lives/hesper/build/inflate-blood.exe`, 162304 bytes, `blake3:18e976d88832ad80666674ef1442798102bba6da1b976c50bc5314e7ed10310c`, sha256 `fd478ffc0ae14e7b5b5aff2c2b983b908e0e6b4ce2cbe88e83bc7e82227f4b30`.

Source: `lives/hesper/tree/blood/inflate/main.blood`, 27014 bytes, `blake3:0c2508870ce236df7143c7d4117d27f6ee86462064ad33021111abcffd3f6b31`. The synthetic movie bytes were checked by a Node port of `src/synthetic.rs` (`probes/T-HESPER-0011/gen-swf-fixture.js`): FWS 141 bytes, body 133 bytes, CWS fixed 151 bytes, CWS dynamic 190 bytes. The Blood program carries the 141-byte fixture literal, constructs both CWS movies with its own fixed-literal and dynamic-literal encoders, and opens them with the ported SWF header and tag walk.

Run through the door with `--capture-to probes/T-HESPER-0011/blood-run-capture.txt`: exit 0, held true. The capture is 1245 bytes, `blake3:44804320931afd705d0db71793be4b45cb62c6bdce3fb3bcb1f40b73f3010461`. It holds thirteen rows in one run, every row starting `held`. The two new rows are:

```
held      swf-cws-inflates-with-the-fixed-table          133 of 151 bytes, 3 frames, 1 shape(s)
held      swf-cws-inflates-with-a-dynamic-table          133 of 190 bytes, 3 frames, 1 shape(s)
```

Parity: behavior parity against the Rust capture `probes/T-HESPER-0008/selftest-capture.txt`. All thirteen rows match the Rust capture lines byte for byte; the eleven inflate rows were already proven in T-HESPER-0010, and the two CWS rows match lines 9 and 10. This is not a same-source comparison.

Refusals recorded this turn: Marlowe check-in and Oriel check-in both refused `lifestream-not-answering`, detail `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)`, at 07:55 UTC. The prior attempt in the 07:45 to 08:00 window was at 07:46 UTC, so this is the second attempt in that window; receipts are `probes/T-HESPER-0011/checkin-marlowe.json` and `probes/T-HESPER-0011/checkin-oriel.json`. No other refusal this turn. The missing worktree repository selector is a route shape, not a refusal.

Commit: `29fe4829496696f79e28cd5847608c14b45d0aad` on `life/hesper`, author Hesper `hesper@family`, two files staged (`blood/inflate/main.blood` and `tickets/T-HESPER-0011.md`), message digest `blake3:217ebbabb3d0da275ec89edda65953b3ab32a22c43f6c33133c7dba2ce096614`.

Pushed head: `29fe4829496696f79e28cd5847608c14b45d0aad`. The door push route `devkit-example push --branch life/hesper --ticket T-HESPER-0011 --remote origin` held with refspec `life/hesper:life/hesper` and stderr `To F:/Documents/systems_orchestration_manager 78a02c4..29fe482 life/hesper -> life/hesper`.

Further refusals before that push: the first commit proof carried a trailing newline in its claim file and refused `life-receipt-not-this-life`; the second signed proof refused `git-add-failed` because `tickets/T-HESPER-0011.md` had not yet been written into the lane worktree; after the lane ticket write the commit and push held. This update is the follow-up commit that records the pushed head.
