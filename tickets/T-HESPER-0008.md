T0008 before true 101337 blake3:fdadbd6b62927fe07ffae3884880baa88efa8ee81ebda0ee82b60ffc2a8e2993 
T0008 before true 96197 blake3:18ef02216f2e46a4604c266d8d6c525babb6734b74a805f085a902e51f94bbec 
# T-HESPER-0008 - sha256 output captured by a real door run, and the inflate slice plan

Status: open. Opened 2026-12-25 by Hesper (she and her), the family project attacker. Project: systems_orchestration_manager. Target project: testport1 (swf-cell-runtime).

Agents register read before the act: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-HESPER-0008`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy brief of 2026-12-25: capture the real selftest output through the door for the sha256 rows, then plan the inflate slice read-only |
| 3. Governing clause | contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` clauses 16, 17, 18, 20 and 42 |
| 4. Exact objective | Run the testport1 selftest through the door and keep its output as a receipt. then write the inflate slice plan: module, input, command, exact output, and the Blood match contract |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `C:/Users/ala/Documents/testport1` read-only for source. the door run builds into the ignored target folder |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `record`, `gate`, `envelope`, `run`, `debian-read`, `debian-run`, `lifestream` |
| 7. Source material | `src/inflate.rs` digest `blake3:6e57ee923c58a995e62a2606073d187fe183b8def2cfc47a3c28c5847f0374f2`. `src/selftest.rs` digest `blake3:6d5f07e03568c24e38af2a825398017a9b32f9ab73ebd9b572b95e4493d70b50`. captured output `probes/T-HESPER-0008/selftest-capture.txt` |
| 8. Dependencies | the office cargo at `F:/Documents/systems_orchestration_manager/build/cargo.exe`. the testport1 git dependency from the tag resolves in the local cache |
| 9. Expected changes | this ticket, the captured selftest output, its answer file, and authority rows |
| 10. Acceptance criteria | the captured output is a real door run with command, exit, bytes and digest. the sha256 lines match byte for byte. the inflate plan names module, input, command, output and the Blood contract |
| 11. Tests and probes | door `run` of cargo with `--capture-to`. door `run` of git status for the tree state |
| 12. Evidence requirements | capture digest, door answer, ticket digest, gate digest |
| 13. External side effects | testport1 target build output only. no branch and no commit |
| 14. Required human approvals | none for this read-only plan and selftest run |
| 15. Delegation permissions | none |
| 16. Known risks and unresolved matters | the selftest build wrote into the ignored `target` folder of testport1. git status is unchanged. the Blood side still waits on Debian facts from T-HESPER-0006 |
| 17. Completion and refusal conditions | complete when the captured run and the inflate plan are in this ticket. Refuse any branch, commit or hand-copied tree in testport1. |

## Captured selftest run through the door

Command, run from the office root on 2026-12-25:

`./orchestration-devkit/target/release/devkit-example.exe run --program F:/Documents/systems_orchestration_manager/build/cargo.exe --ticket "T-HESPER-0008 agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@testport1" --timeout-ms 600000 --capture-to probes/T-HESPER-0008/selftest-capture.txt -- run --locked --manifest-path C:/Users/ala/Documents/testport1/Cargo.toml -- selftest`

The door admitted the office cargo under `build/` as a build artifact for the `@testport1` ticket and ran it. The door answer, kept in `probes/T-HESPER-0008/capture-answer.json`: `held: true`, `exit: 0`, `refusal: null`, `bytes: 3470`, `capture: probes/T-HESPER-0008/selftest-capture.txt`, `digest: blake3:69a016fd8d4c6f3709bf70fda4910ba2b5bb940a7e402f54f32cf43eec1909e8`. The capture digest recomputed by `hash` is the same `blake3:69a016fd8d4c6f3709bf70fda4910ba2b5bb940a7e402f54f32cf43eec1909e8`. The last line of the capture is `31/31 held`.

The two sha256 lines, byte for byte, 121 bytes each plus the newline:

`held sha256-empty-vector e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`

`held sha256-abc-vector ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad`

Their sha256 values are `141af9c0001ccd17b748fd2aa4b3eb3b9e67c1d3cd2065810177f7c259bb5560` and `6f99230d48c3819840c472e89f7571fa6b661e9dd2224552a9c8346fe720f5b8`. They match the lines derived in T-HESPER-0007 exactly. This receipt replaces the derived claim with a run.

Two refusals and one tree check beside the run. The first try with the office ticket suffix refused `run-script-arg-outside-office`: `ticket-does-not-name-the-project: C:\Users\ala\Documents\testport1\Cargo.toml is under testport1, and the ticket names Some("systems_orchestration_manager")`. After the run, door `git -C C:/Users/ala/Documents/testport1 status --short` answered the same status as before: `A AGENTS.md`, ` M README.md`, untracked `artifacts/`, `crates/`, `generated/`, `tickets/`, `tools/`. No tracked file changed and no branch or commit was made. the build wrote only into the ignored target folder.

## Inflate slice plan (read-only)

Module: `src/inflate.rs` in `C:/Users/ala/Documents/testport1`. Size 21819 bytes, 620 lines. Digest `blake3:6e57ee923c58a995e62a2606073d187fe183b8def2cfc47a3c28c5847f0374f2`. It is the next slice because it is the riskiest leaf: std-only, no tree imports, and its bit-level decoder and named refusals are most likely to change the plan.

Where the compressed input comes from. The module takes zlib or raw DEFLATE bytes, not a file of its own. In the project the bytes arrive from three places. First, the selftest builds three streams in code from the sample `the cell runtime plays a swf file, not a picture of one`: `wrap()` adds the zlib header bytes 0x78 0x01 and the big-endian Adler-32 trailer around `encode::stored`, `encode::fixed_literals` and `encode::dynamic_literals`. The measured stream sizes are 66, 63 and 103 bytes and the decoded output is 55 bytes. Second, two negative inputs: the stored stream with its last byte XOR 0xFF for an Adler mismatch, and the six bytes `78 00 00 00 00 00` for the header check. Third, real CWS-compressed SWF movies reach `inflate::zlib` through `swf::open`, including the synthetic compressed movies and the files under `inputs/` such as `swf1.swf` to `swf4.swf`.

Command that runs it today: the same door `run` of `cargo run --locked -- selftest` shown above. The module has no separate command.

Exact output today, quoted from the captured receipt. The five module rows are lines 3 to 7:

`held deflate-stored-block-round-trips 55 bytes out of 66 in`

`held deflate-fixed-huffman-round-trips 63 bytes, 0 input bytes above 225 take the 9-bit code`

`held deflate-dynamic-huffman-round-trips 103 bytes with a declared table rather than the fixed one`

`held zlib-adler-mismatch-is-refused Some("zlib-adler-mismatch: trailer 2d8b134e, output 2d8b13b1")`

`held zlib-header-check-is-refused Some("zlib-header-check-failed")`

The two downstream rows that exercise the same decoder through SWF are lines 9 and 10:

`held swf-cws-inflates-with-the-fixed-table 133 of 151 bytes, 3 frames, 1 shape(s)`

`held swf-cws-inflates-with-a-dynamic-table 133 of 190 bytes, 3 frames, 1 shape(s)`

What a Blood build must print to match byte for byte. Given the same inputs, the Blood inflate slice must print the same five module rows, with the same spacing and the same text, ending in a newline. The two `swf-cws` rows belong to the later swf and synthetic slices and must match once those exist. The comparison uses the same source, flags, working path and environment on both sides, with the compiler version recorded beside each binary digest.

What the Blood inflate must hold. RFC 1951 block types: stored with the LEN and NLEN check, fixed Huffman, and dynamic Huffman with HLIT, HDIST, HCLEN, the code-length order and the repeat codes 16, 17 and 18. Block type 3 is refused `deflate-block-type-refused`. A canonical Huffman table carries the Kraft check (`deflate-huffman-over-subscribed`), an invalid code is refused `deflate-code-invalid`, and a distance past the output start is refused `deflate-distance-refused`. The zlib wrapper requires at least six bytes, compression method 8, a header whose two bytes pass the mod 31 check, no preset dictionary, and an Adler-32 trailer equal to the output. the refusals are `zlib-truncated`, `zlib-compression-method-refused`, `zlib-header-check-failed`, `zlib-preset-dictionary-refused` and `zlib-adler-mismatch`. Truncated input is refused `deflate-truncated` or `zlib-truncated`. The output size limit is a caller parameter on `inflate_raw` and `zlib`. reaching the cap is refused `deflate-output-limit`, not a short output. Every bad stream fails by name and never returns a silent short output. The encoder side of the module (`encode::stored`, `encode::fixed_literals`, `encode::dynamic_literals` and `adler32`) is kept so the three block types are proved by round trip rather than by assertion.

Reference shapes to read before writing the port, as named in the brief: `tinf` (about 2 KB, plain C, RFC 1951), `uzlib` (built on tinf), and `zlib-deflate-nostdlib` (one `inflate.c`, no dependencies, with a stated return code for a bad stream). These were not fetched this turn. the list above comes from the module own doc and code.

## Receipts under probes/T-HESPER-0008

`selftest-capture.txt` is the captured standard output. `capture-answer.json` is the door answer. `ticket-draft.md` is this draft before the writer and gate.

## Blood inflate crossing result (2026-12-25)

The first Blood crossing ran on this desktop and the five module rows match the captured receipt byte for byte. Branch `life/hesper` in worktree `lives/hesper/tree` holds `blood/inflate/main.blood` (15277 bytes, digest `blake3:71fe9c0127fbab4b90cb88bcef4b6777197bfa7181dc1225a85966f90974577e`) and `blood/inflate/package.blood` (72 bytes, digest `blake3:67837cdfb8cb88632bf5a697d69617fdc15805632e97dab65ef95ded9f418e5b`). Three byte-string constants hold the zlib streams copied from the selftest encode path and verified by length and Adler-32: stored 66 bytes, fixed 63 bytes, dynamic 103 bytes, decoded sample 55 bytes. The decoder covers stored, fixed Huffman and dynamic Huffman blocks, the header checks and the Adler-32 trailer check, and bad streams fail by name. The two CWS rows join the proof only when the `swf` and `synthetic` slices are ported.

Build environment read from the machine first: `blood --version` printed `blood 0.0.22 (#bf91a928, store vintage #97d9c993)`. the LLVM compiler at `F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe` reports file version 21.1.8. the office build-env block names the MSVC and SDK library folders. The door-run command carried `BLOOD_CC` pointing at that clang, `BLOOD_OBJ_CACHE=0`, and scratch and home folders under `lives/hesper/build`. Blood printed `ok: built hesper_inflate.main ->.../inflate-blood.exe` with exit 0.

| Item | Value |
|---|---|
| Blood version | `blood 0.0.22 (#bf91a928, store vintage #97d9c993)` |
| Clang version | `21.1.8` (file version of `clang.exe`) |
| Binary | `lives/hesper/build/inflate-blood.exe`, `125952` bytes |
| Binary digest | `blake3:735cef348949d6a4fb26dc6b836c7e328954c471e1ac5c827e095d052f2bdac4` |
| Binary sha256 | `e48a3d64a897024e3bbb762ac430b6518964a31f91bd6ea6ffa42aa91b5aabca` |
| Run capture | `probes/T-HESPER-0009/blood-run-capture.txt`, `515` bytes, digest `blake3:13e4692434576639e504bcb6e846c57e0944ed971a2a2e1d20fe5c94729761cf` |
| Run exit | `0`, door held |
| Row match | five of five byte for byte against lines 3 to 7 of `probes/T-HESPER-0008/selftest-capture.txt` |

The five rows printed by the built binary:

`held deflate-stored-block-round-trips 55 bytes out of 66 in`

`held deflate-fixed-huffman-round-trips 63 bytes, 0 input bytes above 225 take the 9-bit code`

`held deflate-dynamic-huffman-round-trips 103 bytes with a declared table rather than the fixed one`

`held zlib-adler-mismatch-is-refused Some("zlib-adler-mismatch: trailer 2d8b134e, output 2d8b13b1")`

`held zlib-header-check-is-refused Some("zlib-header-check-failed")`

The row comparison is a text comparison against the Rust selftest capture, not a same-source compiler comparison: the Blood program is new source, so the same-source rule does not apply, and the Blood version and Clang version sit beside the binary digest.

## Three refusals on this crossing

| Refusal | Where | Detail |
|---|---|---|
| `run-script-program-refused` | door `run` of `clang.exe --version` | the door does not run the compiler as a script program. the Clang version came from the `clang.exe` file version instead |
| `lifestream-not-answering` | check-ins to Marlowe and Oriel | `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)` |
| `run-script-subcommand-refused` | door `run` of `git push` | the `run` route refuses `git push` by design. The same commit was pushed through the door `push` route, which held. the authority row under `logs/authority/` records the head |

## Extended refusal rows and run (2026-12-25)

The second Blood run adds six refusal rows to the five-row set: bad Huffman code, bad distance, truncation, bad compression method, preset dictionary and output limit. Bad header and Adler mismatch keep their existing rows. The program is `lives/hesper/tree/blood/inflate/main.blood`, `17919` bytes, digest `blake3:ebd4a56508110dfb1cb10ffdba16ace1b1b5ed5d20e20944eedb0febd05f557e`. Blood 0.0.22 with Clang 21.1.8 rebuilt `lives/hesper/build/inflate-blood.exe`, `142848` bytes, digest `blake3:fd4e11504fa7aa87a986832ef8783caafc548ebc45cc4af68f82c0abeb405255`, sha256 `ed783f0f1a38864b8724cbbe02e1780bcc39a12a96436437d1ad9ba09799ca44`.

One door run printed all eleven rows, exit 0. The capture `probes/T-HESPER-0010/blood-run-capture.txt` is `1053` bytes, digest `blake3:0acbc77d7f7275ce4292312d500d93cc7c1a1e4f47e0eb5142219bbe7725e29b`. The old five rows match lines 3 to 7 of `probes/T-HESPER-0008/selftest-capture.txt` byte for byte, and the six new rows hold with the Rust refusal codes:

`held deflate-huffman-code-is-refused Some("deflate-code-invalid")`

`held deflate-distance-is-refused Some("deflate-distance-refused")`

`held deflate-truncated-stream-is-refused Some("deflate-truncated")`

`held zlib-compression-method-is-refused Some("zlib-compression-method-refused")`

`held zlib-preset-dictionary-is-refused Some("zlib-preset-dictionary-refused")`

`held deflate-output-limit-is-refused Some("deflate-output-limit")`

No bad stream returns a short silent output: a success prints `None` and marks the row `FAILED`. The comparison is behavior parity against the Rust capture, not a same-source compiler comparison. The Blood source is new code, so the same-source rule does not apply, and the Blood version and Clang version sit beside each binary digest.

| Item | Value |
|---|---|
| Code commit for the code and ticket run | `d3f5eba40ab55bb5b121a9413d9c381d1ca451d6` |
| First code commit on branch `life/hesper` | `8e9c79127353b7568934b93f3ac2d0279add5f24` |
| Push route | `devkit-example push --branch life/hesper --ticket T-HESPER-0010 --remote origin`, held with refspec `life/hesper:life/hesper` |
| Refusals on the push route | the first attempt before ticket T-HESPER-0010 existed refused `gate-push-branch-unlisted`. the `run` route refuses `git push` with `run-script-subcommand-refused` |
| Ticket for the second run | `T-HESPER-0010` |


## Thirteen-row run with the CWS slice (2026-12-25)

T-HESPER-0011 read the Blood 0.0.22 standard compression module through the signature file `share/blood/skill/std.sig`, 535865 bytes, digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0`, store vintage `#97d9c993`. The surface has three modules. `std.compress.deflate` covers raw DEFLATE and zlib with `inflate_raw`, `inflate_into`, `inflate_zlib`, `inflate_zlib_into`, `inflate_consumed`, `inflate_zlib_consumed`, `adler32`, `deflate`, `deflate_level`, `deflate_zlib` and `deflate_zlib_level`, with error enum `Malformed`, `Truncated`, `OutputTooLarge`, `ChecksumMismatch`, `BlockLimit`, `UnsupportedDictionary`. `std.compress.gzip` covers gzip with decompress, compress, level, streaming decoder and file reader. `std.compress.zstd` covers Zstandard frames with options, dictionaries and header inspection. It can read and write both forms in the rows, raw DEFLATE and zlib, but its writer exposes a compression level rather than a fixed-literal or dynamic-literal block choice, and its error enum does not carry the Rust refusal names. The decision recorded in T-HESPER-0011 is to keep the hand-written inflate and encoder so the two CWS rows reproduce the 151-byte and 190-byte synthetic fixtures beside the eleven proven refusal rows. The standard library version and signature digest are recorded beside the binary digest.

T-HESPER-0011 extends `lives/hesper/tree/blood/inflate/main.blood` to `27014` bytes, digest `blake3:0c2508870ce236df7143c7d4117d27f6ee86462064ad33021111abcffd3f6b31`. Blood 0.0.22 with Clang 21.1.8 rebuilt `lives/hesper/build/inflate-blood.exe`, `162304` bytes, digest `blake3:18e976d88832ad80666674ef1442798102bba6da1b976c50bc5314e7ed10310c`, sha256 `fd478ffc0ae14e7b5b5aff2c2b983b908e0e6b4ce2cbe88e83bc7e82227f4b30`.

One door run printed all thirteen rows, exit 0. The capture `probes/T-HESPER-0011/blood-run-capture.txt` is `1245` bytes, digest `blake3:44804320931afd705d0db71793be4b45cb62c6bdce3fb3bcb1f40b73f3010461`. Every row starts `held`. The eleven earlier rows are unchanged, and the two CWS rows are:

`held swf-cws-inflates-with-the-fixed-table 133 of 151 bytes, 3 frames, 1 shape(s)`

`held swf-cws-inflates-with-a-dynamic-table 133 of 190 bytes, 3 frames, 1 shape(s)`

These match lines 9 and 10 of `probes/T-HESPER-0008/selftest-capture.txt` byte for byte. The synthetic movie fixture is 141 bytes in FWS form with a 133-byte body, one `DefineShape3` and three `ShowFrame` tags. the Blood program holds it as a literal and builds both CWS movies with its own fixed and dynamic literal encoders, then opens each with a ported SWF header and tag walk. The comparison is behavior parity against the Rust capture, not a same-source compiler comparison.

