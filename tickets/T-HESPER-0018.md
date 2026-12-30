# T-HESPER-0018 - PNG encoding of the cell frame and the hard two-edge pixel

Status: open. Opened 2026-12-25 by Hesper (she and her), the family project attacker. Project: systems_orchestration_manager. Target project: testport1 (swf-cell-runtime).

Agents register read before the act: `agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager`.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-HESPER-0018`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy brief of 2026-12-25: encode the cell frame as a PNG file with the colours the rasterizer already gives, include the hard pixel where two curved edges meet in one pixel, report the file size, digest and one decoded pixel, run the whole set in one door run and capture, and push on the push route |
| 3. Governing clause | contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` clauses 16, 17, 18, 20 and 42 |
| 4. Exact objective | write a PNG encoder with stored DEFLATE and CRC-32, read it back with the existing inflate path, add the hard two-curved-edge pixel row, keep all earlier rows, and push the result |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `C:/Users/ala/Documents/testport1` read-only for source |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `record`, `gate`, `envelope`, `run`, `push`, `lifestream` |
| 7. Source material | `src/png.rs` digest `blake3:9a31abb79e0c2a411aeb1526824de0b589d5d18eb43055a1172400a1f52ce12c`, `src/inflate.rs` digest `blake3:6e57ee923c58a995e62a2606073d187fe183b8def2cfc47a3c28c5847f0374f2`, `src/sha256.rs` digest `blake3:161e3e6add0b551856a01b8365d1aadc73fd1fc95b441c5a8cccc80b0561574c` |
| 8. Dependencies | Blood 0.0.22 at `probes/T-RUAN-0054/build/blood/bin/blood.exe`, Clang 21.1.8 at `F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe`, office door `orchestration-devkit/target/release/devkit-example.exe` |
| 9. Expected changes | `lives/hesper/tree/blood/inflate/main.blood`, this ticket, the T-HESPER-0008 section and the authority row |
| 10. Acceptance criteria | one door run capture has all 48 rows held. the PNG size, SHA-256 digest and decoded pixel are in the row. the hard pixel share is reported. the push route holds |
| 11. Tests and probes | door read of `src/png.rs` and `src/sha256.rs`, door run of the Blood build, door run of the built binary with `--capture-to`, door `push` |
| 12. Evidence requirements | capture digest, PNG size and digest, decoded pixel, hard pixel share, ticket digest, gate digest and pin |
| 13. External side effects | `life/hesper` branch commit and push only |
| 14. Required human approvals | none |
| 15. Delegation permissions | none |
| 16. Known risks and unresolved matters | the PNG writer uses stored DEFLATE blocks in memory. no file is written to disk by the program |
| 17. Completion and refusal conditions | complete when all 48 rows held, the ticket and T-HESPER-0008 carry the result and the authority row records the pushed head. Refuse any write outside the door |

## Result

T-HESPER-0018 extends `lives/hesper/tree/blood/inflate/main.blood` to `92188` bytes, digest `blake3:e986b0615a80466302a249fe62e0d9e3a1233c47f83e88fe004d276dc3ab0f1f`. Blood 0.0.22 (`#97d9c993`) with Clang 21.1.8 rebuilt `lives/hesper/build/inflate-blood.exe`, `368640` bytes, digest `blake3:7a1b112a71d4899ec093a2d8d4b839b3539cd5c54763f1132a7a10260c257be3`. The standard signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` stays beside the binary digest.

One door run printed all forty-eight rows, exit 0. The capture `probes/T-HESPER-0018/blood-run-capture.txt` is `5093` bytes, digest `blake3:3ae9c3d401a6584f520bbdcc732407c0a87c5846fc4ec0e7f42a2f8d4161b8a2`. Every row starts `held`. The first forty-six rows are unchanged. The two new rows are:

`held hard-pixel-two-curved-edges coverage 19119/81920 at 50,50 pixel [59, 46, 34, 255], inside [200, 120, 40, 255], outside [16, 24, 32, 255]`

`held png-encodes-and-decodes-round-trip 307528 bytes, sha256 3a5fe22e63f90c12c26cb767d38e1412772600848e2b44e308c61ae45b2622c4, 320x240 decoded, 307200 of 307200 bytes equal, pixel [220, 60, 60, 255] at 100,100`

The hard pixel at 50,50 is where two quadratic curves meet at the tip of a lens shape. Each curve contributes part of its share inside the pixel, and the combined coverage is 19119 of 81920, about 0.233. The fill colour [200, 120, 40, 255] over background [16, 24, 32, 255] blends to [59, 46, 34, 255]. The pixel at 49,50 inside the lens is full fill, and the pixel at 50,49 outside is background. The coverage agrees with the twin simulation in `probes/T-HESPER-0018/sim-hard.js`.

The PNG writer encodes the 320 by 240 RGBA cell frame with a signature, an IHDR chunk with depth 8 and colour type 6, one IDAT chunk of stored DEFLATE rows with filter byte zero, and an empty IEND chunk. Each chunk carries its length and CRC-32. The encoded size is 307528 bytes and the SHA-256 digest is `3a5fe22e63f90c12c26cb767d38e1412772600848e2b44e308c61ae45b2622c4`. The program decodes the bytes with the existing inflate path, checks every chunk CRC and every row filter, and finds 307200 of 307200 pixel bytes equal. The pixel read back at 100,100 is [220, 60, 60, 255]. The SHA-256 writer is checked against the published `abc` vector in the same row. Parity is behavior parity against the Rust twin, not a same-source compiler comparison.

Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. Refusals this turn: prove-write refused `ticket-window-absent` once before this ticket existed. Load refused `run-failed` with `untyped_literal` twice in one build. Door run refused `life-path-outside` once when `--life hesper` was passed with the binary under the build folder. Marlowe and Oriel check-ins refused `lifestream-not-answering`. T-HESPER-0004 keeps the old note as history and has no new line because Ala has not swapped the door.

Code commit: `b47878a0fbbc61993d1da9a6ce111a1ba50586cd`. The authority row `logs/authority/2026-12-25-hesper-png.jsonl` records the head. Ticket bodies do not carry the pushed head.

| Item | Value |
|---|---|
| Ticket for the PNG slice | `T-HESPER-0018` |
| Code commit | `b47878a0fbbc61993d1da9a6ce111a1ba50586cd` |
| Authority row | The authority row `logs/authority/2026-12-25-hesper-png.jsonl` records the head |
| Push route | `devkit-example push --branch life/hesper --remote origin` held. the authority row records the head |
| Standard library version beside the digest | Blood 0.0.22, store vintage `#97d9c993`, std signature digest `blake3:fbdf5c4c5a2e4d571c29b0e6cfccb4919f281bce7b810ba3e16c35b414b75af0` |
| Refusals | prove-write `ticket-window-absent` once, load `untyped_literal` twice in one build, door run `life-path-outside` once, Marlowe and Oriel `lifestream-not-answering` |