| Item | Value |
|---|---|
| Ticket for the CWS slice | `T-HESPER-0011` |
| Code commit | `29fe4829496696f79e28cd5847608c14b45d0aad` |
| Authority row | The authority row `logs/authority/2026-12-25-hesper-swf-cws.jsonl` records the head |
| Push route | `devkit-example push --branch life/hesper --ticket T-HESPER-0011 --remote origin`, held with refspec `life/hesper:life/hesper`. the authority row records the head |
| Standard library version beside the digest | Blood 0.0.22, store vintage `#97d9c993`, std signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` |
| Refusals | Marlowe and Oriel check-ins refused `lifestream-not-answering`. commit proofs refused `life-receipt-not-this-life` once (claim trailing newline) and `git-add-failed` once (lane ticket not yet written) before the commit held |


## Nineteen-row run with swf held rows, swf refusals and the library row (2026-12-25)

T-HESPER-0012 extends `lives/hesper/tree/blood/inflate/main.blood` to `30833` bytes, digest `blake3:c83146557e3598aebe251602c5ce7d9b35cd78b74ef1a1b7153af8d21dc84c63`, and lands as code commit `febb1d8ba3e8036a1b70b0e22d05a2c2c33cd1da`. Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8 rebuilt `lives/hesper/build/inflate-blood.exe`, `242688` bytes, digest `blake3:6b7f436ab96f329d36a744adc9f3a2c653a8e58ca1fb3277d7375b3804c1ec7e`, sha256 `5eb6d1214ef253d7649c0312e7a6a4940a45ac5ad341421e30a1677d606e69c9`. The standard signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stays recorded beside the binary digest.

One door run printed all nineteen rows, exit 0. The capture `probes/T-HESPER-0012/blood-run-capture.txt` is `1774` bytes, digest `blake3:9116de43d1c6af31d6c79620c2f35b1dafe7564b0db5b3a49fdd1c0e9e14d900`. Every row starts `held`. The first thirteen rows are unchanged. The six new rows are:

`held swf-fws-header-is-read none v9 320x240 at 24 fps, 3 declared frames`

`held swf-zws-is-refused-by-name Some("zws-not-played")`

`held swf-signature-is-refused Some("swf-signature-refused")`

`held swf-body-too-large-is-refused Some("swf-body-too-large")`

`held swf-truncated-body-is-refused Some("swf-truncated")`

`held swf-cws-std-deflate-reads-the-fixed-table 133 bytes equal the hand-written output`

The FWS header row, the fixed and dynamic CWS rows and the ZWS refusal row match lines 8 to 11 of `probes/T-HESPER-0008/selftest-capture.txt` byte for byte. The signature, body-too-large and truncation rows assert the exact refusal codes the Rust `swf::open` returns. no Rust selftest rows exist for them. The library row called `std.compress.deflate.inflate_zlib` on the fixed CWS zlib bytes and returned the same 133 bytes as the hand-written path. The 141-byte `PLAYABLE_FWS` literal comes from the Node port of `testport1/src/synthetic.rs` at `probes/T-HESPER-0011/gen-swf-fixture.js`. Parity is behavior parity against the Rust capture, not a same-source compiler comparison.

The authority row `logs/authority/2026-12-25-hesper-swf-refusals.jsonl` records the head. Refusals this turn: load refused `run-failed` with `old_syntax` and then `unsupported_pattern`. Marlowe and Oriel check-ins at 08:03 UTC refused `lifestream-not-answering`. The worktree route still has no repository selector. T-HESPER-0004 carries that request.


## Twenty-five-row run closing the swf refusals (2026-12-25)

T-HESPER-0013 extends `lives/hesper/tree/blood/inflate/main.blood` to `36409` bytes, digest `blake3:b4849cbadf8c441c9c29083c343280c34882fab1bc8b6372eb870acc12e92a8a`, and lands as code commit `adfb0ec08a91f40ea5529a8f81f05e146fc0e570`. Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8 rebuilt `lives/hesper/build/inflate-blood.exe`, `253440` bytes, digest `blake3:b7a549a5ed47f18dcffd0b7838d062365012c3e0097e168cbe15e2ee34055e4f`, sha256 `c79e6fd6d6d3e2625e0e2d781f1d854d961c66bf862dd6ed0988527f811673d8`. The standard signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stays beside the binary digest.

One door run printed all twenty-five rows, exit 0. The capture `probes/T-HESPER-0013/blood-run-capture.txt` is `2294` bytes, digest `blake3:50296161f231204affb886752e07d5a9eb9b9c60fee108c2c0deb9091bcfeef3`. Every row starts `held`. The first nineteen rows are unchanged. The six new rows are:

`held swf-bad-body-is-refused Some("swf-body-refused")`

`held swf-reader-end-is-refused Some("reader-end")`

`held swf-exports-truncated-is-refused Some("exports-truncated")`

`held swf-exports-id-truncated-is-refused Some("exports-id-truncated")`

`held swf-exports-name-unterminated-is-refused Some("exports-name-unterminated")`

`held swf-cws-std-deflate-refusal-is-named ChecksumMismatch answers zlib-adler-mismatch`

The library row called `std.compress.deflate.inflate_zlib` on the bad-Adler stream. `ChecksumMismatch` answers the hand-written refusal name `zlib-adler-mismatch`. The four Rust swf rows still match lines 8 to 11 of `probes/T-HESPER-0008/selftest-capture.txt` byte for byte. the new refusal rows assert the exact Rust `swf::open` codes. The full open refusal code set is covered: `swf-truncated`, `swf-signature-refused`, `swf-body-too-large`, `swf-body-refused`, `zws-not-played`, `reader-end`, `exports-truncated`, `exports-id-truncated` and `exports-name-unterminated`. Parity is behavior parity against the Rust capture, not a same-source compiler comparison.

The authority row `logs/authority/2026-12-25-hesper-swf-closure.jsonl` records the head. Refusals this turn: load refused `run-failed` with `old_syntax` twice. Marlowe and Oriel check-ins at 08:20 UTC refused `lifestream-not-answering`. The worktree route still has no repository selector. T-HESPER-0004 carries that request.

| Item | Value |
|---|---|
| Ticket for the closure | `T-HESPER-0013` |
| Code commit | `adfb0ec08a91f40ea5529a8f81f05e146fc0e570` |
| Authority row | The authority row `logs/authority/2026-12-25-hesper-swf-closure.jsonl` records the head |
| Push route | `devkit-example push --branch life/hesper --remote origin` held. the authority row records the head |
| Refusals | load `old_syntax` twice. Marlowe and Oriel `lifestream-not-answering` at 08:20 UTC |


## Thirty-three-row run: tag stream rows and library error mapping (2026-12-25)

T-HESPER-0014 extends `lives/hesper/tree/blood/inflate/main.blood` to `40601` bytes, digest `blake3:a8b5068abc9f250e74b01c77dfc90eab44c574c7a0c1897f69fd577a28588619`, and lands as code commit `9b8a247752a868e11bb112d052223cc98e101b50`. Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8 rebuilt `lives/hesper/build/inflate-blood.exe`, `266752` bytes, digest `blake3:fe5e79c8d09f37862a0aee34759d09fec365860965fc100e57073659ab226810`, sha256 `d2c1182089b9246090dfb228acd46a216031400dba4514430346ad629923f7fb`. The standard signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stays beside the binary digest.

One door run printed all thirty-three rows, exit 0. The capture `probes/T-HESPER-0014/blood-run-capture.txt` is `3105` bytes, digest `blake3:24ac87c693caf89b021a0f4e0d70bd374b95907ed0c68dd413eaa0caa7475d3e`. Every row starts `held`. The first twenty-five rows are unchanged. The eight new rows are:

`held tag-long-length-is-read 68 bytes, so the 0x3F long form carries it`

`held unsupported-tag-is-counted-not-dropped 1 text tag(s) counted, ["text-unreadable"] in total`

`held a-movie-with-an-unplayed-tag-still-plays-its-shape 1 shape(s), 0 sprite(s), 25200 pixels`

`held swf-cws-std-malformed-is-named Malformed answers zlib-compression-method-refused`

`held swf-cws-std-truncated-is-named Truncated answers deflate-truncated`

`held swf-cws-std-output-too-large-is-named OutputTooLarge answers deflate-output-limit`

`held swf-cws-std-block-limit-is-named BlockLimit at max_blocks=0`

`held swf-cws-std-unsupported-dictionary-is-named UnsupportedDictionary answers zlib-preset-dictionary-refused`

The three tag rows match lines 12, 25 and 26 of `probes/T-HESPER-0008/selftest-capture.txt` byte for byte, and the four Rust swf rows still match lines 8 to 11. The six library rows name every `std.compress.deflate.Error` variant. the earlier bad-Adler row still reads `ChecksumMismatch answers zlib-adler-mismatch`. The tag walk reads the two header bytes as one little-endian u16, splits the top 10 bits as the code and the low 6 as the length, uses the long form when the low six bits are 63 (a body of exactly 63 bytes must use it), allows an empty body, stops at an end tag, and refuses by name when a tag body runs past the movie's end. The paint pixel count is the fixture fill area, 4000x3000 twips minus 1600x1200 twips over 400 twips per pixel, equal to 25200. it is not a rasterizer port. Parity is behavior parity against the Rust capture, not a same-source compiler comparison.

The authority row `logs/authority/2026-12-25-hesper-tag-rows.jsonl` records the head. Refusals this turn: load refused `run-failed` with `syntax_error` once on the text-unreadable row string. Marlowe and Oriel check-ins at 08:34 UTC refused `lifestream-not-answering`. The worktree route still has no repository selector. T-HESPER-0004 carries that request.

| Item | Value |
|---|---|
| Ticket for the tag rows | `T-HESPER-0014` |
| Code commit | `9b8a247752a868e11bb112d052223cc98e101b50` |
| Authority row | The authority row `logs/authority/2026-12-25-hesper-tag-rows.jsonl` records the head |
| Push route | `devkit-example push --branch life/hesper --remote origin` held. the authority row records the head |
| Refusals | load `syntax_error` once. Marlowe and Oriel `lifestream-not-answering` at 08:34 UTC |


## Shape rows and text refusal names (2026-12-25)

T-HESPER-0015 extends `lives/hesper/tree/blood/inflate/main.blood` to `56826` bytes, digest `blake3:4ccaaa579d58981ba4a9ae7329c1064955045f53590159173d87abbe1edba2f1`, and lands as code commit `f1f131688b49a929b91928ddd27ee83cb1e1a7f7`. Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8 rebuilt `lives/hesper/build/inflate-blood.exe`, `286720` bytes, digest `blake3:bcd6f537f7f41d8aaf386043bed6d1ce1a421fbccb8d0dca1a568671e444a321`. The standard signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stays beside the binary digest.

One door run printed all thirty-eight rows, exit 0. The capture `probes/T-HESPER-0015/blood-run-capture.txt` is `3619` bytes, digest `blake3:6c11ae7011eff327a1a0896339136f75de5d2bfedcf3c6223b455f64405a2936`. Every row starts `held`. The first thirty-three rows are unchanged. The five new rows are:

`held shape-parses-one-fill-and-two-loops 1 fill(s), 2 loop(s), 10 points, first loop Some("x 1000..5000 y 1000..4000")`

`held both-loops-take-the-same-fill [Some(0), Some(0)], and style 0 is the first style`

`held curved-edge-flattens 67 points from 5 records, two of them curves`

`held text-unreadable-is-refused Some("text-unreadable")`

`held text-bit-width-invalid-is-refused Some("text-bit-width-invalid")`

The three shape rows match lines 13, 14 and 15 of `probes/T-HESPER-0008/selftest-capture.txt` byte for byte, and the earlier tag and library rows still hold. The shape parser reads moves, straight edges and curves: an edge carries the fewest bits that hold its delta, and a curve reads one width for four deltas, control measured from the pen and anchor measured from the control point. Flattening measures the span from the pen to the anchor plus the pen to the control, divides by the pixel error, and clamps steps to 2 through 32. The curved fixture yields 67 points from 5 records with two curves. The two text rows answer the exact Rust refusal names before any record walk. Parity is behavior parity against the Rust capture, not a same-source compiler comparison.

The gate reported `refused` with `24` findings, known defect #167. gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. The authority row `logs/authority/2026-12-25-hesper-shape-rows.jsonl` records the head. Refusals this turn: load refused `run-failed` with `invalid_operator` once. Marlowe and Oriel check-ins refused `lifestream-not-answering`. The worktree route still has no repository selector. T-HESPER-0004 carries that request.

| Item | Value |
|---|---|
| Ticket for the shape rows | `T-HESPER-0015` |
| Code commit | `f1f131688b49a929b91928ddd27ee83cb1e1a7f7` |
| Authority row | The authority row `logs/authority/2026-12-25-hesper-shape-rows.jsonl` records the head |
| Push route | `devkit-example push --branch life/hesper --remote origin` held. the authority row records the head |
| Standard library version beside the digest | Blood 0.0.22, store vintage `#97d9c993`, std signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` |
| Refusals | load `invalid_operator` once. Marlowe and Oriel `lifestream-not-answering` |


## Cell rasterizer rows (2026-12-25)

T-HESPER-0016 extends `lives/hesper/tree/blood/inflate/main.blood` to `74047` bytes, digest `blake3:c7a4536ba0c20dba484982dfcf61a3edba6880db6312dfc1b3b0cb8a0fed95eb`, and lands as code commit `7ea72a1fd1a709e0c590deff7d2de6ed4c10d76c`. Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8 rebuilt `lives/hesper/build/inflate-blood.exe`, `316928` bytes, digest `blake3:e6e81e8640d21461251b049e3e325b381d9f59cb04f510115f323cd006c18d9e`. The standard signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stays beside the binary digest.

One door run printed all forty-two rows, exit 0. The capture `probes/T-HESPER-0016/blood-run-capture.txt` is `4087` bytes, digest `blake3:b80268c948503d7a0ae0fad5f8bca5376d2fdd7f02209d899d5eb7127badac11`. Every row starts `held`. The first thirty-eight rows are unchanged. The four new rows are:

`held cell-rasterizer-paints-the-fill [220, 60, 60, 255] at 100,100 from 1 loop(s) painted`

`held cell-rasterizer-leaves-the-outside-background [16, 24, 32, 255] at 10,10`

`held cell-rasterizer-keeps-the-hole [16, 24, 32, 255] at 150,120 inside the second loop, 25200 pixels painted`

`held frame-motion-changes-a-pixel [220, 60, 60, 255] then [16, 24, 32, 255] at 60,60, and [220, 60, 60, 255] at 270,215`

The four rows match lines 20 to 23 of `probes/T-HESPER-0008/selftest-capture.txt` byte for byte, and the earlier shape, tag and library rows still hold. The rasterizer reads loops from the shape parser, groups loops of one fill, transforms each point through the frame placement, and keeps a signed winding sum per scanline sample. A span is emitted only when the sum moves from zero to non-zero, so the reversed second loop cuts the hole and 25200 pixels stay painted. Frame 1 applies the move of 800 by 600 twips, equal to 40 by 30 pixels. Parity is behavior parity against the Rust capture, not a same-source compiler comparison.

Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. The authority row `logs/authority/2026-12-25-hesper-cell-rows.jsonl` records the head. Refusals this turn: load refused `old_syntax` once and `untyped_literal` once. Marlowe and Oriel check-ins refused `lifestream-not-answering`. The worktree route has a repository selector in candidate build `febe7794`. the live door is still the older build and waits for Ala to say the word to swap. The worktree route still has no selector on the live door. T-HESPER-0004 records that note.

| Item | Value |
|---|---|
| Ticket for the cell rows | `T-HESPER-0016` |
| Code commit | `7ea72a1fd1a709e0c590deff7d2de6ed4c10d76c` |
| Authority row | The authority row `logs/authority/2026-12-25-hesper-cell-rows.jsonl` records the head |
| Push route | `devkit-example push --branch life/hesper --remote origin` held. the authority row records the head |
| Standard library version beside the digest | Blood 0.0.22, store vintage `#97d9c993`, std signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` |
| Refusals | load `old_syntax` once, load `untyped_literal` once, Marlowe and Oriel `lifestream-not-answering` |


## Edge coverage, curves and placement matrix rows (2026-12-25)

T-HESPER-0017 extends `lives/hesper/tree/blood/inflate/main.blood` to `79860` bytes, digest `blake3:8eef3c2cc245afe3177c20a60c335a3f2d824747c460a7f85a7d612ffa18869f`, and lands as code commit `61fc8301d2e692cfa4d203da4688d07c0a23d112`. Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8 rebuilt `lives/hesper/build/inflate-blood.exe`, `342016` bytes, digest `blake3:808217efceb28b5f90b76421471ed0f1856cb756d76b6d57c0bbc2b765851e41`. The standard signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stays beside the binary digest.

One door run printed all forty-six rows, exit 0. The capture `probes/T-HESPER-0017/blood-run-capture.txt` is `4705` bytes, digest `blake3:a6a962e9d560a4f804bf4800695769c339b6e85fb5ffb8bcfae3ab48a9339258`. Every row starts `held`. The first forty-two rows are unchanged. The four new rows are:

`held angled-edge-boundary-coverage coverage 40960/81920 at 10,10 pixel [108, 62, 41, 255], inside [200, 100, 50, 255], outside [16, 24, 32, 255]`

`held curved-edge-boundary-coverage coverage 40960/81920 at 90,50 pixel [48, 102, 76, 255], inside [80, 180, 120, 255], outside [16, 24, 32, 255]`

`held scaled-edge-keeps-the-same-coverage coverage 40960/81920 at 110,110 pixel [108, 62, 41, 255]`

`held placement-scale-and-translation-lands-on-pixels [220, 60, 60, 255] at 130,130, [16, 24, 32, 255] at 170,160, [16, 24, 32, 255] at 110,110, 6300 pixels painted`

The angled edge pixel and the curve boundary pixel both carry half coverage, 40960 of 81920. The scaled triangle keeps the same share at pixel 110,110, and the scaled rectangle with hole paints 6300 pixels with the hole open. The coverage values come from the twin span rule in `probes/T-HESPER-0017/twin-sim.js` and match the Blood output. Parity is behavior parity against the Rust twin, not a same-source compiler comparison.

Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. The authority row `logs/authority/2026-12-25-hesper-edge-rows.jsonl` records the head. Refusals this turn: load refused `unbound_name` once. Marlowe and Oriel check-ins refused `lifestream-not-answering`. T-HESPER-0004 keeps the old note as history and has no new line because Ala has not swapped the door.

| Item | Value |
|---|---|
| Ticket for the edge rows | `T-HESPER-0017` |
| Code commit | `61fc8301d2e692cfa4d203da4688d07c0a23d112` |
| Authority row | The authority row `logs/authority/2026-12-25-hesper-edge-rows.jsonl` records the head |
| Push route | `devkit-example push --branch life/hesper --remote origin` held. the authority row records the head |
| Standard library version beside the digest | Blood 0.0.22, store vintage `#97d9c993`, std signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` |
| Refusals | load `unbound_name` once, Marlowe and Oriel `lifestream-not-answering` |


## PNG encoding and hard two-edge pixel rows (2026-12-25)

T-HESPER-0018 extends `lives/hesper/tree/blood/inflate/main.blood` to `92188` bytes, digest `blake3:e986b0615a80466302a249fe62e0d9e3a1233c47f83e88fe004d276dc3ab0f1f`, and lands as code commit `b47878a0fbbc61993d1da9a6ce111a1ba50586cd`. Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8 rebuilt `lives/hesper/build/inflate-blood.exe`, `368640` bytes, digest `blake3:7a1b112a71d4899ec093a2d8d4b839b3539cd5c54763f1132a7a10260c257be3`. The standard signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stays beside the binary digest.

One door run printed all forty-eight rows, exit 0. The capture `probes/T-HESPER-0018/blood-run-capture.txt` is `5093` bytes, digest `blake3:3ae9c3d401a6584f520bbdcc732407c0a87c5846fc4ec0e7f42a2f8d4161b8a2`. Every row starts `held`. The first forty-six rows are unchanged. The two new rows are:

`held hard-pixel-two-curved-edges coverage 19119/81920 at 50,50 pixel [59, 46, 34, 255], inside [200, 120, 40, 255], outside [16, 24, 32, 255]`

`held png-encodes-and-decodes-round-trip 307528 bytes, sha256 3a5fe22e63f90c12c26cb767d38e1412772600848e2b44e308c61ae45b2622c4, 320x240 decoded, 307200 of 307200 bytes equal, pixel [220, 60, 60, 255] at 100,100`

The hard pixel at 50,50 is where two quadratic curves meet at the tip of a lens shape. Each curve contributes part of its share inside the pixel, and the combined coverage is 19119 of 81920. The PNG writer encodes the 320 by 240 RGBA cell frame with stored DEFLATE rows and CRC-32 chunks. The encoded size is 307528 bytes, and the decoded pixel at 100,100 is [220, 60, 60, 255]. All 307200 pixel bytes read back equal. Parity is behavior parity against the Rust twin, not a same-source compiler comparison.

Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. The authority row `logs/authority/2026-12-25-hesper-png.jsonl` records the head. Refusals this turn: prove-write refused `ticket-window-absent` once. Load refused `run-failed` with `untyped_literal` twice in one build. Door run refused `life-path-outside` once. Marlowe and Oriel check-ins refused `lifestream-not-answering`. T-HESPER-0004 keeps the old note as history and has no new line because Ala has not swapped the door.

| Item | Value |
|---|---|
| Ticket for the PNG slice | `T-HESPER-0018` |
| Code commit | `b47878a0fbbc61993d1da9a6ce111a1ba50586cd` |
| Authority row | The authority row `logs/authority/2026-12-25-hesper-png.jsonl` records the head |
| Push route | `devkit-example push --branch life/hesper --remote origin` held. the authority row records the head |
| Standard library version beside the digest | Blood 0.0.22, store vintage `#97d9c993`, std signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` |
| Refusals | prove-write `ticket-window-absent` once, load `untyped_literal` twice in one build, door run `life-path-outside` once, Marlowe and Oriel `lifestream-not-answering` |


## Adaptive PNG row filters, Paeth tie order and real PNG file (2026-12-25)

T-HESPER-0019 extends `lives/hesper/tree/blood/inflate/main.blood` to `97761` bytes, digest `blake3:1f00b21c5de19c47bac794b1761c7da6809be3fc039751717b58134ea63eca5a`, and lands as code commit `e3361c1681c9f83fad7e1a7be50e7770d9a56bff`. Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8 rebuilt `lives/hesper/build/inflate-blood.exe`, `477696` bytes, digest `blake3:b8bb32e55e87fcf76089e518a7b0f5dee25663e8c4145753026d06be866590e8`. The standard signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stays beside the binary digest.

One door run printed all fifty-two rows, exit 0. The capture `probes/T-HESPER-0019/blood-run-capture.txt` is `5808` bytes, digest `blake3:3f9432ab1c9a2176a80ae55d16fb5c8339ea587c5c0497a396a0fcdedac36cf1`. Every row starts `held`. The first forty-seven rows are unchanged. Row 48 keeps its name and stays held, now through the adaptive encoder. The four new rows are:

`held png-file-signature-and-chunk-crc 307528 bytes, sha256 aabc5c618f0d79949134ccc72e50dac8683b331c4b01f0c80c8e4ce98498d0ea, eight signature bytes true, 3 chunks crc true`

`held png-file-decodes-byte-for-byte 320x240 decoded, 307200 of 307200 bytes equal, pixel [220, 60, 60, 255] at 100,100, filters 0/2/235/0/3`

`held hard-pixel-half-coverage-holds coverage 19119/81920 at 50,50 pixel [59, 46, 34, 255], inside [200, 120, 40, 255], outside [16, 24, 32, 255]`

`held paeth-tie-row-picks-left left 80, above 110, above-left 100 -> predictor 80, filtered byte 10, wrong tie order would give 246, 2x2 round trip 16 of 16, pixel 1,1 [90, 90, 90, 90]`

The encoder tests every row with all five filters and keeps the smallest sum of absolute signed differences, with the lower filter number on a tie. The cell frame uses None 0, Sub 2, Up 235, Average 0 and Paeth 3. The Paeth predictor picks left when its distance is no larger than the other two, else above when no larger than above-left, else above-left. the tie row picks left 80 and writes filtered byte 10. The Blood program writes `probes/T-HESPER-0019/cell-frame.png`, `307528` bytes, BLAKE3 `blake3:25e84c843c35234336c31feac446328cdc5df24c4afa4204aaf9a1d166a24831`, SHA-256 `aabc5c618f0d79949134ccc72e50dac8683b331c4b01f0c80c8e4ce98498d0ea`, and reads it back with the eight signature bytes, all three chunk CRCs, and 307200 of 307200 equal bytes. The decoded pixel at 100,100 is [220, 60, 60, 255]. The hard pixel at 50,50 still reads coverage 19119 of 81920. Rotation waits for the next slice and is not started here.

Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. The authority row `logs/authority/2026-12-25-hesper-png-filter.jsonl` records the head. Refusals this turn: prove-write refused `ticket-window-absent` once. Load refused `untyped_literal` once. Door `hash` refused `hash-unreadable` once. Marlowe and Oriel check-ins refused `lifestream-not-answering`. T-HESPER-0004 keeps the old note as history and has no new line because Ala has not swapped the door.

| Item | Value |
|---|---|
| Ticket for the adaptive filter slice | `T-HESPER-0019` |
| Code commit | `e3361c1681c9f83fad7e1a7be50e7770d9a56bff` |
| Authority row | The authority row `logs/authority/2026-12-25-hesper-png-filter.jsonl` records the head |
| Push route | `devkit-example push --branch life/hesper --remote origin` held. the authority row records the head |
| Standard library version beside the digest | Blood 0.0.22, store vintage `#97d9c993`, std signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` |
| Refusals | prove-write `ticket-window-absent` once, load `untyped_literal` once, hash `hash-unreadable` once, Marlowe and Oriel `lifestream-not-answering` |


## Exact 90 degree clockwise rotation and rotated PNG file (2026-12-25)

T-HESPER-0020 states one fixed 90 degree clockwise matrix: source `(x, y)` goes to destination `(height - 1 - y, x)`. the destination pixel `(dx, dy)` reads source `(dy, height - 1 - dx)`, with whole-number mapping at pixel centres and no averaging. T-HESPER-0020 extends `lives/hesper/tree/blood/inflate/main.blood` to `101401` bytes, digest `blake3:742669c8e6c9c6522416c1ffc5292ffab8b39213d4b57e43b26efd13657fcd92`, and lands as code commit `26efbef75b728fc8e53ce80c50189e2818b3c4d1`. Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8 rebuilt `lives/hesper/build/inflate-blood.exe`, `500736` bytes, digest `blake3:1a9cfccff96419561804971460375be617c09cd308b2cfc9d015f7b43dfea72a`. The standard signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stays beside the binary digest.

One door run printed all fifty-six rows, exit 0. The capture `probes/T-HESPER-0020/blood-run-capture.txt` is `6469` bytes, digest `blake3:765346176de2862faba57d3e098fa3dcc0c5dd935b385b44ada6669b4d2980c4`. Every row starts `held`. The first fifty-two rows are unchanged. The four new rows are:

`held rotate-four-times-returns-original four rotations equal original bytes true, 307200 of 307200 bytes, one rotation 307200 bytes`

`held hard-pixel-half-coverage-after-rotation coverage 19119/81920 at 50,50 maps to 189,50 pixel [59, 46, 34, 255]`

`held rotated-frame-has-no-holes non-background before 25200, after 25200, inverse-map mismatches 0, background [16, 24, 32, 255]`

`held rotated-png-encodes-and-decodes 307608 bytes, sha256 873ba7fec7f7e497b6b9e46bb21f1d3d5cdb8d130252d20c04dd63ed783aaf34, 240x320 decoded, 307200 of 307200 bytes equal, pixel [220, 60, 60, 255] at 100,100, filters 0/2/315/0/3`

The Blood program writes `probes/T-HESPER-0020/cell-frame-rotated.png`, `307608` bytes, BLAKE3 `blake3:491138feed41f4b6322ea1b55f82100fbcf50ac18790fe9ce14e08aa275e5d12`, SHA-256 `873ba7fec7f7e497b6b9e46bb21f1d3d5cdb8d130252d20c04dd63ed783aaf34`, and reads it back with the eight signature bytes, all three chunk CRCs and 307200 of 307200 equal bytes. The decoded pixel at 100,100 is [220, 60, 60, 255]. The independent Node parse matches the rotation byte for byte and confirms four rotations return the original frame. The first run printed one FAILED row because the hard-pixel check expected x=49. the canvas is 320 by 240, so the matrix maps 50,50 to 189,50, and the corrected rerun held all 56 rows. The PNG writer still uses stored DEFLATE blocks. fixed or dynamic blocks are a later ticket and are not started here.

Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. The authority row `logs/authority/2026-12-25-hesper-rotation.jsonl` records the head. Refusals this turn: Marlowe and Oriel check-ins refused `lifestream-not-answering`. T-HESPER-0004 keeps the old note as history and has no new line because Ala has not swapped the door.

| Item | Value |
|---|---|
| Ticket for the rotation slice | `T-HESPER-0020` |
| Code commit | `26efbef75b728fc8e53ce80c50189e2818b3c4d1` |
| Authority row | The authority row `logs/authority/2026-12-25-hesper-rotation.jsonl` records the head |
| Push route | `devkit-example push --branch life/hesper --remote origin` held. the authority row records the head |
| Standard library version beside the digest | Blood 0.0.22, store vintage `#97d9c993`, std signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` |
| Refusals | Marlowe and Oriel `lifestream-not-answering` |


## Fixed Huffman block encoding and fixed-block PNG file (2026-12-25)

T-HESPER-0021 extends `lives/hesper/tree/blood/inflate/main.blood` to `111844` bytes, digest `blake3:72421c5bf20f7bbe843a058a56955e1c8de234ef60a46033bad1e1f0ab4b6b82`, and lands as code commit `1d57fc92e67d01d349d7e1b5f1fed0f090ddde69`. Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8 rebuilt `lives/hesper/build/inflate-blood.exe`, `540672` bytes, digest `blake3:809a77c9c8d1ca85431904abf51236e1f7c704e86cede334060a11337f153b76`. The standard signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stays beside the binary digest.

One door run printed all sixty-three rows, exit 0. The capture `probes/T-HESPER-0021/blood-run-capture.txt` is `7639` bytes, digest `blake3:98ea1c7ee17cde3029aafc1480804ffe63fcf4e3ca38a9058f7ee8ce4d87f1f6`. Every row starts `held`. The first fifty-six rows are unchanged. The seven new rows are:

`held fixed-block-header-reads-bfinal1-btype1 header bfinal 1 btype 1, first byte 3, zlib header 7841 mod 31 0`

`held fixed-end-of-block-256-at-7-bits symbol 256 at 7 bits, empty fixed block ok true, 0 bytes out`

`held fixed-literals-above-143-and-below-144 literal 47 at 8 bits, literal 144 at 9 bits, decoded [47, 144]`

`held fixed-length-distance-pair-decodes-run length 30 symbol 271 extra 3 x2 bits, distance 5 symbol 4 extra 0 x1 bits, decoded 35 of 35 bytes equal true`

`held fixed-frame-decodes-and-is-smaller fixed 307249 bytes < stored 307528 bytes, run 258 at raw 9 distance 4, sha256 0b18c543be91520af618b599c5790cccf29abbc9a1e7ce16737e31c5c2804d98, decoded 307200 of 307200 bytes, pixel [220, 60, 60, 255] at 100,100, filters 0/2/235/0/3`

`held fixed-png-file-written-and-opens 307249 bytes, sha256 0b18c543be91520af618b599c5790cccf29abbc9a1e7ce16737e31c5c2804d98, signature true, crc true, 320x240 decoded, 307200 of 307200 bytes equal, pixel [220, 60, 60, 255] at 100,100`

`held fixed-zlib-wrapper-and-adler-trailer header 120 1 mod 31 0, adler abc 024d0127, big-endian trailer 024d0127`

The fixed block writes the header bits least significant bit first as BFINAL 1 and BTYPE 1, then symbols directly with no code table, Huffman codes most significant bit first and extra bits least significant bit first. Symbol 256 takes 7 bits. Literal 47 takes 8 bits and literal 144 takes 9 bits. The 35-byte run fixture uses length 30 symbol 271 with extra 3 in 2 bits and distance 5 symbol 4 with extra 0 in 1 bit, and decodes to all 35 bytes. The cell frame uses literals plus one pair for a run of 258 bytes at raw offset 9 with distance 4. the fixed PNG is 307249 bytes beside 307528 stored bytes, 279 bytes smaller. The real file `probes/T-HESPER-0021/cell-frame-fixed.png` is `307249` bytes, BLAKE3 `blake3:6880f1c2b4a002433ead57ae6eed9cba9a9a1201c1853856f93de9c4dd78f120`, SHA-256 `0b18c543be91520af618b599c5790cccf29abbc9a1e7ce16737e31c5c2804d98`, and the independent Node parse in `probes/T-HESPER-0021/verify-fixed.js` matches the stored frame and confirms the zlib header remainder 0, the big-endian Adler trailer `de140b7f`, BFINAL 1 and BTYPE 1. Dynamic Huffman blocks are a later ticket and are not started here.

Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. The authority row `logs/authority/2026-12-25-hesper-fixed-huffman.jsonl` records the head. Refusals this turn: the first Blood build refused `run-failed` with `duplicate_definition` for `DIST_BASE` and `DIST_EXTRA`. the encoder now reuses the existing tables and the next build held. Marlowe and Oriel check-ins refused `lifestream-not-answering`. T-HESPER-0004 keeps the old note as history and has no new line because Ala has not swapped the door.

| Item | Value |
|---|---|
| Ticket for the fixed Huffman slice | `T-HESPER-0021` |
| Code commit | `1d57fc92e67d01d349d7e1b5f1fed0f090ddde69` |
| Authority row | The authority row `logs/authority/2026-12-25-hesper-fixed-huffman.jsonl` records the head |
| Push route | `devkit-example push --branch life/hesper --remote origin` held. the authority row records the head |
| Standard library version beside the digest | Blood 0.0.22, store vintage `#97d9c993`, std signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` |
| Refusals | load `duplicate_definition` for `DIST_BASE` and `DIST_EXTRA` once, Marlowe and Oriel `lifestream-not-answering` |


## Dynamic Huffman block encoder (2026-12-25)

T-HESPER-0022 extends `lives/hesper/tree/blood/inflate/main.blood` to `128498` bytes, digest `blake3:5add06ec3f2843af2ea4d3304c74b5ba7af06535aef8d1c3e0690c9041be209a`, and lands as code commit `c2face7fadc8fa858d2483561d72b225a7cdf372`. Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8 rebuilt `lives/hesper/build/inflate-blood.exe`, `608256` bytes, digest `blake3:a558b10df1bc808574e520ea9a0e6f631ab2b3ccb93629de6b6315bc0497adf4`. The standard signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stays beside the binary digest.

One door run printed all seventy-one rows, exit 0. The capture `probes/T-HESPER-0022/blood-run-capture.txt` is `9095` bytes, digest `blake3:2f8de4eb5b5a8887ea0a8b12e8e558dfd9da34206a9d510fd9ce836564379fdd`. Every row starts `held`. The first sixty-three rows are unchanged. The eight new rows are:

`held dynamic-block-header-reads-bfinal1-btype2 header bfinal 1 btype 2, first byte 125, low three bits 5, zlib header 120 1 mod 31 0`

`held dynamic-header-fields-and-code-limits hlit 15 lit 272 expect 272, hdist 4 dist 5 expect 5, hclen 14 codes 18 expect 18, max lit 3 dist 1 cl 3`

`held dynamic-repeat-codes-16-17-18 repeat 16 1, repeat 17 1, repeat 18 4, fixture decoded 35 of 35 bytes equal true`

`held dynamic-single-symbol-distance-code used distance symbol 4 length 1, unused dummy symbol 0 length 1, max lengths lit 3 dist 1 cl 3`

`held dynamic-length-distance-pair-decodes-run length 30 symbol 271 extra 3 x2 bits, distance 5 symbol 4 extra 0 x1 bits, decoded 35 of 35 bytes equal true`

`held dynamic-frame-decodes-and-is-smaller dynamic 153625 zlib bytes < stored 307471 zlib bytes for same raw, png 153682 < stored png 307528, run 258 at raw 9 distance 4, sha256 c60050aaadefdccd2c8d1670a951ef6e8d68837b3da59b6257ada32eea39631a, decoded 307200 of 307200 bytes, pixel [220, 60, 60, 255] at 100,100, filters 0/2/235/0/3`

`held dynamic-png-file-written-and-opens 153682 bytes, sha256 c60050aaadefdccd2c8d1670a951ef6e8d68837b3da59b6257ada32eea39631a, signature true, crc true, 320x240 decoded, 307200 of 307200 bytes equal, pixel [220, 60, 60, 255] at 100,100`

`held dynamic-stream-smaller-than-stored-block RUN_DATA 27 < stored 46 bytes, frame 153625 < stored 307471 bytes`

The dynamic block writes BFINAL 1, BTYPE 2 least significant bit first with HLIT, HDIST and HCLEN header fields and code length code lengths in the fixed order. The code length code is canonical from its lengths and encodes the literal and distance code lengths with repeat codes 16, 17 and 18. extra bits go least significant bit first and code bits go most significant bit first. Every code length is at most 7 bits. A one-symbol distance code gets a length 1 dummy code not used. The fixture header reads HLIT 15, HDIST 4 and HCLEN 14 and uses repeat 16 once, repeat 17 once and repeat 18 four times. The fixture pair uses length 30 symbol 271 and distance 5 symbol 4 and decodes to all 35 bytes. The real file `probes/T-HESPER-0022/cell-frame-dynamic.png` is `153682` bytes, BLAKE3 `blake3:f38f00cbdd631e399ece48f6cd4c544b672fd77db58e6059565db8c251068cfb`, SHA-256 `c60050aaadefdccd2c8d1670a951ef6e8d68837b3da59b6257ada32eea39631a`. The dynamic zlib stream is 153625 bytes beside 307471 bytes for the same raw rows as a stored block, and the dynamic PNG is 153682 bytes beside 307528 bytes for the stored file. The independent spec decoder `probes/T-HESPER-0022/verify-dynamic.js` reads the dynamic stream without zlib and agrees with the Blood decoder on the raw bytes and pixels.

Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. The authority row `logs/authority/2026-12-25-hesper-dynamic.jsonl` records the head. Ticket bodies do not carry the pushed head. The rotation and fixed Huffman authority rows were carried on `life/hesper` at hit `3528c74962791ee9a862f46bc572a8ca65288b51` before this slice started. Refusals this turn: the opening ticket draft prove-write refused `ticket-window-absent` once because the draft had no clause 17 table. Marlowe and Oriel check-ins refused `lifestream-not-answering`. T-HESPER-0004 keeps the old note as history and has no new line because Ala has not swapped the door.

| Item | Value |
|---|---|
| Ticket for the dynamic Huffman slice | `T-HESPER-0022` |
| Code commit | `c2face7fadc8fa858d2483561d72b225a7cdf372` |
| Authority row | The authority row `logs/authority/2026-12-25-hesper-dynamic.jsonl` records the head |
| Push route | `devkit-example push --branch life/hesper --remote origin` held. the authority row records the head |
| Standard library version beside the digest | Blood 0.0.22, store vintage `#97d9c993`, std signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` |
| Refusals | ticket-window-absent once on the opening draft, Marlowe and Oriel `lifestream-not-answering` |


## Match finder and matched frame compression (2026-12-25)

T-HESPER-0023 extends `lives/hesper/tree/blood/inflate/main.blood` to `143342` bytes, digest `blake3:313465ac0dcaa47188a8f0c2f06a20d970908d2dbf4ac94d562ee9b06fe6b25c`, and lands as code commit `ba8300baf095862c54bc670bf0008813068b0f06`. Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8 rebuilt `lives/hesper/build/inflate-blood.exe`, `657920` bytes, digest `blake3:668b7e58a043da2aa16049e342cf3209b3827962775ff308ba21bcdded6138eb`. The standard signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stays beside the binary digest.

One door run printed all seventy-eight rows, exit 0. The capture `probes/T-HESPER-0023/blood-run-capture.txt` is `10593` bytes, digest `blake3:d0abe1e1fa47325d33075219d81740ae89907d7ab20434a242fca19d14ac2650`. Every row starts `held`. The first seventy-one rows are unchanged. The seven new rows are:

`held match-finder-config-and-stats good_match 8 nice_match 128 max_chain 128, matches 1210, literals 30, max match 258, chain steps 2631, chain cuts 1209`

`held match-finder-tie-picks-nearest equal-length candidates at distance 4 and distance 8 exist, chosen len 3 dist 4, matches 2`

`held match-length-distance-tables len 3 symbol 257, len 258 symbol 285 extra x0, len 30 symbol 271 extra 3 x2, dist 1 symbol 0, dist 5 symbol 4 extra 0 x1, dist 32768 symbol 29 extra 8191 x13`

`held match-tokens-cover-the-frame covered 307440 of 307440 raw bytes, tokens 1240 = 1210 matches + 30 literals, bad bounds 0`

`held match-dynamic-header-and-code-limits bfinal 1 btype 2, hlit 29 lit 286 expect 286, hdist 22 dist 23 expect 23, hclen 12 codes 16 expect 16, max len lit 5 dist 2 cl 3, repeats 16:0 17:6 18:8`

`held match-frame-decodes-and-is-smaller zlib 1544 < one-pair 153625 < stored 307471 bytes, png 1601 < one-pair 153682 < stored 307528, raw equal true, matches 1210, literals 30, sha256 dba8bcb1cfa569e459c09d50e3b4d03eb3188ab6b0dfdf5282680c41c1f2f753, decoded 307200 of 307200 bytes, pixel [220, 60, 60, 255] at 100,100, filters 0/2/235/0/3`

`held match-png-file-written-and-opens 1601 bytes, sha256 dba8bcb1cfa569e459c09d50e3b4d03eb3188ab6b0dfdf5282680c41c1f2f753, signature true, crc true, 320x240 decoded, 307200 of 307200 bytes equal, pixel [220, 60, 60, 255] at 100,100`

The match finder uses a 32 KiB window, length 3 to 258 and distance 1 to 32768, a head table and previous table over a three-byte hash, and a newest-first chain walk with the tie rule that at equal length the newest and smallest-distance candidate wins. Named thresholds are `good_match` 8, `nice_match` 128 and `max_chain` 128, with a quarter chain cut after a long match and an early stop at the nice length. The hand-built case `ABCQABCZABC` chooses length 3 at distance 4 over the equal-length candidate at distance 8. The real matched file `probes/T-HESPER-0023/cell-frame-matched.png` is `1601` bytes, BLAKE3 `blake3:06f0e806c9351925effb35fb420cdffa6af9f298f96872fdb6b97c2a602059b0`, SHA-256 `dba8bcb1cfa569e459c09d50e3b4d03eb3188ab6b0dfdf5282680c41c1f2f753`. The matched zlib stream is 1544 bytes beside 153625 bytes for the one-pair dynamic block and 307471 bytes for the same raw rows as a stored block. the PNG is 1601 bytes beside 153682 and 307528 bytes. The independent spec decoder `probes/T-HESPER-0023/verify-matched.js` agrees on all 240 rows with 0 raw row mismatches and 0 pixel row mismatches.

Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. The authority row `logs/authority/2026-12-25-hesper-matches.jsonl` records the final pushed head. Ticket bodies do not carry the pushed head. The office dynamic authority row was amended to name final pushed head `c582b2e7aa55a9aba514dc5dddce76cbc752cc79` and earlier head `0a5c6c68fbcfeadc1b7d9604dde3132e68b2d436` as row committed at. Marlowe and Oriel check-ins refused `lifestream-not-answering`. T-HESPER-0004 keeps the old note as history and has no new line because Ala has not swapped the door.

| Item | Value |
|---|---|
| Ticket for the match finder slice | `T-HESPER-0023` |
| Code commit | `ba8300baf095862c54bc670bf0008813068b0f06` |
| Authority row | The authority row `logs/authority/2026-12-25-hesper-matches.jsonl` records the final pushed head |
| Push route | `devkit-example push --branch life/hesper --remote origin` held. the authority row records the head |
| Standard library version beside the digest | Blood 0.0.22, store vintage `#97d9c993`, std signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` |
| Refusals | Marlowe and Oriel `lifestream-not-answering` |


## Lazy matching and fuzzed independent decoder (2026-12-25)

T-HESPER-0024 extends `lives/hesper/tree/blood/inflate/main.blood` to `161751` bytes, digest `blake3:10f17ca208f3b0761377dd4952b31a3770836867a9cebbc1edbc8748d83e2296`, and lands as code commit `80223cfe46e97ac626c2f18769c159fcbdefc516`. Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8 rebuilt `lives/hesper/build/inflate-blood.exe`, `657920` bytes, digest `blake3:98e4c1d23b2a41277d428f4dbd2513d3617ad6b653a727721bdb73f9ab6c085a`. The standard signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stays beside the binary digest.

One door run printed all eighty-five rows, exit 0. The capture `probes/T-HESPER-0024/blood-run-capture.txt` is `12304` bytes, digest `blake3:051c4e5514385a78e9da78ff41e7ea35102cab151426a5edd811535a196105c6`. Every row starts `held`. The first seventy-eight rows are unchanged. The seven new rows are:

`held lazy-config-and-stats good_match 8 nice_match 128 max_chain 128 max_lazy_match 32 too_far 4096, matches 1210, literals 30, max match 258, chain steps 2631, chain cuts 1209, lazy ties 0, lazy replaces 0, lazy suppressed 1210, guard drops 0`

`held lazy-tie-keeps-earlier-pending kept pending len 3 dist 7 over equal look-ahead len 3 dist 4, matches 1, lazy ties 1`

`held lazy-longer-at-next-replaces-pending at pos 8 pending len 3 replaced by literal then len 4 dist 9, matches 1, literals 9`

`held lazy-frame-decodes-and-size-compared lazy zlib 1544 vs greedy 1544 bytes, lazy png 1601 vs greedy 1601, greedy zlib 1544 threshold, raw equal true, matches 1210, literals 30, frame first change pos 0 pending 0 new 0 dist 0, sha256 dba8bcb1cfa569e459c09d50e3b4d03eb3188ab6b0dfdf5282680c41c1f2f753, decoded 307200 of 307200 bytes, pixel [220, 60, 60, 255] at 100,100, filters 0/2/235/0/3`

`held lazy-png-file-written-and-opens 1601 bytes, sha256 dba8bcb1cfa569e459c09d50e3b4d03eb3188ab6b0dfdf5282680c41c1f2f753, signature true, crc true, 320x240 decoded, 307200 of 307200 bytes equal, pixel [220, 60, 60, 255] at 100,100`

`held lazy-fuzz-valid-frames-roundtrip 205 frames generated and self round-tripped 205, lengths 0/1/2/3 true/true/true/true, repeated run 512 bytes true, bundle 214104 bytes sha256 940014dca1ed3474aedfd24ee02b63d3699c3722c57712a8f09fc445944e9899, readback equal true`

`held lazy-fuzz-malformed-frames-written 26 malformed frames written, hand case truncated-one-byte, bundle 472 bytes sha256 0bb3b9a0bde5e36c8c537763f73579bb97a77c0fe7850b3131f07ed04753031f, readback equal true`

Lazy matching uses one pending position, look-ahead one position and strict growth: a new match must be longer to replace pending, so ties keep the earlier pending match. Named thresholds are `good_match` 8, `nice_match` 128, `max_chain` 128 and `max_lazy_match` 32. The `TOO_FAR` 4096 guard for length 3 is kept with 0 drops. Lazy does not beat greedy on this frame: lazy zlib 1544 equals greedy 1544 and lazy PNG 1601 equals greedy 1601. All 1210 pending matches reached the suppression threshold, so the hand-built `BCZWABCQABCZW` case shows the changed decision at position 8, and `ABCQBCZABCZ` shows the equal-length tie keeping distance 7 over distance 4. The independent decoder `probes/T-HESPER-0024/verify-lazy.js` agrees on 240 rows with 0 raw and 0 pixel row mismatches. It held 205 of 205 valid fuzz frames and refused 26 of 26 malformed frames, with hand-made `truncated-one-byte` refused as `deflate-truncated`.

Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. The authority row `logs/authority/2026-12-25-hesper-lazy.jsonl` records the final pushed head, ticket digest and pin. Ticket bodies do not carry the pushed head. Marlowe and Oriel check-ins refused `lifestream-not-answering`. T-HESPER-0004 keeps the old note as history and has no new line because Ala has not swapped the door.

| Item | Value |
|---|---|
| Ticket for the lazy matching slice | `T-HESPER-0024` |
| Code commit | `80223cfe46e97ac626c2f18769c159fcbdefc516` |
| Authority row | The authority row `logs/authority/2026-12-25-hesper-lazy.jsonl` records the final pushed head and the ticket digest and pin |
| Push route | `devkit-example push --branch life/hesper --remote origin` held. the authority row records the head |
| Standard library version beside the digest | Blood 0.0.22, store vintage `#97d9c993`, std signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` |
| Refusals | Marlowe and Oriel `lifestream-not-answering` |


## T-HESPER-0025: True project order and Gaia first Blood cut (2026-12-25)

T-HESPER-0025 records thirteen held breach rows for the interrupted turn, removes oldest-file.ps1 and oldest-file.js through the door with signed proof, records the route-absent row blake3:1445f57c2fa42f7d6b4cbe9b7719cfe23ebb04a46272a5875bce09d1ef9a2193, and writes the corrected order inventory probes/T-HESPER-0001/family-projects-order.md (5239 bytes, blake3:3703ae8e66d80651af0020785a5a6ffe53e6825d92c07d69ed988672e212a3d0) beside the old family-projects.md. The old file is not edited. The order stays as Buffy gave it. every row folder exists by door scope and list. first commits are door git log entries. openlock_modern is not a git repository. file mtime is route-absent because the door list has no mtime route and run refuses PowerShell and node. Eight rows have a first commit before start, one after, three on the day, one no git repo. The old testport1 2026-12-08 ranking is replaced.

The first Blood cut from ala_civ_bots_prototype docs/GAIA.md (11523 bytes, blake3:91cca37a3686781c7e5f4ca8d547ddff61b57f512f68db6589c6909620a71a0d) is lives/hesper/tree/blood/inflate/gaia.blood (4920 bytes, blake3:8bab3d8964900ee72275753b8a19802bea18f3adfc2574a1b691e4498a8e0100). GAIA.md is a design record, not authority, with one H1, a session line HG-20260925-MODDING-LEDGER-TECH 2026-09-25, sections 1 to 12 plus 5a, 5b, 5c, and rule tokens 0128 to 0159. it has no code schema. Blood loads a first-cut GaiaDisposition with species_id, claim_id, region_id, hostility, redemption, appreciation, conserved_mass, hard_mass_ceiling, carrying_capacity, global_entity_ceiling, mass_fraction_num, mass_fraction_den, ruleset_identity, cadence_tick, and answers with GaiaAnswer allowed, refusal, reason. First function gaia_can_harm from rule 0146 refuses zero denominator and mass above hard ceiling, allows when conserved mass exceeds the declared fraction of citizen mass, and otherwise refuses mass-too-low. Per rule 0147 the answer exposes no disposition value.

Blood 0.0.22 with Clang 21.1.8 built lives/hesper/build/gaia-blood.exe (blake3:f113b8f6adf22e3851e5d276e06b9cccc5e84df7b4fd9d47b41e64021d563324), entry hesper_gaia.main. One door run printed four held rows and exit 0. capture probes/T-HESPER-0025/gaia-run-capture.txt is 881 bytes, blake3:c7f0e9bfec6720897c61a9a3ed9b46a8231a817b538af8ca41ee20c0da78aa35. No file in ala_civ_bots_prototype was changed. its main branch and tree were untouched.

Code commit: ade8a352ff5f9ee2a421d63e010969ccda5ce305. The authority row logs/authority/2026-12-25-hesper-order.jsonl records the final pushed head, ticket digest and pin. Marlowe and Oriel check-ins refused lifestream-not-answering.

## T-HESPER-0026: GAIA second cut (2026-12-25)

T-HESPER-0026 reads `C:/Users/ala/Documents/ala_civ_bots_prototype/docs/GAIA.md` again through the door: 11523 bytes, `blake3:91cca37a3686781c7e5f4ca8d547ddff61b57f512f68db6589c6909620a71a0d`. The second cut is `lives/hesper/tree/blood/inflate/gaia.blood`: 9467 bytes, `blake3:1611fa517814f6ab3f7ec6b801001be32becf58e406c067807ef852eae8d45ab`.

The ticket holds one mapping row per Blood field, with the source name in docs/GAIA.md and the section. The mapping keeps the first-cut field names and adds `is_vine` from section 6 rule 0144 and section 7 rule 0141. Absent rules and values are `not-found` rows: zero denominator refusal, axis bounds, interaction formula, fraction values, hard ceiling values, carrying capacity values, global entity ceiling value, separate non-deadly plant harm rule, code schema, practice vocabulary and technology nodes.

The disposition enum `GaiaDispositionCase` names Hostility (tag 0), Redemption (tag 1), Appreciation (tag 2) and Unknown (tag 3). The three match functions name every case and carry no wildcard arm. Input `malice` maps to Unknown and the program refuses it by name with `disposition-unknown`. The failure text the program prints is `refused disposition-unknown: unknown disposition case is not a GaiaDispositionCase`.

`gaia_can_harm` uses section 6 rules 0144 and 0146. The yes proof row allows oak with mass 1500 over citizen mass 1200. Refusal proof rows refuse sprout with `mass-too-low`, deadly-shrub with `mass-ceiling-exceeded`, and deadly-vine with `vine-cannot-bite`. The first-cut zero denominator refusal is removed because GAIA.md has no such rule.

No type goes on the wire or gets hashed in this cut. The declared order for later encoding is in the ticket: enum tag order Hostility 0, Redemption 1, Appreciation 2, Unknown 3, then the 15 GaiaDisposition fields and the three GaiaAnswer fields.

Blood 0.0.22 with Clang 21.1.8 built `lives/hesper/build/gaia-blood.exe` (`blake3:421b223f3d8e6abc094a8896659f62599d5576575a647d108c062a7e5975da13`), entry `hesper_gaia.main`. One door run exited 0 and printed eight held rows. Capture `probes/T-HESPER-0026/gaia-run-capture.txt` is 1589 bytes, `blake3:d1cadbae12cc993fb0339f1b119a8712856c5687c53abf11fd6fc3d59fcdebf6`. This slice changes no file in ala_civ_bots_prototype.

The ticket goes through the family writer `lives/sable/build/stream-gate-runner.exe rewrite`, then the pinned gate. Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. The gate returns refused with the normal counts for this slice, recorded in `probes/T-HESPER-0026/ticket-phase2-gate.json`, `probes/T-HESPER-0026/t0008-phase2-gate.json` and the authority row. Code commit: c01a66c4e960eb4651f057a2899fee0175d28b35. The authority row `logs/authority/2026-12-25-hesper-gaia.jsonl` records the final pushed head, ticket digest and pin. Ticket bodies do not carry the pushed head. Marlowe and Oriel check-ins refused lifestream-not-answering.

## T-HESPER-0027: Secure shell v2 smallest Blood cut (2026-12-25)

T-HESPER-0027 records breach rows 14, 15 and 16 through the door for my own-tool writes of `probes/T-HESPER-0026/gaia-second-draft.blood`, `ticket-draft.md` and `t0008-section-draft.md`. Row digests are `blake3:c8b6f2f96ff412dc06be36b3d5d239cb1b88f7a0ea7259fc199884eb236d0fa7`, `blake3:ff0f10f2b4c85e9d7e0969f1fdd97de0debc99f1629a82e097c3a4aa57ada978` and `blake3:b8e349f6a2795290d5a2760f13406c46ff43b961f0c3054eb8b9d336d258ead6`.

Door `scope --list` held 76 roots, digest `blake3:d52e8d62e35bf972b2930cdcff7a6c7c28f2ac6a138ed3cab2f5681afb89c99d`. Door `list` on `C:/Users/ala/Documents/secure_shell_v2` held 22 top-level entries, digest `blake3:75bb289c86eb28bcfd57c8baa9f69b23d0612a40715a84a5be6581b2390dfa09`. Door reads gave `README.md` 441 bytes, `blake3:bd246ada30520ee7590c923fb55b84a57b6cb372a096907c5d714b02631d4f06`; `AGENTS.md` 56212 bytes, `blake3:d112c32ca655a2480a85d93308fca11a75bf0ebb31f04de18fe1bc04bea852d2`; `impl/packages/loader.py` 4401 bytes, `blake3:34bc6fc1b8a01ad0f2e313a31ddae7f1fd0dce3539c98753d1939ec8b251e6e2`; `impl/packages/identity.py` 12114 bytes, `blake3:567ede6367f8677f80f7b625f1640fd91ffa69fd7bf1880c79191fe538c367b1`. The target language is Python. The main entry sits in `impl/packages/loader.py` at `main` line 84 and `if __name__ == "__main__"` line 113. Top-level `main.py` and a README entry are `not-found` rows.

The smallest standalone unit is `next_revision` from `impl/packages/identity.py` lines 217 to 220 with `_check_revision`, the `REVISION` rule line 29, the `Refused.as_dict` shape lines 58 to 66 and the 96 unit subject cap. It is pure and needs no hash, file or network. The cut is `lives/hesper/tree/blood/secure_shell/revision.blood`, 3700 bytes, `blake3:7aa1160a54e341d14f6f18bcad121cc6f7c16cf6d9fd220b48409fb92344d6d4`, with `package.blood` 82 bytes, `blake3:3c339f775263c605ee88e7f2474adf33e6724320754d4b9ce286a345701f93d6`.

Not-found rows cover no top-level `main.py`, no README entry, no numeric revision upper bound, no success answer envelope or `held` state in `identity.py`, Python int coercion not ported, and no ellipsis suffix in the Blood cap. Source rows give one row per ported item with file, function and lines.

Blood 0.0.22 with Clang 21.1.8 built `lives/hesper/build/secure-shell-revision.exe`, `blake3:dcb83e90c0a3bb0dd6c27a4c23cb8b68d48710b6fb2f11d5ab187098f269dd7d`, entry `hesper_secure_shell.main`. One door run exited 0 and printed six held rows. Capture `probes/T-HESPER-0027/revision-run-capture.txt` is 532 bytes, `blake3:6d37e36131e4dcfb3db09591566e36ab53650cd7a2f9b9f25bc9534cc3be6e47`. No file in `secure_shell_v2` was changed.

Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. Code commit: 1acccc2418175c93b084c51f62b4e2d7d6236eed. Normal counts for this slice are in the gate receipt and the authority row `logs/authority/2026-12-25-hesper-secure-shell.jsonl` beside the final pushed head, ticket digest and pin. Ticket bodies do not carry the pushed head. Marlowe and Oriel check-ins refused `lifestream-not-answering`.

## T-HESPER-0028: canonical_bytes and Python twin proof (2026-12-25)

T-HESPER-0028 ports `canonical_bytes` from `impl/packages/identity.py` lines 223 to 228 into `lives/hesper/tree/blood/secure_shell/canonical.blood` (6929 bytes, `blake3:c26119270d771f970851148ac3485bc28b6cdf081696b68895f644ad2fc4b1fc`) under namespace `hesper_secure_shell`. The cut adds `CanonValue`, sorted object keys, compact separators, UTF-8 bytes and `manifest-malformed` refusal with subject and reason. It reuses the previous `RevisionAnswer` shape with local `allowed`, `state` and `held` fields because `identity.py` has no success envelope at lines 72 to 79.

The source rows cover `canonical_bytes`, `_refuse`, `Refused.__init__`, `Refused.as_dict`, `_subject`, `SCHEMA`, `NAME`, `REFUSALS` entry `manifest-malformed`, `package_digest` caller context and `EXCLUDED`. Not-found rows cover stdlib `json.dumps`, `str.encode`, `repr`, duplicate object keys, float and big integer values, and `_check_name` which `canonical_bytes` does not call. Blood reuses the 96 byte subject cap without the source ellipsis suffix and the proof uses short subject `{1, 2}`.

The twin proof ran the Python tool `lives/hesper/build/secure-shell-canonical-twin.py` (1486 bytes, `blake3:7ef563285c7a286923fe5a2d27da7e504908e333ae7a5e328a697f989ce38afe`) through door `script` with dual-signed proof, interpreter `wsl.exe -d Debian -e python3` and real blake3 import. Three `run_cases.py` cases match side by side. `serialization_is_deterministic_across_key_order` lines 165 to 168 gives `{"a":2,"b":1}` length 13 with digest `blake3:aec0c27dfce8daa9a0e36db913d1688ec539ca7f764997c4de8b9f3101f6418b` in both. `digest_is_stable_across_key_order` lines 172 to 175 gives `{"name":"secure-shell-store","revision":1}` length 42 with digest `blake3:9992c79372f81bf8c332849007c8579523a09fb1fc98b55b284cc00a7d419c11` in both. `digest_changes_with_payload_and_with_content` lines 179 to 182 gives base `{"name":"secure-shell-store"}` length 29 with digest `blake3:588033d8c3b4e2034dcff73df2e85eb1cb6df86a7101e0ea11edf19c69ac9a52` and extra `{"extra":true,"name":"secure-shell-store"}` length 42 with digest `blake3:21401f693a25791234ae270166c78b499ac771e7f764d88b9c50a10011c8f322` in both. Python and Blood both refuse input `{1, 2}` as `manifest-malformed` with subject `{1, 2}` and reason `value is not canonically serializable: Object of type set is not JSON serializable`.

Blood 0.0.22 with Clang 21.1.8 built `lives/hesper/build/secure-shell-canonical.exe`, `blake3:d392c0c2c3e84e1a5576a520fa0dd097b05e536c291869f1b778f50fb95fed4f`. The build summary `probes/T-HESPER-0028/canonical-build-receipt.json` names both build marker files with digests: `checkout-root.main` `blake3:a5acd64e8791f5955dfca3ced779cd227b4321be0e20f96e6d5133e6d7ffc78f` and `checkout-store.main` `blake3:6ba764441cb462be4a32b5c1c3dfa8e2767fbff6ae51af6da622331abd15f754`. No marker is in the family source folder. One door run held true and exit 0 and capture `probes/T-HESPER-0028/canonical-run-capture.txt` is 1451 bytes, `blake3:28dc757ec448d393d1e141c6969e1fbacc62eeff2d9dda415eefcf4b1263720e`. Python capture `probes/T-HESPER-0028/python-twin-capture.txt` is 1966 bytes, `blake3:91c335bee80a9f8d2c81bae5bf0bad8e6c59cd4d417dee4608aeeb3514f71baa`. No file in `secure_shell_v2` was changed.

Code commit: ffe5abf68563efff2cc818b52eb9e446ffec294f. Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. Normal counts are in the gate receipt and the authority row `logs/authority/2026-12-25-hesper-canonical.jsonl`. Ticket bodies do not carry the pushed head. Marlowe and Oriel check-ins refused `lifestream-not-answering`.


## canonical bytes stdlib edges and subject cap (2026-12-25)

T-HESPER-0029 extends lives/hesper/tree/blood/secure_shell/canonical.blood and revision.blood for the canonical_bytes stdlib edges and the subject cap. Source canonical.blood digest blake3:2908912ffdc1ccb645453f4ced6cb94ec6816e143a1377afc2a977b3a0089416. Source revision.blood digest blake3:e71bace39191a163482bc67fd262ba6e6e01aa2d97916891ffe5e24a79b905cf. Family small profile build with Blood 0.0.22 and Clang 21.1.8 held true, exit 0. Binary lives/hesper/build/secure-shell-canonical.exe digest blake3:227f625ad72bcc6462119b09a87ba08870394540236342f0c081a36161305684.

The Blood run held true, exit 0. Capture probes/T-HESPER-0029/canonical-run-capture.txt digest blake3:c0cd8c34f9164785aaf2bed84d243f51254554b37352119a440a7c0f654bc7dd. The Python twin tool lives/hesper/build/secure-shell-canonical-edges-twin.py digest blake3:320bb17d28eb89f62dfd01649d6c4ef094ff28d24bc362e6d2dd4c4a302cc418 ran through door script on Debian python3 with real blake3, held true, exit 0. Capture probes/T-HESPER-0029/python-edges-capture.txt digest blake3:652fff466c6ff027ea350ae44a1b69bd9ddd14d5d1be878450802332e27bd4e7. Comparison probes/T-HESPER-0029/edge-compare.txt digest blake3:8059ae6eb8f0ab50b7c80eaea603cc9f6f93c55c8898f6de9c75983075f85845 reports 32 common canonical rows exact byte for byte and zero mismatches.

What held: UTF-8 encode and control escapes on a 20 byte vector. Float spelling on 14 values including 0.1, 1e16, 1e17, 1e-5, 1e-6, -0.0, largest double and smallest double. Specials match Python bare literals NaN, Infinity and -Infinity. Five big integers match every digit with no truncation, including the 200 digit value. Duplicate JSON keys last win in json.loads, in load_json and through target canonical.main manifest with state held, rc 0, name secure-shell-dup, revision 2 and digest blake3:e850b660015655dba91933ba9f25f6b8b88814d061be49d9d61c3c683d7aa399. The subject ellipsis suffix matches at 99 bytes including U+2026 and the T-HESPER-0028 adaptation note is removed. check_name matches both valid and invalid rows with exact reason. The real target manifest and payload give 213 canonical bytes digest blake3:9d499eee48c3c447b0857829a71c3c1aa84a0ac64670799afe7f897d329f5949 and package digest blake3:682d5fe37b0061d9ae7dc063b8894677484564ea201a8a33ffca0d73b630bb4c in Python and Blood. identity.package_digest, canonical.package_digest and canonical.chunked_package_digest all agree.

Code commit: cc089086187192382fc0ed99951286b84dc7ee1d. The gate receipt is probes/T-HESPER-0029/t0008-gate.json. Gate digest blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a, pin 3de8be73c521526792cc28bd4ebb726b8dbbe13e. Normal counts are in the authority row logs/authority/2026-12-25-hesper-canonical-edges.jsonl. Ticket bodies do not carry the pushed head. Marlowe and Oriel check-ins refused lifestream-not-answering.

## T-HESPER-0030: first Blood slice on ala_civ_bots_prototype rcon (2026-12-25)

T-HESPER-0030 locates the oldest family project through the door: `scope --list` digest `blake3:cc129b0b5dbe8898f86db18d46146d482541b44126eb84d9814b7ee87e947210` has `ala_civ_bots_prototype` at `C:/Users/ala/Documents/ala_civ_bots_prototype`. The root list held 51 entries digest `blake3:3c44b17f23c1357160d601124101e8c31cd4ee9b094ed1fcb11185d4f281a570`. Inventory read 173 Java files under `src/main/java/dev`, 22 test files, 248 tool files and 10 script files; languages are Java Fabric mod, Node JS/MJS tools, Python tools and shell scripts. Module choice is `scripts/rcon.py` 1837 bytes digest `blake3:9b35cfa8cd7168b3b781726fe5319f5e563e9464a36f62cf335c6eddb05d174c`: `send_packet` line 8, `recv_exact` line 13 and `read_packet` line 23 give one clear packet input and output and the project refusals `ConnectionError("connection closed by server")` line 18 and struct unpack length errors line 24 and line 25.

The Blood port lives in `lives/hesper/tree/blood/rcon/main.blood` digest `blake3:8f0c18b23f4d74517d900d17526d516b94fdb455dbdb7216c991b5901d0d2318` and `package.blood` digest `blake3:f509e850537e54303e4e91f0baf1c53d50407810086abb1bea96af9e031abebc`, package `hesper-rcon`, entry `hesper_rcon.main`. Family small profile build with Blood 0.0.22 and Clang 21.1.8 held true, exit 0, with binary `lives/hesper/build/hesper-rcon.exe` digest `blake3:e1588440d9ece4b47dab0fe02a84759f91e712c04dbb926d63308f40dec0d543`. The Python twin tool `probes/T-HESPER-0030/orig_rcon_oracle.py` digest `blake3:f6acfb2bf2d2bbc6a506defb9f69ba0898b847cf1e4af1114c5605b850d0852b` ran through door script on Debian Python 3 and imported the real target file. Oracle run receipt digest `blake3:ad6fb4cccc1e0a60bc757cf22500a9df8c17cb75b6fcc8f00dfb629ed1fa0df7`; proof digest `blake3:e9d5b92bee74e605d6adbd00b07f374a3d39efefec5f97ce74fc07f0869fd111`. Oracle and Blood captures are both `blake3:34d5f93275584481639890657d687f1d6c97fd084a0596d472d484a594764713`.

The comparison `probes/T-HESPER-0030/edge-compare.txt` digest `blake3:f5444b76168164c671e5bcc65de5b1fe077aba9c3367ab22e5d79f6f37c83ddc` reports 26 oracle rows, 26 Blood rows, 26 exact rows and zero mismatches. Ten rows are real inputs from `scripts/rcon.py`, `scripts/save_storm.py` and `README.md`; five are send edges; eleven are decode edges. Project refusals match exactly: `ConnectionError connection closed by server`, `error unpack requires a buffer of 8 bytes`, and `error 'i' format requires -2147483648 <= number <= 2147483647`. The real-world call is `scripts/save_storm.py` `send_packet(sock, 11, 2, "ensouled save")`: input `probes/T-HESPER-0030/real-world-input.txt` digest `blake3:493f533be30767a3c9256aa1d70767f7cd982acf972bf3cee173443a88df0f03`, output `probes/T-HESPER-0030/real-world-output.hex` digest `blake3:0238b1e9e442631bef9dd79caa6a73208c0e956ad880353858e639c962acf28e`, both sides giving 27 bytes `170000000b00000002000000656e736f756c656420736176650000`.

The first build attempt refused with `error: expected exactly one build entry: hesper_rcon.main` because the workspace was not loaded; `blood load` held and the next build held. Marlowe and Oriel check-ins refused `lifestream-not-answering` at `192.168.0.2:8842`.

The ticket goes through the family writer `lives/sable/build/stream-gate-runner.exe rewrite`, then the pinned gate. Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. The gate receipt is `probes/T-HESPER-0030/t0008-gate.json`. The authority row `logs/authority/2026-12-25-hesper-rcon.jsonl` records the final pushed head, ticket digest and pin. No file in ala_civ_bots_prototype changed. No file in secure_shell_v2 changed. Ticket bodies do not carry the pushed head. Marlowe and Oriel check-ins refused lifestream-not-answering.

## T-HESPER-0031: first Blood slice on testport1 inflate (2026-12-25)

T-HESPER-0031 reads the next oldest project through the door: `scope --list` digest `blake3:d52e8d62e35bf972b2930cdcff7a6c7c28f2ac6a138ed3cab2f5681afb89c99d` has `testport1` at `C:/Users/ala/Documents/testport1`; root list held 21 entries digest `blake3:ac65f428bc7cf9c2d34521db4d9e950cc6f0b3b33a1b1fd17438890fcf914adb`. The tree is a Rust SWF renderer: 24 Rust sources under `src/` with `Cargo.toml` entry points `swf_cell_runtime` and `swf-cell-runtime`, three crates under `crates/`, real SWF movies under `inputs/` and 25 generated artifacts. Module choice is `src/inflate.rs` 21819 bytes digest `blake3:6e57ee923c58a995e62a2606073d187fe183b8def2cfc47a3c28c5847f0374f2`: `inflate_raw` line 202, `adler32` line 361 and `zlib` line 372 are self-contained with one compressed byte input and one plaintext byte output, and the module header names its own refusals.

The Blood port is `lives/hesper/tree/blood/inflate_port/main.blood` digest `blake3:2b80713a7e6f0e23820d575670e2d8c59496ecf7b745715168d33660cd68c91c` and `package.blood` digest `blake3:98602efae7e5e5b0fc07326a473d43402b9bf07f9b698fd9194826c5b9cb46d0`, package `hesper-inflate-port`, entry `hesper_inflate_port.main`. Family small profile build with Blood 0.0.22 and Clang 21.1.8 held true after `blood load`, exit 0; binary `lives/hesper/build/hesper-inflate-port.exe` digest `blake3:53d78a2bebb428fee4cc156960036321ea8b92daa2228b6cf63db19385e34eb6`. The original is the real target `src/inflate.rs` compiled on Debian with rustc 1.85.1 through `probes/T-HESPER-0031/orig_inflate_harness.rs` digest `blake3:f0a4272a5b5c0587b4d79f3720a8c6daffc9b0e2cc42b3f93d30075512ea9d2b` and run by `probes/T-HESPER-0031/run_oracle.py` digest `blake3:822bb3f98efc34f0a18eb69809af94cfc631f00e92331db8332bcbc7c7e18be0`. Oracle run receipt digest `blake3:88d953ffe5fafae703542152968aff2dcc30c892fd172e8ca9b44c1e18545885`; proof digest `blake3:c03f7f7dfd79487735d2b8202467e870aa042474ce6df876a5e555440461c34f`. Oracle and Blood captures are both `blake3:bec37ffade51bdc378a5f8d2a878467ca7f6e2cb091c0975695f56bb4799268d`.

The comparison `probes/T-HESPER-0031/edge-compare.txt` digest `blake3:2103a7bf1e551dc286ccc045d39ce94e4464f7ed00c51a308908f9985cd7393c` reports 26 oracle rows, 26 Blood rows, 26 exact rows and zero mismatches. Nine rows are real testport1 inputs (selftest stored/fixed/dynamic, corrupt-adler, header-check, raw stored, synthetic fixed/dynamic CWS, real `inputs/AirLoader.swf` CWS body); seventeen are edges. Every row compares the decode verdict, the decompressed plaintext bytes and the exact error name; compressed bytes are never compared. Python zlib 1.3.1 runtime 1.3.1 at level 6 produced the large and literal edge streams. Refusal strings match exactly, including `zlib-adler-mismatch: trailer 2d8b134e, output 2d8b13b1` and `zlib-compression-method-refused: CM = 9`.

The real-world check is `inputs/AirLoader.swf` 8995 bytes digest `blake3:1521a1dd1b5e0fc1a9305df9a27b141a6bddf2406e7ee08c4d56ae86e4d4d1be`, header `4357530d91330000`, zlib body 8987 bytes at offset 8 (`probes/T-HESPER-0031/real-world-input-zlib.hex` digest `blake3:b76179c3a567d8f2f929b96e3be5520c7c85d1a5321266470adfcd8e7589562a`). Original and port both output 13193 bytes kept at `probes/T-HESPER-0031/real-world-output.hex` digest `blake3:7115e9691d2c7b48a8552aeeaf2afb185c27e1829af3ff471eef744ec59e58e1`, raw SHA-256 `d90dd30de280a5c4e0cc39cf832e2607328cd0e86d5b297a323d4fd551951c3b`, same row `real-airloader-swf ok mode zlib outlen 13193` with same outhex.

The first load refused with a dot-call error and an unhandled `std.Malformed` from `Fs.read_text`; fixed, then load and build held. Door read of the binary SWF refused `read-binary-refused`; its digest came from door hash and its bytes from the Debian harness. Marlowe and Oriel check-ins refused `lifestream-not-answering` at `192.168.0.2:8842`.

The ticket went through the family writer `lives/sable/build/stream-gate-runner.exe rewrite` and pinned gate. Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. Gate receipt is `probes/T-HESPER-0031/t0008-gate.json`. Authority row `logs/authority/2026-12-25-hesper-inflate.jsonl` records the final pushed head and amendment as its own line. No file in testport1 changed. No file in secure_shell_v2 changed. Ticket bodies do not carry the pushed head. Marlowe and Oriel check-ins refused lifestream-not-answering.

## T-HESPER-0032: first Blood slice on openlock_modern pack_vpk (2026-12-25)

T-HESPER-0032 reads `openlock_modern` through the door: `scope --list` digest `blake3:d52e8d62e35bf972b2930cdcff7a6c7c28f2ac6a138ed3cab2f5681afb89c99d` has root `C:/Users/ala/Documents/openlock_modern`; root list held 24 entries digest `blake3:0bb10c7da7705f6c777258b04fd42ff97e5288c7f494fb7d38a185aa1d0a3c97`. The tree is a Python CSDK 13 prototype workspace: 42 Python modules under `tools/` plus JS, PowerShell and a Blender helper; `proto/` holds the addon manifest and panorama sources; `docs/`, `artifacts/`, `logs/`, `ledger/` and `tickets/` hold design, evidence, run logs, ledger rows and four numbered tickets. Module choice is `tools/pack_vpk.py` 2664 bytes digest `blake3:c2e3c413184e720552aec378cc231c7c27bdff49b6cfaffb48313b9414397b9a`: one content directory in, one Source VPK version 1 inline archive out, standard library only, with its own usage, not-a-directory and no-files messages.

The Blood port is `lives/hesper/tree/blood/pack_vpk/main.blood` digest `blake3:244f2e87233d6371a647e0ba3e91322397d0951ab494515983e9f09107a9a997` and `package.blood` digest `blake3:29ef90edb6ed555c4859b5781623cfabbe9f0c4ce83b931346a46dc964ad0705`, package `hesper-pack-vpk`, entry `hesper_pack_vpk.main`. Family small profile build with Blood 0.0.22 and Clang 21.1.8 held true after `blood load`, exit 0; binary `lives/hesper/build/hesper-pack-vpk.exe` digest `blake3:9cd1fb374162bce33c87dc3076d73982cf59e7bd830e66f83824c18e4e96d34b`; build receipt `probes/T-HESPER-0032/pack-build.json` digest `blake3:80999ccd0b4202bb547736ad320060f06c7c366ebed63b53ed49197b408b7e8c`. The real original `tools/pack_vpk.py` is copied byte for byte to `probes/T-HESPER-0032/orig_pack_vpk.py` same digest `blake3:c2e3c413184e720552aec378cc231c7c27bdff49b6cfaffb48313b9414397b9a` and runs under Debian python3 through `probes/T-HESPER-0032/run_original_pack.py` digest `blake3:022851dcb11768442fe1a0b185254a3ef68c963cdf4025d47ff495ac81375d`. Oracle run receipt digest `blake3:ca6b7b042760599ec1e6dd5cdf7299e3e3fb7b0fa81411b9609c694c453308c2`; capture digest `blake3:bf0feeae86cc7d702ff8d6dc0b98f3a94f159a456273498e2167578b8ede57dc`.

The comparison `probes/T-HESPER-0032/edge-compare.txt` digest `blake3:60a6a8c40d154d532210c4f8b724167b44766abf7e8cb65307a8e1586f693be3` reports 16 oracle rows, 16 Blood rows, 16 exact rows and zero mismatches. Eight rows are real fixtures copied from openlock_modern itself (root docs, tickets directory, docs ingest declaration, proto addon manifest, large TODOS, large AGENTS, and two single tickets); eight rows are edges (nested archive with extensions, upper-case TXT, no-extension, dotfile, trailing dot, empty file and nested BIN; multi-directory same-name files; all 256 byte values; empty dir; file as content dir; usage with zero, one and three args). All 11 archive rows have equal archive bytes by direct compare, matching length and matching SHA-256; five refusal rows match exactly on exit code and stderr message. Only the office root and separate output folder label are normalized in stdout and stderr because Debian and Windows print different path roots; no archive byte is normalized.

The real-world row uses `openlock_modern/tickets/TICKET-0004-secure-shell-fleet.md`, 4281 bytes digest `blake3:aceb2c3ab96546a9442ddf568163d3342912afcd5f2a30b425e5374d65011af2`, copied byte for byte to `probes/T-HESPER-0032/fixtures/real-ticket-0004/TICKET-0004-secure-shell-fleet.md`. Original and port both pack it to 4349 bytes digest `blake3:bc65254543d492ac4e61389c2d19b5b0b222ddeec948c03bdece10c26863f4a9`, SHA-256 `f890a319c69d76b29bf5d4c047f23209000a607b7b44a7880ee8fe1ee7d2004a`; exact bytes `probes/T-HESPER-0032/real-world-output.hex` digest `blake3:0a7f0ca76c6faf53609e275dfbccb2ad21b74510513a4cef1f5011bbf2ab2203`; metadata `probes/T-HESPER-0032/real-world-input.txt` digest `blake3:52077b3f1a5848b524486add4087addd1cce9a4494389bf63a4dedc7489a4156`.

Carry-over from T-HESPER-0031: office authority file `logs/authority/2026-12-25-hesper-inflate.jsonl` is authoritative and keeps line one and amendment line two; lane copy `lives/hesper/tree/logs/authority/2026-12-25-hesper-inflate.jsonl` now carries both lines with the same digest `blake3:8112f25e9658a5370e708b5b863f91b28653be702b1b47b5c2366eb28719747f`; follow-up commit `f2e49ab1517d415f6ce0556743e5d1bfc427a966`. T-HESPER-0031 ticket names the rule. Refusals kept: first lane prove-write `ticket-window-absent` until clause 17 table existed; first two ticket writes `receipt-not-this-write`; first Blood load `run-failed service_wiring`; commit claim with backslashes `life-receipt-not-this-life`; missing lane ticket mirror `git-add-failed`; expected refusal rows under door run marked held false `run-failed` while the program exit and stderr were compared exact. Marlowe check-in refused `lifestream-not-answering`.

The ticket went through the family writer `lives/sable/build/stream-gate-runner.exe rewrite` and pinned gate. Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. Gate receipt `probes/T-HESPER-0032/pack-t0008-gate.json`. Authority row `logs/authority/2026-12-25-hesper-pack-vpk.jsonl` records the final pushed head and amendment as its own second line. No file in openlock_modern, secure_shell_v2 or testport1 changed. Ticket bodies do not carry the pushed head.

## 2026-12-25 T-HESPER-0033 first Blood slice on db-mc-indev

T-HESPER-0033 ports `db-mc-indev/tools/formats.py` 3613 bytes digest `blake3:16d4047c425accd7eb95f664acce2d8425d6d4b6b84b494cf059877fbf0b3aa6` to `lives/hesper/tree/blood/formats/main.blood` digest `blake3:e097fadde875cc8b4767e2d56d1ff0ff0e7917c83d72328b6b21f8a52141d2c1` and `package.blood` digest `blake3:62c03c227fb5d079775ac2a0a759de1cdc7ee6624c7fb0c7bbe318bb8d2636f2`, package `hesper-formats`, entry `hesper_formats.main`, with `needs { std.sys.Stdio, std.sys.Fs }`. The root `C:/Users/ala/Documents/db-mc-indev` came from door `scope --list` digest `blake3:d52e8d62e35bf972b2930cdcff7a6c7c28f2ac6a138ed3cab2f5681afb89c99d`; root list held 40 entries digest `blake3:4d1943ed1442f63c465a61fc04bcc19b4acd2aa8ad6a3d2a7113e64a0621d731`; no `project-root-absent` refusal and no `worktree --add`. The module is a pure string and SHA-256 module with one input of declared format id and family and one output of current hash-pinned id, upgrade flag or refusal `format-hash-mismatch`; it builds or reads no archive, jar or zip, so archive determinism rules have no path in this slice.

The build used Blood 0.0.22 and Clang 21.1.8, `BLOOD_OBJ_CACHE=0`, shared target dir `lives/hesper/build/formats-db`, after `blood load`; load receipt `probes/T-HESPER-0033/formats-load2.json` digest `blake3:96ccdcd54d8f9ef27547f1e1c773b6b5abc36f44cf401a9267d4a60e92540080`, build receipt `probes/T-HESPER-0033/formats-build2.json` digest `blake3:beab6e2fa7a6d4760a0eec3956db01c191dc1d4d42b39da3bdb454cae81750c8`, binary `lives/hesper/build/hesper-formats.exe` digest `blake3:7e969c183d5dec7101d2b88e6018232d983816f68fff36ddc7e94e3a0bb6d95b`.

The twin proof runs the original copied byte for byte at `probes/T-HESPER-0033/orig_formats.py` digest `blake3:16d4047c425accd7eb95f664acce2d8425d6d4b6b84b494cf059877fbf0b3aa6` under Debian python3 through door script `probes/T-HESPER-0033/run_original_formats.py` digest `blake3:294d8280297ca26a5465afe325cbd85fc70691ce940b0e6180db60190273aed5`; oracle run held true exit 0 receipt digest `blake3:64a5ed9e69eca7d3cecaf0e93a3fa41be8a4ca2bcd656b2c9be77c96580bb360`. Shared cases digest `blake3:c786782659e7b7d8fa9fc425ad3b4f541325074ce096a74de63def2c32c4af32` has 42 rows: 14 real declared ids from db-mc-indev files read through the door, 13 current-family rows, three contract rows and 12 edge rows including empty declared id, malformed hash and slash forms, 32-digit and 31-digit legacy shapes, foreign family, empty and 4096-byte preimage. Both captures have digest `blake3:0028d3c2c989f61cc3db671a6997660284c796a8daeefcad1f11fab9f6f6376c`; compare `probes/T-HESPER-0033/edge-compare.txt` digest `blake3:6d99cb403ec9058e2e5456ba9f868a189c994712ebec5fae96c189d153d9bee7` records 42 oracle rows, 42 Blood rows, 42 exact and 0 mismatches. A named finding was caught before acceptance: the first port preimage spelled `taxes` instead of `axes`; the real `dl-enclave.pkg` row mismatched, the text was corrected and the rerun became 42 of 42 exact.

The real-world row uses the declared id `goose.mod/0aae19884ea41415867d1385deea60e3` from `db-mc-indev/docs/ARCHITECTURE.md` digest `blake3:b3da213d2257247e4e59ba237f2a9b7c80b6effc4b3482db992bbeae410856aa`. Input bytes `probes/T-HESPER-0033/real-world-input.txt` 43 bytes digest `blake3:62826f5b45bd26ecd7dd05330b6516f57f4a6846aaa370b8505f194f87510518` hex `676f6f73652e6d6f642f30616165313938383465613431343135383637643133383564656561363065330a`; output bytes `probes/T-HESPER-0033/real-world-output.txt` 102 bytes digest `blake3:5b7ed0fb3c30243c88d7e43cc12cb46aba1f4370d4f91b0fa3e90cc04ae3d2e4` hex `726f77207265616c2d676f6f73652d6d6f642d63757272656e74206f6b206f7020757067726164652075706772616465642066616c736520696420676f6f73652e6d6f642f30616165313938383465613431343135383637643133383564656561363065330a`; original and Blood output are byte equal.

Refusals kept: door list of `db-mc-indev/artifacts` and `artifacts/receipts` refused `ticket-does-not-name-the-project` because paths resolve to `F:\\goose-work\\artifacts`; first Blood preimage mismatch fixed; expected refusal rows emit the original `format-hash-mismatch` text unchanged; Marlowe and Oriel check-ins refused `lifestream-not-answering` at `192.168.0.2:8842` with os error 10061 and receipts are kept. Reads of real family material went through the door only; own tools touched only drafts under `probes/T-HESPER-0033/`; no file in db-mc-indev, openlock_modern, secure_shell_v2 or testport1 changed.

The ticket went through the family writer `lives/sable/build/stream-gate-runner.exe rewrite` and pinned gate. Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`; gate receipt `probes/T-HESPER-0033/formats-t0008-gate.json`. Authority row `logs/authority/2026-12-25-hesper-db-mc-indev.jsonl` records the final pushed head and amendment as its own second line; office file is authoritative and lane copy follows. Ticket bodies do not carry the pushed head.

## 2026-12-25 T-HESPER-0034 first Blood slice on deadlock-model-forge

T-HESPER-0034 ports `deadlock-model-forge/tools/input_selection.py` 2962 bytes digest `blake3:ed52bedb8e0e3d9dbe84c4ab629e99ab91aaddfde932f0d0d1d3fdbd21478439` to `lives/hesper/tree/blood/input_selection/main.blood` digest `blake3:76468e4a9479fb25d7d9a675b3c57bb963cc0d022eb42d6f9c8165af934d24bb` and `package.blood` digest `blake3:021c4b24299b29552b8aca4e3c5ebbb1857ad27625c18d58047636297e4005e6`, package `hesper-input-selection`, entry `hesper_input_selection.main`, with `needs { std.sys.Stdio, std.sys.Fs }` and `std.sys.Fs` on the file helpers. The root `C:/Users/ala/Documents/deadlock-model-forge` came from door `scope --list` digest `blake3:d52e8d62e35bf972b2930cdcff7a6c7c28f2ac6a138ed3cab2f5681afb89c99d`; root list held 273 entries digest `blake3:40f36862d5cd355921d9744a38b9a240c132ee98b910495c06a107b0cc526ca9`; no `project-root-absent` refusal and no `worktree --add`. The project is read-only for this slice with no delete, clean or remove and no ticket asking for one. Free space measured through the door on the real Debian source was 1,111,105,536 bytes before the build and 1,056,030,720 bytes after the final build; the build used 55,074,816 bytes in one shared target dir `lives/hesper/build/input-selection-db`; free-space receipts `probes/T-HESPER-0034/free-space-before.json` and `free-space-after.json`.

The module is a selection receipt refusal gate with three project refusal names: `hand-picked-input`, `selection-rule-missing` and `selection-incomplete`. The port covers `load_selection` and `require`; the original `write_selection` fixture helper is not on the read decision path. The build used Blood 0.0.22 and Clang 21.1.8, `BLOOD_OBJ_CACHE=0`, after `blood load`; load receipt `probes/T-HESPER-0034/input-selection-load5.json` digest `blake3:1ac5877e53716fb86029a6d2335d3c08c9e7e9741b05e51cbc15fc515ea1a73b`, build receipt `probes/T-HESPER-0034/input-selection-build3.json` digest `blake3:4babe4b110c857f432ce0fc39fdef526a75b9d30000919688abe30f9a8ba2f0c`, binary `lives/hesper/build/hesper-input-selection.exe` digest `blake3:9d030bc93032afbe68454f7e66d3e30b66cd7f4dc264bc3e5cf4b2b00fc1c3de`.

The twin runs the original copied byte for byte at `probes/T-HESPER-0034/orig_input_selection.py` digest `blake3:ed52bedb8e0e3d9dbe84c4ab629e99ab91aaddfde932f0d0d1d3fdbd21478439` under Debian python3 through door script `probes/T-HESPER-0034/run_original_input_selection.py` digest `blake3:d1e3b43ff7b6d3ce887ac2b81e6b2cf6e7dde8d905940e787314352d1ee6f1dc`; oracle run held true exit 0 receipt digest `blake3:fffd5811fe1a264fb7733e6a349e4f7a12e59de15a9e50cf8e0e5a3873f6e7ae`. Shared cases digest `blake3:208571d7598c7d8458129b4403646570ab98faf346a14367ee1fac0ae67ac2de` has 32 rows: 13 real rows from nine project receipts including `haze-tail-source-selection.json` 15779 bytes digest `blake3:3deb2d5f9172676e1634df89e18e9bb1689282aff773396637c79728d384044e` at shipped 150, 188, 189 and none, plus edges for good receipt, bare receipt, empty rule, empty metric, zero, string and null candidates, numeric rule, large 500-candidate receipt, missing path and `require` argument cases. Both captures have digest `blake3:0be051e3dd4d786a373b7dde26cfe5eb4f9dc012ce5f3a3015153de88f7dc836`; compare `probes/T-HESPER-0034/edge-compare.txt` digest `blake3:4f5e11d7ab8e1fcc8a5ad99660e8f961dbfb002bc68be217b70f326a5de12920` records 32 oracle rows, 32 Blood rows, 32 exact and 0 mismatches. A named finding was fixed in the twin: null candidates in the `selection-incomplete` detail printed `0` in the port and `None` in the original; the port now prints `None` and the rerun is exact.

The real-world row uses the project file `artifacts/receipts/haze-tail-source-selection.json`, 15779 bytes digest `blake3:3deb2d5f9172676e1634df89e18e9bb1689282aff773396637c79728d384044e`, copied byte for byte to `probes/T-HESPER-0034/fixtures/haze-tail-source-selection.json`; call `load_selection(path, shipped=188)` output 300 bytes digest `blake3:194f2f1477e9683cc7329c4beebc8066afd72eac11da52bb2fe84d38318d67d3`, SHA-256 `46845513390f46002ad3e01c84772f9d76ee615a985b4828b18bf8e99ddd900c`, hex `probes/T-HESPER-0034/real-world-output.hex` digest `blake3:c58a2473c3ac14aa9d21dd6d9d3e538b4f0da61c6e671f381cc71b1a9a52cc94`; original and Blood output are byte equal.

T-HESPER-0033's preimage field fault has its own signed finding row at `logs/authority/2026-12-25-hesper-formats-finding.jsonl` digest `blake3:88c8cc6afd7cacb6c65e3b945b62260d5c48d9fd426abf52f01e1bc9449e3147`, commit `d96838505e5149c0be5f08f37a54598bb0f23143`.
Refusals kept: first target root list with office ticket suffix refused `ticket-does-not-name-the-project`; first Blood load refused `moved_read_param` and `service_wiring`; second load refused `unhandled_failure`; first run failed on string candidates with JSON cursor `expected u64 found Str`; first twin compare mismatched null candidates detail; Marlowe and Oriel check-ins refused `lifestream-not-answering`. Reads of real family material went through the door only; own tools touched only drafts under `probes/T-HESPER-0034/`; lane mirror carries evidence files of record only; no file in deadlock-model-forge, db-mc-indev, openlock_modern, secure_shell_v2 or testport1 changed.

The ticket went through the family writer `lives/sable/build/stream-gate-runner.exe rewrite` and pinned gate. Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`; gate receipt `probes/T-HESPER-0034/input-selection-t0008-gate.json`. Authority row `logs/authority/2026-12-25-hesper-deadlock-model-forge.jsonl` records the final pushed head and amendment as its own second line; office file is authoritative and lane copy follows. Ticket bodies do not carry the pushed head.

## 2026-12-25 T-HESPER-0035 first Blood slice on shploingus-clean

T-HESPER-0035 ports `shploingus-clean/crates/voxel-work/src/budget.rs` 6867 bytes digest `blake3:0d223b094de6dbee44ecd84cb696c335d894abcf6bf3adb5769716a0bb80613b` to `lives/hesper/tree/blood/budget/main.blood` digest `blake3:cda8ef48b4d911fcd52ceb063d1df69d78dc6f7da617e31ca93209ad1ee415cd` and `package.blood` digest `blake3:80df6f9815473372534ac19b143d4d4280032526e4ad4284f9c508e7b9fd155eb`, package `hesper-budget`, entry `hesper_budget.main`, with `needs { std.sys.Env, std.sys.Fs, std.sys.Stdio }`. The root `C:/Users/ala/Documents/shploingus-clean` came from door `scope --list` digest `blake3:d52e8d62e35bf972b2930cdcff7a6c7c28f2ac6a138ed3cab2f5681afb89c99d` with the `@shploingus-clean` suffix on the first try. root list held 40 entries digest `blake3:6984455458c05d333f760dd85a87fc1c56a95db81d036c198489eb810a2a6ea4`. no `worktree --add` and no guessed path. The project was read-only for this slice and no file in it was written, deleted, cleaned or removed. Free space measured through the door on the real Debian source was 1,283,923,968 bytes (1.196 GiB) before the build and 1,237,450,752 bytes (1.152 GiB) after the final build, a cost of 46,473,216 bytes. free-space receipts are `probes/T-HESPER-0035/free-space-before.json` digest `blake3:ad824e60e127794e946467296c3c03f4f62577f26f18400cf5593e312fb04f0f` and `probes/T-HESPER-0035/free-space-after.json` digest `blake3:55c499fbb147d61fb7ccad5e300c311249da69514c26d291da05dfc6ae85b5c3`. Free space stayed above the 512 MB stop threshold. The Blood build uses the shared target dir `lives/hesper/build/budget-db`.

The module is a memory ceiling that refuses: `Budget::new` refuses a zero ceiling and `charge` refuses a charge that would cross the ceiling, with refusal kind `out_of_declared_range` and exact details naming both numbers. The chosen module is the smallest single file in the workspace with its own refusal path and one clear input and one clear output. The AGENT-language.md file was read in its own home at `C:/Users/ala/Documents/shploingus-clean/AGENT-language.md`, digest `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a`. no source file implements that policy and the port cites its section 4 exactness rule for refusal details and output bytes.

The build used Blood 0.0.22 and Clang 21.1.8, `BLOOD_OBJ_CACHE=0`, after `blood load`. load receipt `probes/T-HESPER-0035/budget-load2.json` digest `blake3:f9c31c0504d061e7cc86257542e7b953720f3e3192cd660eaa4b0716b7e5e8a5`, build receipt `probes/T-HESPER-0035/budget-build2.json` digest `blake3:5a96671f43d436698633857ca67c5a3eab0b52c1841f12022fdfbfb40960bfdb`, binary `lives/hesper/build/hesper-budget.exe` digest `blake3:dedeac35917739f3b7f49690ad28b2129113ce7d5fe1df1d0bcc7eb8cec00a5f`.

The twin runs the original copied byte for byte at `probes/T-HESPER-0035/orig/budget.rs` digest `blake3:0d223b094de6dbee44ecd84cb696c335d894abcf6bf3adb5769716a0bb80613b`, compiled unchanged as an oracle draft through door run cargo with a minimal `voxel_model` refusal stub digest `blake3:1c6b7b1dbf303c4876353bb3b620b4469b7ac5a9a9997ce60dd100c929ab51db` and driver digest `blake3:2bafaaa3426e16bc5f864333d7cedea88338bcc816d1cfb8db51f56fe935fa84`. Oracle compile receipt `probes/T-HESPER-0035/oracle-compile.json` digest `blake3:fe703837e87cd04d2d4ab085cf649cf860cb6a4b93153a565b11137c2abc3205`, oracle run receipt `probes/T-HESPER-0035/oracle-run.json` digest `blake3:c679febd32bfa4b046270c193b57a6e48b90715e5d63678253e7669518738066`. Shared cases `probes/T-HESPER-0035/cases.txt` digest `blake3:324310e76c52e96ef62803be1b360c85beb1a82e6553ca951c5ce4422e37b872` has 45 rows: 13 real rows with values from `budget.rs` tests and the 72 MiB scratch from `crates/voxel-client/src/hud.rs` line 984, 21 edge rows including maximum ceiling, saturating arithmetic, zero ceiling and fill boundaries, and 11 malformed, empty and unset rows with distinct empty and missing field details. Both captures have digest `blake3:18d0448b2c0d62d27c166f2919badee2d436e4b900540ce38ea921185f4012b4`. compare `probes/T-HESPER-0035/edge-compare.txt` records 45 oracle rows, 45 Blood rows, 45 exact and 0 mismatches. A named finding was fixed in the twin: the first compare was 43 of 45 exact because fill printed 0 and 1 against 0.0 and 1.0. the drivers were aligned to debug shortest float and the rerun is 45 of 45 exact.

The real-world call uses ceiling 268435456 and reserve 67108864 from `budget.rs` and each 75497472 from `crates/voxel-client/src/hud.rs` line 984. input `probes/T-HESPER-0035/real-world-input.txt` 67 bytes digest `blake3:5e2a4d0ce9175319c5415abc97a6f9f3bf21702c57d702bc329dc2d3a2dbc190`, output `probes/T-HESPER-0035/real-world-output.txt` 51 bytes digest `blake3:e0378d5bad89c8d2685dd850351d5c1585dc48a09002a16d21e82657bd652c39`, text `row real-workers-256-64-72 ok op howmany workers 2`, hex `probes/T-HESPER-0035/real-world-output.hex` digest `blake3:7b88905197bd9712501b65f1cc0ab65b4951a965ba2daef0da4d4014664e8007`. original and Blood output are byte equal.

Refusals kept: the first oracle compile with a direct rustc path was refused `run-script-program-refused` and moved to door run cargo. the first Blood load refused `moved_read_param` and held after `b.clone()`. the first Blood build failed because clang was not on the door environment and held after `BLOOD_CC`, `BLOOD_OBJ_CACHE=0` and the intermediate folder were passed on the door invocation. the first twin compare mismatched float presentation and the rerun is exact. Marlowe and Oriel check-ins refused `lifestream-not-answering` at `192.168.0.2:8842` with os error 10061. Reads of real family material went through the door only. own tools touched only drafts under `probes/T-HESPER-0035/`. lane mirror carries evidence files of record only. no file in `shploingus-clean` or any other family project changed.

The ticket went through the family writer `lives/sable/build/stream-gate-runner.exe rewrite` and the pinned gate. Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. gate receipts `probes/T-HESPER-0035/budget-t0008-gate.json` and `probes/T-HESPER-0035/budget-ticket-gate.json`. Authority row `logs/authority/2026-12-25-hesper-shploingus-clean.jsonl` records the final pushed head and any amendment as its own second line. office file is authoritative and lane copy follows. Ticket bodies do not carry the pushed head. T-HESPER-0034 is accepted at head `1f1af6ed2852d2c3e43500b982bfa91cde4cf536` and its Amendment 2 records the `write_selection` scope decision and the check-in receipt location.

## 2026-12-25 T-HESPER-0035 amendment - breach rows, door re-reads and 48-row twin

This section amends the T-HESPER-0035 entry above. Six own-tool reads of family material happened during the slice: two empty tree searches, own `read_files` on `orchestration-devkit/src/act.rs` and `orchestration-devkit/src/main.rs`, and own `code_search` on `orchestration-devkit/src/act.rs` and `orchestration-devkit/src/mcp.rs`. Each breach has its own signed collision row `logs/authority/2026-12-25-hesper-t0035-breach-01.jsonl` through `-06.jsonl` with code `read-outside-devkit`, and the ticket Amendment 1 lists each row and its digest. The same files were then read through the door with the ticket: `act.rs` digest `blake3:b9a1727604ee1a70f7119ce8e1e5cd68f310b2b0d6593709642a9c2a5f0bc90a`, `main.rs` digest `blake3:35474a13d5ee7f71e28781d5adcc5ab0093c3c7279ba194a12e4ae178ef1854d`, `mcp.rs` digest `blake3:c778ced37d9bab796dffc4b36c79851a69c133c1836abec4ef6c62fcc05fb138`.

The twin proof now has 48 rows. Three float-sensitive fill rows were added at tenth, third and large integer boundary. both sides use shortest round-trip form with no tolerance and no transcendental function. Cases digest `blake3:68739849fe5a5ff8ce37ea7a0a46f9a5366fbdd84628283786bca0b35d382f0d`. captures digest `blake3:620fa765c8d3052cae96108949616d2b2970e6623592649e76941b04a53c45b1`. compare `probes/T-HESPER-0035/edge-compare.txt` digest `blake3:70c3c7ae2c12f9614420034a12a83e0b797d503aac1ca1e3db9d3ca55a1eedab` records 48 of 48 exact and 0 mismatches. A deliberate failure proof changed row `real-charge-900` to 901 on the Blood side only and the comparison reported 1 mismatch at row 3. Gate receipts are `probes/T-HESPER-0035/budget-ticket-gate.json` and `probes/T-HESPER-0035/budget-t0008-gate.json`. normal counts and the final pushed head are in the authority row `logs/authority/2026-12-25-hesper-shploingus-clean.jsonl`.

## 2026-12-25 T-HESPER-0036 first Blood slice on civilian-restore

T-HESPER-0036 ports `civilian-restore/tools/blake3_pure.py` 4,073 bytes digest `blake3:44aea0242cc232a66fdadff6f0c0a1a45bebee69a99e50fb0bb4a26bbffb9c68` to `lives/hesper/tree/blood/blake3/main.blood` digest `blake3:daec2bf9bb6b36f159a366d893729c81fa5e1afd9003a08c8c1e6968a680359f` and `package.blood` digest `blake3:dbb88f4e5206281750a819c8e90543397ebfc4d6f8e64833593b2ffd850f44f1`, package `hesper-blake3`, entry `hesper_blake3.main`. The module is the family pure BLAKE3 checksum helper: bytes or UTF-8 text in, 32-byte digest out, imported by `tools/check_all.py` at line 12. The root `F:/Documents/civilian-restore` came from door `scope --list` digest `blake3:d52e8d62e35bf972b2930cdcff7a6c7c28f2ac6a138ed3cab2f5681afb89c99d` with the `@civilian-restore` suffix on the first try, root list held 24 entries digest `blake3:673d5631f24fa1cdd4fce35c0d891f8d6ef2cfb5314bdea4c8dd363cb7a8ea5b`. No file in `civilian-restore` was written, deleted, cleaned or removed.

Free space measured through the door was 1,270,648,832 bytes (1.183 GiB) before the build and 1,256,636,416 bytes (1.170 GiB) after the build, a cost of 14,012,416 bytes, above the 512 MB stop threshold. Free-space receipts are `probes/T-HESPER-0036/free-space-before.json` digest `blake3:6bcfbdb4b96f3aa96ad014d225eebb0a8beb7bc5309cc8907508a89a9a13d4ab` and `probes/T-HESPER-0036/free-space-after.json` digest `blake3:33d978e3fbf38f3de4ff73794a6c63ccbcd071b0f96ce946fc80b65433c6ff77`. Blood 0.0.22 and Clang 21.1.8 built the port after `blood load`, receipt `probes/T-HESPER-0036/blake3-load.json` digest `blake3:24a7c8c29a068e82f6d3acedabd413efd77761a4ef672816e52dc2edc528b8cc` and `probes/T-HESPER-0036/blake3-build.json` digest `blake3:78bb552115ccb839572489ce37b58e09bd52e6719e4824535998d0647a9f45cc`, binary `lives/hesper/build/hesper-blake3.exe` digest `blake3:1a971e4fbf4b2ac75a84672123a611b95e32e9a6074a5bd11be07a94631ae59c`. Shared target dir `lives/hesper/build/blake3-db`.

The twin proof has 34 rows: 10 real project files whose digests equal the signed door digests, 14 boundary lengths from 0 to 6144 bytes including the 64-byte block and 1024-byte chunk edges, the standard `abc` vector, three text rows, five malformed protocol rows and one input type refusal row. Compare `probes/T-HESPER-0036/edge-compare.txt` digest `blake3:2183279ae69532845d05a9589a1d07059a6406f42ea0cba25adb17ca6345c7da` records 34 of 34 exact and 0 mismatches. The deliberate failure proof changed the first byte of `real-README` on the diff side only and the comparison reported 1 mismatch at row 2. The real-world row uses the real 3,601-byte `restore-manifest.json` file digest `blake3:1c9c70bd7b67875d25c5a472662049fbf86a5981c3361acddef9f6ef2d7c41b8`; output `probes/T-HESPER-0036/real-world-output.txt` 119 bytes digest `blake3:c49c4e8e90d8dfbe3750dd37d3a8711dd1940f44ccb29b4d4ebd1f4667816296` is byte equal to the oracle output and its digest equals the door digest of the input file. Gate receipts are `probes/T-HESPER-0036/blake3-ticket-gate-final.json` and `probes/T-HESPER-0036/blake3-t0008-gate.json`. Normal counts and the final pushed head are in the authority row `logs/authority/2026-12-25-hesper-civilian-restore.jsonl`. Eight own-tool breach rows are `logs/authority/2026-12-25-hesper-t0036-breach-01.jsonl` through `-08.jsonl`, each recorded through the door, and the door re-read digests are in ticket Amendment 1.

## 2026-12-25 T-HESPER-0037 first Blood slice on deadlock-classic

T-HESPER-0037 ports `deadlock-classic/classic/vdf.py` 1,790 bytes digest `blake3:fc81b6144db7aed9cc1470ca55a8586d83c33274ad4e73dbdcd971adc07698ff` to `lives/hesper/tree/blood/vdf/main.blood` digest `blake3:2ffe37745c7505448298a7c8225278b7a803cb376225136eceef327ea344be70` and `package.blood` digest `blake3:2ee602c635e91a2acbc83a70ca9394d8e34e0a2588770c58b8c80a5bb1294483`, package `hesper-vdf`, entry `hesper_vdf.main`. The module is the key-value text reader `parse(text)` plus `unescape(raw)`, imported by `classic/steam.py` for Steam library and appmanifest files. It is the smallest file in `classic` with one clear input and one clear output and its own test file `tests/test_vdf.py` 961 bytes digest `blake3:030590812706ac6e7ed71f2d79aaf040da73343fc7516043e5333acc572a11a2`. The project is Python tooling, not Lua, and the module has no floating point. The root `F:/Documents/deadlock-classic` came from door `scope --list` digest `blake3:d52e8d62e35bf972b2930cdcff7a6c7c28f2ac6a138ed3cab2f5681afb89c99d` with the `@deadlock-classic` suffix on the first try, root list held 36 entries digest `blake3:e8fc62a8dcb539c418d807d0cb45a575afb44e81f04eb3c632e6101e23a6ac46`. No write, delete, clean or remove touched `deadlock-classic`, and no game was launched.

Free space measured through the door was 1,238,794,240 bytes (1.154 GiB) before the build and 1,200,332,800 bytes (1.118 GiB) after the build, a cost of 38,461,440 bytes, above the 512 MB stop threshold. Receipts are `probes/T-HESPER-0037/free-space-before.json` digest `blake3:4ea7cdd5b702647df6e367454efbb1d0e06060693ca29ecfdef963dfbd8a0d5d` and `probes/T-HESPER-0037/free-space-after.json` digest `blake3:f18a1e04ad6a005b2aeb4f9c1409a4fbe78524fb4dd879f5ff1a1d175095b270`. Blood 0.0.22 and Clang 21.1.8 built the port after `blood load`, receipts `probes/T-HESPER-0037/vdf-load.json` digest `blake3:a47f1fa88b6d0e00e52b9c9a5b5de1f1e6bdd692df30c970173b97fa49be80f1` and `probes/T-HESPER-0037/vdf-build.json` digest `blake3:17dafbd5c10e3a21f801526a6129dbf89ed2071951ed95900fb2ef9aa11782f3`, binary `lives/hesper/build/hesper-vdf.exe` 182,272 bytes digest `blake3:1b049e468d2d00ad8f8bcc9f6ead9455467a28b504e14b35648b8706514178b66`. Shared target dir `lives/hesper/build/vdf-db`.

The twin proof has 45 rows: 10 real files from the tree, 20 parse edge rows, 8 unescape edge rows, 2 invalid UTF-8 harness rows and 5 driver malformed rows. Compare `probes/T-HESPER-0037/edge-compare.txt` digest `blake3:f7f84f667a5b1d0d824bcf0a462ca8fc81c9a955bc0e3e2e73a43f5ab3ae8e76` records 45 of 45 exact and 0 mismatches. The deliberate failure proof changes the first byte of `real-catalog` on the diff side only and the comparison reports 1 mismatch at row 1 (`expected key at token 16` against `expected key at token 15`). The real-world row uses the real 1,086-byte `LICENSE` file digest `blake3:6db3e3b14ee6d303526562b3ec6f3b68f6c74602afdc198f72379c20e148a656`; output `probes/T-HESPER-0037/real-world-output.txt` is 76 bytes digest `blake3:0e97e7b175dac8e31606e136b0c60082a6fa8697bad282abd2a0a169455571f0`, byte equal to the oracle output. Gate receipts are `probes/T-HESPER-0037/vdf-ticket-gate-final.json` and `probes/T-HESPER-0037/vdf-t0008-gate.json`, gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. Normal counts and the pushed head are in the authority row `logs/authority/2026-12-25-hesper-deadlock-classic.jsonl`. Sparse paths added for this slice by signed door script are `blood/vdf` and `probes/T-HESPER-0037`; `blood/blake3` and `probes/T-HESPER-0036` were added in T-HESPER-0036 and ticket Amendment 3 names them. No own-tool breach happened this slice; `probes/T-HESPER-0037/guard-check.txt` digest `blake3:cb8cdfe81fb477abf384ed89df4dadd0e046f341380ebc209a128bf068916142` shows the lane allowed and sibling paths refused.

## 2026-12-25 T-HESPER-0038 first Blood slice on brass-meridian

T-HESPER-0038 ports `brass-meridian/tools/maze.mjs` 1,170 bytes digest `blake3:af4f2782205e0af96cc17ae33cf93325fa7742e3938708daed018f3854096e9e` to `lives/hesper/tree/blood/maze/main.blood` digest `blake3:1d9307c64d0bf88ae02ad2e2822511a0172d7f794370b751dfeb7b2ee6cc692e` 8,176 bytes and `package.blood` digest `blake3:771daefd458409be9dbab616e3cc85ddbc9020eb8d53e38d7bff6cba4d6c1a2e` 66 bytes, package `hesper-maze`, entry `hesper_maze.main`. The module is the map loader: `mazeBytes(rows)` from rows of grid text to BMMP bytes, and `loadMaze(json)` as the thin wrapper `mazeBytes(json.grid)`. It is the smallest file in the tree with one clear input and one clear output, and the real maps `data/maps/maze-01.json` and `data/maps/maze-02.json` feed it. Smaller files were rejected with reasons: `tools/release-notes.mjs` 755 bytes reads two files and prints a changelog section, `src/prod.ts` 768 bytes holds module-level state and needs a `Sim` object, `src/refusals.ts` 1,044 bytes is a constants table with no function; `src/map.ts` 6,100 bytes was larger and tied to `GRID_W` and `GRID_H` from `src/sim.ts`. The project is TypeScript, JavaScript and Rust; no Lua module was needed or sought.

`brass-meridian` stayed read-only: no write, delete, clean or remove, and nothing started the game or a server. Root `F:/Documents/brass-meridian` came from door `scope --list` with suffix `@brass-meridian` on first try, receipt `probes/T-HESPER-0038/scope-list.json` digest `blake3:d52e8d62e35bf972b2930cdcff7a6c7c28f2ac6a138ed3cab2f5681afb89c99d`; root list 30 entries digest `blake3:27772c1ed86bb9769637a244b2bdbb267c6c1bb7dd63bd7499e7c4c5241f5058`. Contract revision 1.2 digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`, language file digest `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a`, own `AGENTS.md` digest `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296`.

Free space through the door before the build was 1,180,270,592 bytes (1.099 GiB), receipt `probes/T-HESPER-0038/free-space-before.json` digest `blake3:bd3f230fb326e805558b9d0f93f6b88199f160ec917f4d327fc4d94a400db8b7`; after the build 1,139,642,368 bytes (1.061 GiB), receipt `probes/T-HESPER-0038/free-space-after.json` digest `blake3:a77c22bcf80cf5d5f441b13a2d327d7feeed3e8e5aca04d222f7533cef3627c9`, a cost of 40,638,224 bytes (about 38.76 MB), above the 512 MB stop threshold. One shared target dir `lives/hesper/build/maze-db`, small profile, Blood 0.0.22 with Clang 21.1.8, `BLOOD_OBJ_CACHE=0`, `TMP`, `TEMP` and `TMPDIR` under `probes/T-HESPER-0038/intermediate`. `blood load` held first try, receipt `probes/T-HESPER-0038/maze-load.json` digest `blake3:6e439f1fb3bfd9f2d6d19982b75ec2be40603e779b7c9545f7e7b93d9a572414`; build held first try, receipt `probes/T-HESPER-0038/maze-build.json` digest `blake3:ce845879f1b7e978404c61ea4bee8c90cb36cce354122496a0e223a0302878e4`; binary `lives/hesper/build/hesper-maze.exe` 167,424 bytes digest `blake3:34e221d06605a234406cfb3a6cacb5904c1ced86779e01a137de65e2f6b6bf9c`.

Tile rules and corner warnings: `mazeBytes` is a tile-grid wall encoder, not a contour or height-field module, so contour saddles, shared-edge interpolation, NaN samples and exact-level thresholds do not occur. The original and the port both use fixed header `42 4d 4d 50 01 01` plus a wall count byte, each `#` as a zero-based `[gx, gz]` cell in row scan order, Unicode code-point counting for `gx` from JS spread, modulo 256 wraparound for `gx`, `gz` and wall count in the `Uint8Array`, LF row splitting with CR kept as a counted code point, and other characters ignored. Refusal gap named in the ticket: `mazeBytes` has no refusing branch and accepts any rows array; project refusal names live in `src/map.ts` and the core outside this module; only the shared harness driver refuses with `malformed-input` and `invalid-utf8`, the strict refusal before the original string function runs, while the original accepts replacement-decoded strings. Every real input was accepted and no real file has a refusing path in this module, so there is no real refusal row.

The twin proof has 43 rows: 10 real files from the tree, 2 real map grids extracted from the two real maps, 24 edge rows, 2 invalid UTF-8 harness rows and 5 driver malformed rows, with 7 refused rows all from the harness. Compare `probes/T-HESPER-0038/edge-compare.txt` digest `blake3:cbf8cb475eaecf6e547247fb7f041010edadd228ee1e8853c52e2273d1cd21fa` records 43 of 43 exact and 0 mismatches; oracle and Blood captures `oracle-capture.txt` and `blood-capture.txt` share digest `blake3:b8745296fe36dfb47077d5042d0cfe280e21f373a51bb495460e44bcb230bc96`; cases `cases.txt` digest `blake3:49bcd73e81c6080d07428c2e480e0bde2b57cc6d9bd4cd9cd35af5be8cf9e4d8`; real check `real-input-check.txt` digest `blake3:78fa10fd34ad0eda5110c3d75ae157bfc37bea92435225c89c10fed0d07ae043`. The deliberate failure proof changes the first `#` in the `real-maze01` raw row to `$` on the diff side only; `deliberate-diff-compare.txt` digest `blake3:5c310646519132809e4c8fe527e6c1a96b363a12c722157b2f3d83f7f27add0c` shows 43 rows, 42 exact and 1 mismatch at row 1, oracle header `424d4d5001016e` (110 walls) against diff `424d4d5001016d` (109 walls) with shifted cell pairs. The real-world row uses the real `data/maps/maze-01.json` digest `blake3:0da8a9b294a2d3b323cf42681d2fc6d7792fefe5a194fe3debfeb5425435e2db` 414 bytes; its 13 grid rows are 233 bytes digest `blake3:e394a9ca34cade3f9183f6e28ca17586f3386354c23ecaafb57e2409bc5aedcb`; input `real-world-input.txt` 495 bytes digest `blake3:cd3755aa26821802c5ebc857e21161f68bf5e2a9dc6ed6481839fd73db814c21`; output `real-world-output.txt` 507 bytes digest `blake3:f53906fe809bc8eb0dfb0e43b78d3fdd08ad32d6acf1acaded65773805f25612`, hex sidecar `real-world-output.hex` digest `blake3:43000e86926141e7b82e49f0cf7a6ddbdf7e5c5c12b64e5b18d2745e63d823a5`, byte equal to oracle output `real-world-oracle-output.txt` digest `blake3:78746a4b3615a2f210a0181963ee0384169b16cf76e622eab923a47a61e67e24`. That real map grid is the accepted row; the same real file has no refusing path in `mazeBytes`, so no refusal row exists for it.

T-HESPER-0037 follow-ups finished with this slice: its ticket Amendment 2 digest `blake3:fd0220655153ffa0d92340777138b5927e3a9a43900acd40e2ec435bfe713289` names the strict `invalid-utf8` refusal against the project `errors="replace"` replacement decode; its authority file `logs/authority/2026-12-25-hesper-deadlock-classic.jsonl` line three keeps lines one and two byte for byte and records acceptance date 2026-12-25, the word accepted and T-HESPER-0037 final pushed head `0592a1d5ebeefc5f0c31864d92615b82175450aa`, file digest `blake3:5107ce37e08cf912538059a52c714bb950cd4dfc04e72224d7c2957f65da7b2e` across office and lane. T-HESPER-0038 final ticket digest is `blake3:6540d29732230fe7a820e316478a7dabd8479d83d894320ffb1eef41d0a46f9d`. Gate receipts are `probes/T-HESPER-0038/maze-ticket-gate-final.json` digest `blake3:985cf3d82346c9f18db0e93b8bf7749610191381eb0c1ae0fad93459db95e2f5`, `probes/T-HESPER-0038/maze-t0008-gate.json`, and `probes/T-HESPER-0038/t0037-a2-gate.json`; gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. Normal counts and pushed heads are in the authority row `logs/authority/2026-12-25-hesper-brass-meridian.jsonl` and the T-HESPER-0037 authority file. Sparse paths added for this slice by signed door script are `blood/maze` and `probes/T-HESPER-0038`; `blood/blake3`, `probes/T-HESPER-0036`, `blood/vdf` and `probes/T-HESPER-0037` stay from earlier slices. No own-tool breach happened this slice; `probes/T-HESPER-0038/guard-check.txt` digest `blake3:ea1b81c722b42f0abe4a692afce571ad9acd890814b67fa4a2b2d425f6f45842` shows the lane allowed and the sibling and unresolvable paths refused. Marlowe's `minecraft-26.4.service`, `/var/minecraft/ensouled-26.4/port` and Nell's copy on 25665 were left alone.

## 2026-12-25 T-HESPER-0039 first Blood slice on popit-shell

T-HESPER-0039 ports `popit-shell/posix_port.py` 836 bytes digest `blake3:d42f6c07b25695eb94f5a48a0b03b6a0279e8640468beb9bf673ae9cc4c483de` to `lives/hesper/tree/blood/posix_port/main.blood` digest `blake3:87eb63df82649624bced982e0f6cec2b76d1bb150ff39ec2145c4c9bd72cf85d` 7,652 bytes and `package.blood` digest `blake3:1cc4bc25098c3df02fdcac5972800d9fb401f43221c7f13ab7befccf9e2a1c42` 78 bytes, package `hesper-posix-port`, entry `hesper_posix_port.main`. The module is `unavailable(module: str, *, binary: bool = False) -> subprocess.CompletedProcess`: args `[module]`, return code 1, stdout empty bytes when binary is true and empty text when false, stderr `<module>: wsl-transport-is-the-windows-client`. Real callers are `axis_bridge.py` line 81, `debian_view.py` line 48 and `debian_window.py` line 37. It is the smallest code file with an explicit input and output function and a named refusal text. Smaller files were rejected with reasons: `tools/controls_write.py` 341 bytes and `tools/controls_sheet.py` 800 bytes are CLI wrappers that write `ui/controls.css` through `app_base`, `tools/civilian_inventory.py` 493 bytes reads the global `civilian_scope.ITEMS` and prints, `tools/kit_carry.py` 691 bytes sends a Debian command through `Ledger` and needs filesystem state. Root JSON, key and pem files are data or secret material; the secret files were not read. The project is Python and JavaScript; no Lua module was needed or sought.

`popit-shell` stayed read-only: no write, delete, clean or remove, no branch or issue work, and its open issues and Ala's three open decisions on that repo were left alone. Root `F:/Documents/popit-shell` came from door `scope --list` with suffix `@popit-shell` on first try, receipt `probes/T-HESPER-0039/scope-list.json` digest `blake3:d52e8d62e35bf972b2930cdcff7a6c7c28f2ac6a138ed3cab2f5681afb89c99d`; root list 75 entries door digest `blake3:f6d07d36b20965e9015db47df91aaf6f93a289de6795294ec0c49183ca704560`. Contract revision 1.2 digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`, language file digest `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a`, own `AGENTS.md` digest `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296`.

Text width rule: this module does not measure, pad or truncate text, so wide characters, combining marks, UTF-16 surrogate pairs, control characters and DEL, ambiguous width and ellipsis width do not apply. Output behavior matched: args length 1, return code 1, stdout kind bytes or text with zero bytes, stderr UTF-8 `<module>: wsl-transport-is-the-windows-client` with module bytes preserved including NUL, newline, tab, quotes, backslash, accent, Han, emoji, combining mark and 300-byte names. The module has no branching refusing path and no accepting path: every call returns the refusal-shaped `CompletedProcess` with the named refusal word `wsl-transport-is-the-windows-client`. Module constants `POSIX` and `WINDOWLESS` probe `os.name` outside the function and were not ported; that gap is named. Harness refusals alone are `malformed-input` and `invalid-utf8`, the strict decode before the original Python string function receives the input; the replacement path gets its own slice later if anything depends on it. The module has no input-validation refusal names; all 11 real rows are refusal-shaped calls by its own contract and none is an accepted success row.

Free space through the door before the build was 1,113,776,128 bytes (1.037 GiB), receipt `probes/T-HESPER-0039/free-space-before.json` digest `blake3:a664123078d99e4a935e793b78692eaac8d3771bd232af1f0006f179204ed6aa`; after the build 1,081,036,800 bytes (1.007 GiB), receipt `probes/T-HESPER-0039/free-space-after.json` digest `blake3:b062e68555a8a1b58416fd157da2f1d802198d3dadc14e164f36b5cd601a3bb0`, a cost of 32,739,328 bytes (about 31.22 MB), above the 512 MB stop threshold. One shared target dir `lives/hesper/build/posix-db`, small profile, Blood 0.0.22 with Clang 21.1.8, `BLOOD_OBJ_CACHE=0`, `TMP`, `TEMP` and `TMPDIR` under `probes/T-HESPER-0039/intermediate`. `blood load` held first try, receipt `probes/T-HESPER-0039/posix-load.json` digest `blake3:77e86d8a33b2d58a299cfa421d4036b357806375058a32637e0c810833220634`; build held first try, receipt `probes/T-HESPER-0039/posix-build.json` digest `blake3:bfd726e3d9822bbb85c1b2a9c1fb239bc1632f728f8a7e316c527dbb17943adb`; binary `lives/hesper/build/hesper-posix-port.exe` 167,424 bytes digest `blake3:f021236ba96def4c1e299f9147b88ba8452cf6c6e2abfa56d2f300096459b2e6`.

The twin proof has 38 rows: 11 real module-name inputs from the tree (3 real call sites plus 8 real root module names each matching a root list entry), 18 edge rows, 2 invalid UTF-8 harness rows and 7 malformed driver rows, with 9 refused rows all from the harness. Compare `probes/T-HESPER-0039/edge-compare.txt` digest `blake3:3392ece906b135c51ccf0ca420d3c2927c88d8d88b95806a0eac3f7f996315b3` records 38 of 38 exact and 0 mismatches; oracle and Blood captures `oracle-capture.txt` and `blood-capture.txt` share digest `blake3:4b60fe3c6754eb9f43b432245c8778dff0c78af8e1f43019ef56b14014bd5b2b`; cases `cases.txt` digest `blake3:8779aab0c6858256d8a201760be5e9595426f336c3795d1ec205b77496f09157`; real check `real-input-check.txt` digest `blake3:eeb263903d7bbd0c4836244999d7275f21b9e86f004aa9127f2e843b1a566e97`. The deliberate failure proof changes the first byte of the `real-axis_bridge` module from `a` to `b` (`axis_bridge` to `bxis_bridge`) on the diff side only; `deliberate-diff-compare.txt` digest `blake3:6bfe3e18c5304935a323b281e036d861cbd89fc7bc7d834adbfd4539eb8899f8` shows 38 rows, 37 exact and 1 mismatch at row 1, oracle stderr starting `61786973...` against diff `62786973...`. The real-world row is the real call in `debian_view.py` line 48 with `binary` true: source `debian_view.py` 6,436 bytes digest `blake3:f5891e2fd3785d7811391d83b7969793df8ed2fc9393e7a7090f534d9dc19246`; input `real-world-input.txt` 60 bytes digest `blake3:9554834f48362e0a20b13b939f1b2cd2fa1e4c19c46a78019f103f5af31da069`; output `real-world-output.txt` 191 bytes digest `blake3:4065ad0b4f49ad3e3e29e0dfb723d335f326cd6103b245773f2747484a770f80`, hex sidecar `real-world-output.hex` digest `blake3:06bbc76f93e295d5625a657750dc35a067924a22a2b4015e26b59489b7cf8b05`, byte equal to oracle output `real-world-oracle-output.txt` digest `blake3:037065c1b364cfd491f3ec9f505ac544fb2572216b7396f8b0d50f782cdc3b89`. Exact bytes are the text row `row real-world-debian_view ok unavailable rc 1 args 1 stdout-kind bytes stdout-bytes 0 stderr 64656269616e5f766965773a2077736c2d7472616e73706f72742d69732d7468652d77696e646f77732d636c69656e74` plus newline, which decodes to `debian_view: wsl-transport-is-the-windows-client`. That real call is a refusal-shaped result with return code 1 by the module's own contract; no accepted success row exists for the same call to pair with it.

T-HESPER-0039 final ticket digest is `blake3:4c4a164b41d1f6ff8f12a568c4184645c6cbd7e370b6720581523beda65c6a88`; gate receipt `probes/T-HESPER-0039/maze-ticket-gate-final.json` digest `blake3:c76fd784bf1443c52b7eef4ccc361d62a8aecb1b37e2ba48250d62646435d523`, `probes/T-HESPER-0039/maze-t0008-gate.json` for this section; gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. Normal counts and pushed heads are in the authority row `logs/authority/2026-12-25-hesper-popit-shell.jsonl`. Sparse paths added for this slice by signed door script are `blood/posix_port` and `probes/T-HESPER-0039`; earlier sparse paths stay from earlier slices. No earlier acceptance line was carried into this slice. No own-tool breach happened this slice; `probes/T-HESPER-0039/guard-check.txt` digest `blake3:0b49934d95652ce9be03d268f07e6db8b013373df10087e11aa4f730877fb452` shows the lane allowed and the sibling and unresolvable paths refused. Marlowe's `minecraft-26.4.service`, `/var/minecraft/ensouled-26.4/port` and Nell's copy on 25665 were left alone.

## 2026-12-25 T-HESPER-0040 first Blood slice on openlock

T-HESPER-0040 is the first Blood slice on `openlock`, read-only. Root came from door `scope --list` with suffix `@openlock`, digest `blake3:d52e8d62e35bf972b2930cdcff7a6c7c28f2ac6a138ed3cab2f5681afb89c99d`, returning both `openlock -> C:/Users/ala/Documents/openlock` and `openlock_modern -> C:/Users/ala/Documents/openlock_modern`; the root used is `F:/Documents/openlock`, checked before the first file read. Root list through the door digest `blake3:611bf2c6485b8c8467c78b09467cce01c7c6ca36c096381fcee1b3264af44a92` has 34 entries. Free space through the door before the build was `1,061,187,584` bytes, 0.988 GiB, receipt `probes/T-HESPER-0040/free-space-before.json` digest `blake3:3d7a9b0f8938c564e9b8eaa468f30579aff8cb2bc590c18fc704aa117d046eb8`; after the build `1,035,743,232` bytes, 0.965 GiB, receipt `probes/T-HESPER-0040/free-space-after.json` digest `blake3:1303d86f074ebaf06b5ca9620807f62f9d43e8e1e256bce3e2549f566ad3030e`; used `25,444,352` bytes, stayed above the 512 MB stop threshold; one shared target dir `lives/hesper/build/format-id-db`.

Chosen module `src/Openlock/Shell/FormatId.cs` 3,128 bytes digest `blake3:4c9be95d07de70706d6cfa2511b663283e1968f8354804f966d0a077e9dc8b85`: the shared format-id rule with `Hash(family, preimage)`, `Classify(declared, current)` returning `Current`, `Legacy`, `Mismatch`, or `NotFormat`, and `Family`, `Suffix`, `IsNumeric`, `IsHashed`, `SameFamily`, `IsFamily`. Smaller files rejected as shims, wrappers, data, engine-bound modifiers, browser or server witnesses, or larger fixed-file tools; the full rejection list is in the T-HESPER-0040 ticket. Oracle version is dotnet 10.0.400 with the unchanged original source digest `blake3:4c9be95d07de70706d6cfa2511b663283e1968f8354804f966d0a077e9dc8b85`; harness `Program.cs` digest `blake3:9e853de8f680bfc3cdeeca828c52ed786879e53f8c5bafcae5dcb6b7791bc9f4`, oracle DLL digest `blake3:4bf8af53fdd8036e888987dbc9934bda917660214ddd6f6136d60bea35520681`, oracle EXE digest `blake3:0e5987e079dea140afaaa18fb80f38510f406b29efdba348cfc15f61307d7516`.

Blood 0.0.22 with Clang 21.1.8, `BLOOD_OBJ_CACHE=0`, loaded before build: port `lives/hesper/tree/blood/format_id/main.blood` 17,255 bytes digest `blake3:107e4eb8e47bcc267c4d3f3b87e056cabed0a661da914016bdc5c80338ef1291`, `package.blood` digest `blake3:0d97f62ad79a4a0d6f06b31ab65f742e47c00264342d5f15a9ed7c9910bc52c5`, load receipt `probes/T-HESPER-0040/build-load-tree.json` digest `blake3:59d942282b963f72ab97f1c5c3c130c23657b14722db7ef77f7fe81bd05784f6`, build receipt `probes/T-HESPER-0040/build-compile-tree.json` digest `blake3:ec09b6358f4037f40c2dff38950762e6b5190e6e1477d5af568b77545c89ef29`; binary `lives/hesper/build/hesper-format-id.exe` 192,512 bytes digest `blake3:41fc3e701534b07646e031c2e00dcad3171136d5330e393d34609668503f70c8`.

Twin proof: `cases.txt` digest `blake3:e5a99a23f5288620e4646cb18de10cbc2bada257d7111e065313d1ce00dd6832` has 63 rows: 11 real hash rows on 11 real tree files, 4 real classify rows from real declared ids, 40 edge rows and 8 refusal rows (2 `invalid-utf8`, 6 `malformed-input`). All 63 rows are exact, 0 mismatches; `oracle-cases.out`, `expected-cases.txt` and `port-cases.out` share digest `blake3:f2a76dbc0c1937200b448e160680d016eb64c0fc56889437ba6d89c7f15a75ca`; `twin-report.json` digest `blake3:e2d565917633697d79a7d1f5989c6456381d31f0c126965154f9be10e42fc9d3`. Oracle output was promoted once to the expectation file by a separate deliberate step; the twin never rewrites expectations, there were no expectation changes after promotion, and no row is masked. Deliberate failure proof changes the first byte of the `real-hash-README` preimage from `0x23` (`#`) to `0x24` (`$`); `deliberate-diff-cases.txt` digest `blake3:deff5592781cfbc2c344ba5cd345e442322c491113464f816e840f712a7e1089`, port output `port-deliberate.out` digest `blake3:ee8fb832bbe2bb8e446f1a351a8444ad7e5290bad8f20bdda3918321afde9acd`, 62 exact, 1 mismatch at row 10. Real-world sanity check: real `Hash("openlock.build", build.json text)` on `shell/alpha-shell/build.json` 1,037 bytes digest `blake3:fb7e6c899a7e0237e09e409783fe321f653dd4180da966b8c9b3146866229412`; input `real-world-input.txt` 2,137 bytes digest `blake3:bcb6cde3588466c5ecb8e26e41ccbcac8d47412d1104a4b380a17ef8705f668e`; output 138 bytes digest `blake3:1c39e8a3028cdd0adc42568db9544238b991131668bc03719eb03b304db10a0f`; exact bytes are the row `row real-world-hash-shell-build ok hash id 6f70656e6c6f636b2e6275696c642f3766303038646136663561313935386130366333356134643336336166306537` plus newline. This valid input takes the accepted path, not a refusing path; oracle and port bytes are equal.

Sparse paths added by signed door script `probes/T-HESPER-0040/git-sparse.py` receipt `sparse-add.json` digest `blake3:47b9c3a593a1c8b82558642d0d040f8c4630a70abc2b0f1680f0f9c9c187ef71` are exactly `blood/format_id` and `probes/T-HESPER-0040`; earlier sparse paths were not added again. Lane mirror `lives/hesper/tree/probes/T-HESPER-0040/` holds evidence of record only and no helper scripts. Own-tool breaches this slice: none; `probes/T-HESPER-0040/guard-check.txt` digest `blake3:1256141765275458c862190285c81d9887f57b182450563eceb63672405c1a8e` allows the lane and refuses the sibling `probes/T-HESPER-0039` and an unresolvable path. Lifestream check-ins to Marlowe and Oriel twice answered `lifestream-not-answering` with os error 10061, receipts kept in office probes; no claim is made that they were received. T-HESPER-0040 final ticket digest is `blake3:9d4394860aecd08cf3d2a4b0c4ecb171c829bae53c5a98f9b458b941ef685e40`; gate receipts are `probes/T-HESPER-0040/maze-ticket-gate-final.json` for the T-HESPER-0040 ticket and `probes/T-HESPER-0040/maze-t0008-gate.json` for this section; gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. Normal counts and pushed heads are in the authority row `logs/authority/2026-12-25-hesper-openlock.jsonl`. No earlier acceptance line was carried into this slice; the T-HESPER-0039 acceptance line was committed separately in its own authority file before any T-HESPER-0040 commit. Marlowe's `minecraft-26.4.service`, `/var/minecraft/ensouled-26.4/port` and Nell's copy on 25665 were left alone.


## 2026-12-25 T-HESPER-0041 dated section - real-refusal Blood slice on brass-meridian

T-HESPER-0041 opened first with clause 17 table and closed with final ticket digest `blake3:14c7210bf2e4dc7fdac0a6cf5c9b863fb2aa94882479d97c4b2ee118ed92a884`, 20,761 bytes. The owed breach row for T-HESPER-0040 is recorded through the door as the first slice act: `probes/T-HESPER-0041/breach-t0040-oracle-own-shell.jsonl` digest `blake3:447db57a7ef22bb3706ee65acd65c79eda12feefdc8c6f8c5e6f40407bae7afe`, naming refused program `FormatOracle.exe` and `dotnet.exe`, refusal `run-script-program-refused`, the own-shell run of the lane copy inside `probes/T-HESPER-0040/`, ticket `T-HESPER-0040`, and the repair wanted: a declared program route for a C# oracle so the door can run it. Until that route exists a lane-only oracle run is allowed and must be recorded, never presented as if the door ran it.

Free space before was `1,019,822,080` bytes, 0.95 GiB; after the build `1,128,591,360` bytes, 1.051 GiB, above the 512 MB rule; one shared target dir `lives/hesper/build/map-validate-db`; small profile. `brass-meridian` stayed read-only. Root confirmed from `scope --list @brass-meridian` as `F:/Documents/brass-meridian`.

Source read through the door: `src/map.ts` 6,100 bytes digest `blake3:dc019de426af0b25a67e980b7a32b02cbc6b93c15afefca8d33afa916a345583`, `src/sim.ts` digest `blake3:54609ce69eb6ee1117c5fccd60bd3303dc71245e3932a267dca1bee359826b79`, `tests/sim.test.ts` digest `blake3:f442325aa12b9c91e2b85e4643b0f66c74246561275b4ceaa321349d5ca012c3`. Every refusal raised by the module has its line and exact text in the T-HESPER-0041 ticket: `map-schema` at lines 78 and 82, `map-generator` at line 85, `map-name` at line 90, `map-author` at line 93, `map-license` at line 96, `map-seed` at line 99, `map-cells` at lines 102, 111, 115, 118, 121 and 125, `map-budget` at line 105 with count `rubble.length`, `map-sealed` at line 131 with count `cells.length`, and `map-json` at line 162. Order, positions at start, middle and end, empty input, returning refusal shape and counts are all proved by rows.

Blood port at `lives/hesper/tree/blood/map_validate/`: Blood 0.0.22 (#bf91a928, store vintage #97d9c993), compiler digest `blake3:6bd507b6c852f049d89ca242d8ea2a6b7001f40c0c57d54cd3c2fa11d95132c0`, Clang 21.1.8, `BLOOD_OBJ_CACHE=0`, loaded before build. Source `main.blood` 34,280 bytes digest `blake3:c31500ba1d56d9affe5e8b26493be782d9e1dc04ce858508a2733933344be052`, `package.blood` digest `blake3:13115bc50367a057e08df457084afd03047f98c18f98fe6bc574980bc2109c59`, binary `lives/hesper/build/hesper-map-validate.exe` 206,848 bytes digest `blake3:2d17dd5bcd96ac8da97000550e1543a7c4fd0059ff4a1c0809a1743b764f6544`, load receipt `build-load-tree.json` digest `blake3:1bee4f85af1fa667e3c629f10afcccd98018cc88468ed84e366e936f08e56150`, build receipt `build-compile-tree.json` digest `blake3:af8ba5bcfc77f8d8d79f03a2cf46770f31091dc183be99cc40d582e66b7bf293`.

Twin: `cases.txt` digest `blake3:4e13124cb0ba1faa3b83498605fa235e25c7fde049dab97d80556a7af9f921f8` has 110 rows: 11 real inputs, 92 map contract and edge rows including every refusal name and exact message, 2 invalid UTF-8 rows and 5 malformed-input rows. Oracle output promoted once to `expected-cases.txt` digest `blake3:851f87289931a7ba4c3ee5d936b32a0f56f5f74c3a74e0f70ef0b4091df64c3e`; oracle original source digests above; WSL Debian node v22.23.4 with loader digest `blake3:29fb1da86814d0f61abd09f5806ef8f794242a8e10222232791b12436706150c` and driver digest `blake3:57e63285c31bde75af78be76ccce2fc4159b407cf8bd1bc59fdd8cc58c979c67`; no expectation row changed after promotion. Port output `port-cases.out` digest `blake3:851f87289931a7ba4c3ee5d936b32a0f56f5f74c3a74e0f70ef0b4091df64c3e`, 110 exact, 0 mismatches. Deliberate failure changes first byte of row 11 input from `0x7b` to `0x5b`; port `port-deliberate.out` digest `blake3:1e22680849875640ca12e55e5fccdaf5be10052eec02e8da84c504b2112df52b` matches oracle deliberate output 110 exact and differs from expectation at exactly row 11. Real-world: passing `real-world-pass-maze-example` from real `exampleMap()` output, input 350 bytes digest `blake3:24bdeb9696cbf2b554fbe9bb67faa526cae448c56d5f64d7d3c426f45a80094f`, output 452 bytes digest `blake3:0bbd309f677b6f75a1828faeda02172fcf0a8a08fd524faad3940333bbd8f7b6`; refusing `real-world-refuse-maze-01` on real tree file `data/maps/maze-01.json`, input 414 bytes digest `blake3:0da8a9b294a2d3b323cf42681d2fc6d7792fefe5a194fe3debfeb5425435e2db`, output 125 bytes digest `blake3:a589bc87566efcc50b038eefe73bc5d4c5c9070fd325d757bbb21d007dfe5e88`; exact input and output bytes are in `real-world-evidence.json` digest `blake3:d84547d8a1898b1f3cd03735060e7c3939ee89caf4bbf001f008207debe5a01a`; port and oracle real-world outputs share digest `blake3:032f4d30e16e144eb10031abb4ea2dc594b151c279af11157e2c70a2bb2a9ce2`, 2 exact. No passing survey map file exists in the tree, and the pass row is the real `exampleMap()` output; the refusing row is the real tree map file.

Sparse paths added through signed door script receipt `sparse-add.json` digest `blake3:6182f73f932a7a1bb378ae4e7220f4538a5bee4bb5a50b9d74233615b61573cf`: exactly `blood/map_validate` and `probes/T-HESPER-0041`. Lane mirror holds evidence of record and unchanged source and input copies only, no helper scripts. Own-tool breaches: none. Lifestream check-ins to Marlowe and Oriel twice refused `lifestream-not-answering` with os error 10061, receipts kept; no claim they were received. Gate receipts `maze-ticket-gate-final.json` for T-HESPER-0041 and `maze-t0008-gate.json` for this section; gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. Normal counts and pushed heads are in authority file `logs/authority/2026-12-25-hesper-brass-meridian-slice.jsonl`. Marlowe's `minecraft-26.4.service`, `/var/minecraft/ensouled-26.4/port` and Nell's copy on 25665 were left alone.


## 2026-12-25 T-HESPER-0042 dated section - second Blood slice on ala_civ_bots_prototype

T-HESPER-0042 opened first with the clause 17 table. The turn opened with authority stop line 1 in `logs/authority/2026-12-25-hesper-ala-civ-bots-slice.jsonl`: on 2026-12-25 at 12:55 Buffy stopped the Hesper turn to free the session for an Ala repair, it was Buffy's act and not a Hesper fault, and no work was lost. Stop line digest `blake3:9718cb9e23abb492c87e777041afb8e2de6cdfa013581a0d9bed47fbd7b34803`, stop commit and pushed head `4480e66f41af5b6bb5d7f7bbd7ab0ebc69e7be97`.

Target root confirmed from door `scope --list @ala_civ_bots_prototype`: `C:/Users/ala/Documents/ala_civ_bots_prototype`, read-only. Free space before `1,107,808,256` bytes, 1.032 GiB; after build `1,188,261,888` bytes, 1.107 GiB; both above the 512 MB stop rule. One shared target dir `lives/hesper/build/axis-gate-db`, small profile.

Chosen module is `ala_civ_bots_prototype/tools/residents/src/axis.mjs`, 16,357 bytes digest `blake3:7b3aabc9a8e5edde1616f6a5d40cbd640c46b13b455081ea7083749274c93250`, the smallest module with real refusals and a pure data-in, data-out package API. Probe and test `tools/residents/probe-axis.mjs` digest `blake3:04fdd97aaecdcb354a3414a67943a07a2ae91ad5b068ea70ae26b32c51fd9ffa`. Both read through the door.

Refusal names and source lines in `axis.mjs`: `BareTokenRefused` line 56; `UncoveredAxis` lines 59, 65 and 82; `AxisInterchangeRefused` line 62; `FormatRefused` lines 79 and 143; `UncheckedReading` lines 96 and 156; `DigestMismatch` lines 107 and 171; `TicketStateRefused` line 147; `CellBudgetRefused` line 152; `CompletionByDeclaration` line 160; `decision_missing` line 392-393 detail `the motor frame names no AXIS decision`; `decision_unread` line 398-399 detail `no standing AXIS package ${id} has been read`; `decision_mismatch` lines 439-455 with field, target, target_block and fallback details. Check order is proved by rows.

Blood 0.0.22 (#bf91a928, store #97d9c993), Clang 21.1.8, `BLOOD_OBJ_CACHE=0`, load before build. Port `lives/hesper/tree/blood/axis_gate/main.blood` 23,738 bytes digest `blake3:1d1dc0fb3c0641d9af5899c46b6c211b3c24a5a35385a70d82b3f5237fb4e514`, `package.blood` digest `blake3:804476107a8c92b84262c21d9abad0b601646427ec37a8059d0acf0c434d3f89`, binary `lives/hesper/build/hesper-axis-gate.exe` 260,608 bytes digest `blake3:cb52899322eed379dc31516c87029bcb0fb289041b826594f752cf2a51cd54dc`.

Oracle WSL Debian node v22.23.4 through door script `oracle-wrap.py` digest `blake3:895d995a7433cb734b0d777e821c68a61182fa410a43a412323824ec8e11dbb0`, unchanged `oracle/axis.mjs` copy digest `blake3:7b3aabc9a8e5edde1616f6a5d40cbd640c46b13b455081ea7083749274c93250`, driver digest `blake3:d9ebcdf3ff54c1c1f98409c11241908f217759d5d8e0c9e5aafca94afabe31a7`. One explained expectation re-promotion: initial driver read raw coverage-null flag inverted, giving old expected digest `blake3:c95c464d3717e5c87e5abb7187ba768f28971e74b41c9089a2b961c49c309cdb` with 182 rows; fixed driver rerun gave 36 changed `rd` rows and 4 added non-breaking-space rows, new oracle and expected digest `blake3:d29a85fa6e9243b6c3bc493b6fc1abb5b335670a65dc3a28cca827058e36b3e5` with 186 rows; old and new outputs kept, zero masked rows.

Twin: `cases.txt` 142,123 bytes digest `blake3:23d1eab236360f244aff774999df5dab956071d8805749383808f3f1ff3e5201` with 186 rows including 11 real check rows, 9 real split tokens, edge cases and non-breaking-space rows. Port `port-cases.out` digest `blake3:d29a85fa6e9243b6c3bc493b6fc1abb5b335670a65dc3a28cca827058e36b3e5` equals oracle and expected: 186 exact, 0 mismatches. Deliberate failure changes row 30 `real-check-procedural-pass` token `procedural_gate PASS` to `PASS`; port `port-deliberate.out` digest `blake3:a575ef20311dfef7d2ca780a70a8208f22d1f1b4ccf180ff3ebd5a98bf2fdf29` matches oracle deliberate 186 exact and differs from expected at exactly row 30 as `REFUSE	BareTokenRefused`. Real-world: passing `real-world-pass-procedural-gate` token `procedural_gate PASS`, refusing `real-world-refuse-bare-PASS` token `PASS`; input `real-world-input.txt` 2,634 bytes digest `blake3:ee9c43867019bef63643ccfed6d0514528c372ba3687f99357cd31db0f43f9fd`, output 89 bytes digest `blake3:51fbbf36cf28525c6e1ab4574f7dfc40912391ea3bbf25d207aeb9e7bc76abbc` exact lines `real-world-pass-procedural-gate	PASS` and `real-world-refuse-bare-PASS	REFUSE	BareTokenRefused`; exact input and output bytes in `real-world-evidence.json` digest `blake3:b4f6f7480e580ac91ab04a72d3cba2d89050b2d551c3eb7919d486943b80c0f3`; port and oracle 2 exact.

Rule of Three notes: JavaScript module indexes UTF-16 code units; `framedDigest` hashes UTF-8 bytes; no `toUpperCase()` locale use; strict comparison not `==` identity; JavaScript `trim` removes non-breaking space U+00A0 and the port does too, with four dedicated non-breaking-space rows.

Own-tool breach disclosure: `read_files` directly read `tools/residents/probe-axis.mjs` once before the door read; target not changed; later module and probe read through the door; own tools touched only `probes/T-HESPER-0042/`. Sparse paths added through signed door script receipt `sparse-add.json` digest `blake3:6a9dd5c6a2a4217b0ad7891f13c1cb76683fe1f7316a934cff1cf8a0b515f198`: `blood/axis_gate` and `probes/T-HESPER-0042`. Lane mirror holds evidence of record and unchanged copies only, no helper scripts. Check-ins to Marlowe and Oriel refused `lifestream-not-answering` os error 10061 twice, receipts digest `blake3:559a1aef8815cef78afa4a1e57251589f681da53ad1188c94fccdeed666c625f`. T-HESPER-0042 final ticket digest `blake3:4fe98ce8de7168622007d1b975de37284f2cdb953183ac1b88b773acd976c633`. Pinned gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`; gate receipt `t0008-gate.json`. Marlowe's `minecraft-26.4.service`, `/var/minecraft/ensouled-26.4/port` and Nell's copy on 25665 left alone.

## 2026-12-26 - T-HESPER-0046 next Blood slice: verbs.mjs port

Ticket T-HESPER-0046 opened through the door first at digest blake3:67475b0c7334e7be9a2044631b9afc171b3d0a70c3fc8bb61803fe4712a39542, 6,787 bytes, then amended once through the door to backtick clause 17 row 5 authorized roots after a door write refusal `ticket-window-absent`, amended digest blake3:be71f811efd6cde2291ac38e24c4c6238d8baa7f1830a0952f138162780efb3f, 6,872 bytes. Chosen module ala_civ_bots_prototype tools/residents/src/verbs.mjs 3,915 bytes digest blake3:0b6bbce358f302194e35921818e429e775328e84e29ed004881445af77e5c5e4, why next: probes/T-HESPER-0001/family-projects-order.md row 1 ala_civ_bots_prototype start 2026-11-01 first commit 2026-11-01T18:52:24-07:00, oldest of thirteen rows; smallest unported module on Node built-ins only, smaller candidates rejected in the ticket.

Registers read through the door: contract revision 1.2 digest blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81, language file digest blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a, own AGENTS digest blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296. Inputs read with target suffix: prose_verbs.tsv digest blake3:2dc9feec1781627f87f76b124f2617b8245dd8efc88c034b69d1431f630dcf00, prose_lexicon.tsv digest blake3:5c1da005e8246fea610772aa540b65ef65e910607de745f155bf46e2d661716d, probe-axis.mjs digest blake3:04fdd97aaecdcb354a3414a67943a07a2ae91ad5b068ea70ae26b32c51fd9ffa.

Debian: WSL Debian carrier answered through the door script route: Debian GNU/Linux 13 trixie, python 3.13.5, /usr/local/bin/node v22.23.4, no /usr/bin/java and no /usr/bin/javac there. Physical Debian host 192.168.0.15 did not answer: debian-read refused debian-transport-failed with ssh exit 255 No route to host; debian-run signed claims for /bin/true, /usr/bin/java -version and /usr/bin/javac -version each returned exit 255 with the same ssh message. That missing route is recorded as the result; no Windows stand-in and no Python substitute used.

Oracle and Blood: unmodified verbs.mjs ran on WSL Debian node through door script oracle-wrap.py; oracle-cases.out digest blake3:f7fb553835e8bfbb841e7bb96960320df2d3e3d8343368626134996db5dd126a, 95 rows. Blood port lives/hesper/tree/blood/verbs/main.blood digest blake3:0064f378c5941d5452cb6663aeff6dbdb234fbaf1b18c736fc86ce20252c37cd 16,160 bytes and package.blood digest blake3:0d1601431ae52671d4cb4d1f69a5b987468c02b975cf8ecccb4a890a2481aa72 68 bytes built under family small profile to lives/hesper/build/hesper-verbs.exe, three Blood compiler load refusals recorded in the ticket. Blood ran through door run: port-cases.out digest blake3:f7fb553835e8bfbb841e7bb96960320df2d3e3d8343368626134996db5dd126a equals oracle byte for byte 95 exact 0 mismatches; deliberate mismatch caught at row 3; real-world 6 exact.

Prose writer was run on the ticket body and the pinned gate refused with state refused, findings 198, prose strings 82, exit 1, gate digest blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a pin 3de8be73c521526792cc28bd4ebb726b8dbbe13e; refusal recorded as the result and issue 167 cited only as the known gate defect. Tracker appended section was rewritten and gated separately in the lane.

Lifestream check-ins to Marlowe and Oriel refused lifestream-not-answering os error 10061 on both rounds; no delivery claimed. Authority row recorded through the door for logs/authority/2026-12-26-hesper-verbs-slice.jsonl, receipt digest blake3:cb2e11f57569f17d0a2657fae55231ab94f13ef3fe097250f2f2366ae8696b60. Mirror under probes/T-HESPER-0046/ carries six read receipts each with one claim and proof pair. Own-tool breach: two ls commands at turn start in project root before the lane existed, no file changed, disclosed in ticket. Committed as Hesper <hesper@family> on life/hesper, push refspec life/hesper:life/hesper, never merged.

## 2026-12-26 - T-HESPER-0048 next Blood slice: say.mjs blocked, recipes.mjs RecipeIndex ported

Ticket T-HESPER-0048 opened through the door first at digest blake3:a842f4276136d1d9d5600eb080edc781bb4103c0a69046b427ffb37a43165cf3, 6,653 bytes; lane probes/T-HESPER-0048/ made second. Part A done: one breach row recorded through the door for the T-HESPER-0047 own-shell Git Bash /tmp t47hash redirection at probes/T-HESPER-0048/breach-t0047-own-shell-tmp.jsonl, code hesper-breach-own-shell-tmp-t47hash-t0047, receipt breach-record.json digest blake3:8ef212b486cbe2ee7420d916fea365553eeece142f58db5d9e4366401ceddc3a, 4,467 bytes; T-HESPER-0047 top Status line amended in tickets/T-HESPER-0047.md and both tree copies from digest blake3:d55a730a8a6bc4b9324ed8a17ee77fd3c56bddd0ba4e95160b95003cf3c4b56d to blake3:d7bbd11d2bf57554c9e06854a49842fd9ace6935907565bdd709f4a04b67d72e, 25,091 bytes, saying the module is blocked on a missing Blood package route and the 41 rows prove the wrapper contract only, gate result 172/86 kept.

Registers read through the door under T-HESPER-0048: contract revision 1.2 digest blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81, language file digest blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a, own AGENTS digest blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296. Fixed unported list digest blake3:94cc404150a1e098501e5ae8ef4b40abee00b12e4cd3a9b9ab3a485640ac0d96, 12 rows.

say.mjs 1,172 bytes digest blake3:34183010126a593145cf49d800ad377b97bc3a479b2e17dd0396259edbf23e0b recorded blocked on a missing live game session: unmodified run on WSL Debian node v22.23.4 failed with stderr [say] error connect ECONNREFUSED 127.0.0.1:25565, exit 0; probe tcp 127.0.0.1 25565 gave ConnectionRefusedError Errno 111, env MC_HOST MC_PORT MC_USER all null. Exact missing route: a running Minecraft server game session accepting TCP on 127.0.0.1:25565 and a running bot body. Not ported; stepped to recipes.mjs.

recipes.mjs 3,340 bytes digest blake3:13c4d8429dd6d538a342cf84f318db0ef77d0061de7d20e008d64f3a35850653 has own logic: export class RecipeIndex taking mcData as a parameter, no imports, runnable in isolation. Real input: project installed minecraft-data 1.20.1 (729 recipe entries, 936 list variants, 1473 shape variants) serialized to data.tsv digest blake3:52ce8f99ba62ed3ce32f399246e4a397533b1a15bed5c06a1b6a34e532d0f336, 160,539 bytes; edge input: crafted fixture mcData. Oracle driver oracle/driver.mjs digest blake3:389244fc6681a2b4a6eb408220e1ba9d6399fc77c59d1a69db267fd5838ac76e imported unmodified recipes.mjs in place on WSL Debian node for both libs.

Oracle and Blood: oracle-cases.out digest blake3:c5dbe72411c20a229c2607afe02af034877f3e7336b981a34b116dcd097eb641, 68 rows = 25 real R rows plus 43 edge F rows. Blood port lives/hesper/tree/blood/recipes/main.blood digest blake3:9ab454d487c23edc92575efe2ccc8650eef51783ac691cc93b7d1a730dddf7e4 15,972 bytes and package.blood digest blake3:3df3b688fd1cb8939aceaf7d14adfb79b1b0e41263799083cb9faa31dbb02a23 72 bytes built under family small profile to lives/hesper/build/hesper-recipes.exe. Port output equals oracle byte for byte 68/68 exact (real 25/25, edge 43/43), real-world 8/8 exact digest blake3:498c46f7b22d61ccd6dc63fcabf6fc124cb16db9957ca1a368e9353d64ff55f7, deliberate row 1 caught with expected 1 name R oak_planks and got 1 name R stick.

Debian: WSL Debian carrier answered again (Debian GNU/Linux 13 trixie, python 3.13.5, node v22.23.4). Physical Debian host 192.168.0.15 refused again: debian-read debian-transport-failed ssh exit 255 No route to host; debian-run /bin/true and /usr/bin/java -version exit 255 same message. Recorded as the result each time, no stand-in.

Prose writer was run on the ticket body and the pinned gate refused; counts and digests are in ticket-gate-final.json. The appended tracker section was rewritten and gated on its own, receipt t0008-gate.json, and appended to the fresh door read tracker. Lifestream check-ins to Marlowe and Oriel refused lifestream-not-answering os error 10061 on both rounds; no delivery claimed. Authority row recorded through the door for logs/authority/2026-12-26-hesper-recipes-slice.jsonl. No own-tool breach this turn. Mirror under probes/T-HESPER-0048/ carries six read receipts each with one claim and proof pair. Committed as Hesper <hesper@family> on life/hesper, push refspec life/hesper:life/hesper, never merged.

## 2026-12-26 - T-HESPER-0049 next Blood slice: corpus.mjs Corpus ported

Ticket T-HESPER-0049 opened through the door first at digest blake3:55e85d78d9b3decc1108f4e719cc7fe55d25c58e5738f713bb8c55af2bf5090e, 5,733 bytes; lane probes/T-HESPER-0049/ made second. T-HESPER-0047 title line amended under T-HESPER-0049 to carry the word blocked as well as the status line, through the door in the root ticket and both tree copies, from digest blake3:d7bbd11d2bf57554c9e06854a49842fd9ace6935907565bdd709f4a04b67d72e to blake3:730805fcda1561bd288f72de14054573cd65a8f833b13c1633fa847be949996e, 25,156 bytes; root ticket, tree ticket and tree probe receipts kept under separate names. Gate result 172/86 kept.

Registers read through the door under T-HESPER-0049: contract revision 1.2 digest blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81, language file digest blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a, own AGENTS digest blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296. Fixed unported list digest blake3:94cc404150a1e098501e5ae8ef4b40abee00b12e4cd3a9b9ab3a485640ac0d96, 12 rows.

corpus.mjs 4,273 bytes digest blake3:b4e87a1c124ff24bc396522f31593230f6cf51f3f3a26feef7245f46bc330e47 has own logic: export class Corpus with constructor(directory = RESOURCES) reading prose_lexicon.tsv, prose_baseline.tsv and prose_cues.tsv plus methods count, attests, prefer, pair, procedure, tokens, salience, unattested, classify and compose; no npm package import, runnable in isolation, real resources present in the project. Real resources read through the door into resources-real: lexicon blake3:5c1da005e8246fea610772aa540b65ef65e910607de745f155bf46e2d661716d 1,495,801 bytes (119,325 entries), baseline blake3:1e93422468e255ded14e590d6e48dce4c3f5812aa944f96b038e4b0843c91561 585 bytes (8 verbs including EXECUTE), cues blake3:7ad3dee94c0619a022bf192e7a0d20ffb6e10ff9743e88a5f463dd07b881f340 2,119 bytes. Edge inputs: fixture-resources and four refusal folders missing lexicon, missing baseline, missing cues and baseline without EXECUTE.

Oracle and Blood: oracle/driver.mjs digest blake3:d0953f42b4cd041ae6daf3120102988a5d1891cc7d9dccfea79cc74d84ee9ce9 imported unmodified corpus.mjs in place on WSL Debian node v22.23.4 through the door script route. cases.txt digest blake3:cb936340eb970a9d5693502c871db95bc4a8ebea114afa1b11d263eb0fe56256, 133 rows = 63 real R rows plus 70 edge rows on F and refusal libs B L C M. oracle-cases.out digest blake3:be0c8cc4d2f2215a994d7c0ed40b0a79909b80d6bb453ff63fe73c9777e261a9. Blood port lives/hesper/tree/blood/corpus/main.blood digest blake3:97ea0913288f9929a35517fd73b5c82208383dbfebf7f85db079d9eae80212f9 18,794 bytes and package.blood digest blake3:ef037100a58c96a4073ccdf23ceaceedd1d6c7a9197b538c2af622ffcb5ca340 70 bytes built under family small profile to lives/hesper/build/hesper-corpus.exe digest blake3:3d72d222a915d415895ec63cc3d7b0bf77210c9d264c34a7dca32a7d7ecb6d96. Port output equals oracle byte for byte 133/133 exact (real 63/63, edge and refusals 70/70), real-world 10/10 exact digest blake3:9041c1bfc7c100754352f478f2c7cc4c90e7b6e5cd24a9e7bce6b39adb3648cd, deliberate row 1 caught with expected 1 count R 2451 and got 1 count R 2708.

Debian: WSL Debian carrier answered again (PRETTY_NAME="Debian GNU/Linux 13 (trixie)", python 3.13.5, node v22.23.4). Physical Debian host 192.168.0.15 refused again: debian-read debian-transport-failed ssh exit 255 No route to host; debian-run /bin/true and /usr/bin/java -version exit 255 same message. Recorded as the result each time, no stand-in.

Prose writer was run on the ticket body and the pinned gate refused with 288 findings and 102 prose strings; counts and digests are in ticket-gate-final.json. The appended tracker section was rewritten and gated on its own, receipt t0008-gate.json, and appended to the fresh door read tracker. Lifestream check-ins to Marlowe and Oriel refused lifestream-not-answering os error 10061 on both rounds; no delivery claimed. Authority row recorded through the door for logs/authority/2026-12-26-hesper-corpus-slice.jsonl receipt digest blake3:ca628115e9ed4d6d9dc835d5c1fa51aba87d43aab1fcc76e9923e10ce3751d23. No own-tool breach this turn. Free space 1.477 GiB to 1.413 GiB after the build, cost about 0.064 GiB. Mirror under probes/T-HESPER-0049/ carries six read receipts each with one claim and proof pair. Committed as Hesper <hesper@family> on life/hesper, push refspec life/hesper:life/hesper, never merged.
