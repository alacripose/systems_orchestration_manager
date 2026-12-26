# T-HESPER-0062 - wire kiroku into the real Antigravity settings with a reversible switch and prove rollback

Status: open (2026-12-26), Hesper (she/her). Project: systems_orchestration_manager. Branch: life/hesper.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | T-HESPER-0062, systems_orchestration_manager, with the live config path in the ala-gemini project scope under the same ticket. |
| 2. Owner instruction | Buffy brief 2026-12-26 after accepting T-HESPER-0061 at e3ba5888. Wire kiroku into the real Antigravity settings with a reversible switch and prove the rollback. Open T-HESPER-0062 first through door, pointing at T-HESPER-0056 plan and T-HESPER-0061 test. Read live C:/Users/ala/.gemini/config/mcp_config.json through door with digest and bytes; it was 0 bytes; if not 0 bytes stop and hand back before any change. Keep an exact byte copy in lane with digest before change. Write valid JSON with one key mcpServers.kiroku through door: command installed binary, args mcp, env KIROKU_DATA_DIR lives/hesper/tools/kiroku/data-live, KIROKU_AGENT_ID, and the text-only setting from the plan; keep any other existing key; add nothing else. Prove valid JSON by door readback and parse; record new digest and bytes. Prove rollback on the live file: restore kept byte copy, read live file again, show digest and bytes match pre-change exactly; then write new content back once more and confirm live file ends wired with digest. State the switch plainly: on when mcpServers.kiroku present, off when absent; give exact steps to turn it off, one line each. State plainly no Antigravity session was started, so live load is unproven. Record that Antigravity App, IDE and CLI share this one file so the switch applies to all three. Antigravity reads mcpServers from this one global file; each entry needs exactly one transport; local server uses command, args, env, cwd; remote uses serverUrl; kept servers stay; a write that drops an existing entry is a fault. Tool call timeout defaults about 300 s connect and 180 s per call; state this in ticket. Free space read again before write; keep backup small. Commit/push life/hesper as Hesper, never merge. |
| 3. Governing clause | contract revision 1.2 clauses 10, 11, 16, 17, 18, 20, 42, 53, 54. |
| 4. Exact objective | read empty live mcp_config.json; keep byte copy; write one-key mcpServers.kiroku block with data-live, agent id and text-only plan setting; prove valid JSON and digest; prove live rollback to exact 0-byte empty file; write wired state back; record switch, off steps, shared-file scope and unproven live load; gate/tracker/authority/mirror/commit/push. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`; lane `probes/T-HESPER-0062/`; tree `lives/hesper/tree` through door for tickets, tracker, mirror; live path `C:/Users/ala/.gemini/config/mcp_config.json` only through door under ala-gemini ticket; earlier lanes read through door. |
| 6. Permitted tools | door read/list/hash/write/prove-write/record/envelope/ticket/commit/push/script/run/lifestream; own lane node scripts; WSL Debian carrier; prose writer/gate. |
| 7. Source material | contract revision 1.2; language file; own AGENTS; T-HESPER-0056 plan; T-HESPER-0061 test and binary; live mcp_config.json read through door; installed kiroku.exe. |
| 8. Dependencies | door; prose writer/gate; live config file; kept empty backup; free space read through door before write; lifestream check-ins. |
| 9. Expected changes | tickets/T-HESPER-0062.md root and tree; lane probes/T-HESPER-0062/ small; live C:/Users/ala/.gemini/config/mcp_config.json wired with mcpServers.kiroku (0 bytes to valid JSON block); lean mirror lives/hesper/tree/probes/T-HESPER-0062/; tracker section; authority row logs/authority/2026-12-26-hesper-kiroku-antigravity-wiring.jsonl; commit/push life/hesper. |
| 10. Acceptance criteria | ticket first with clause 17 table and backticked root row 5; live read digest/bytes 0 before change; kept byte copy digest; valid JSON new content with only mcpServers.kiroku and required keys; readback parse and new digest/bytes; live rollback exact pre-change digest/bytes; wired state written back with digest; switch on/off plain and one-line off steps; App/IDE/CLI shared file stated; no Antigravity session started/unproven live load stated; timeout defaults 300 s/180 s stated; free space before write; gate counts; commit/push as Hesper. |
| 11. Tests and probes | door read/hash/list of live file; door script byte copy; door write block; door readback and JSON parse; door write rollback and readback/hash; door write wired state and readback; writer/gate; commit/push. |
| 12. Evidence requirements | live file digest/bytes before; backup digest/bytes; new content digest/bytes; parsed JSON proof; rollback readback digest/bytes; final wired digest/bytes; free space receipt; gate receipt; authority row; mirror list; commit/push head. |
| 13. External side effects | live Antigravity mcp_config.json changed from empty to wired through door, with rollback proved and wired state restored; no Antigravity session start; no other live config change; no C: temp; no target repo writes; life/hesper commit/push only. |
| 14. Required human approvals | Buffy brief carries Ala approval for this live Antigravity config wiring. |
| 15. Delegation permissions | none. |
| 16. Known risks | live file may have changed from 0 bytes; other keys may exist; JSON must stay valid; rollback must restore exact bytes; rollout across App, IDE and CLI; slow first start may take up to connect/call timeouts. |
| 17. Completion and refusal conditions | complete at pushed head with live file left in wired state and all evidence; or stop before change and hand back if live file is not 0 bytes; refuses skipped read, dropped existing keys, extra keys, guessed paths, writes outside door, heredoc, gate workarounds. |

## Registers and opening facts

T-HESPER-0062 opened first through door prove-write: opening digest `blake3:5795610d886aa77a1b44cf1763397853c99acffe558663ed3f4ac24400cf9acb`, 5,913 B. Registers read through door under T62: contract `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`, 85,367 B; language `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a`, 2,952 B; own AGENTS root `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296`, 56,377 B. Read back T-HESPER-0056 plan `blake3:9a2a3b5cc5c6e73a187abdbf2f5b51a47e56f65b1d613b865f53c210ad871c66`, 30,123 B, and T-HESPER-0061 test `blake3:5d774b3e630a61da40995dc2341e43d4c574542a8f68cf5b54af02ac703e0a0e`, 19,931 B. Free space read through door before the live write: **1,296,945,152 B = 1.208 GiB** at **2026-12-26T13:09:06.259052+00:00**; close reading **1,295,577,088 B = 1.207 GiB** at **2026-12-26T13:10:21.990858+00:00**. Other processes are active, so these are point readings, not guarantees. The backup is a 0-byte file, so the backup adds no disk bytes.

## Live file before the change

- Door read of `C:/Users/ala/.gemini/config/mcp_config.json` under the `ala-gemini` ticket scope returned `content-absent`, **bytes 0**. Door hash returned **`blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262`**. Door list of `C:/Users/ala/.gemini/config` showed `mcp_config.json` **0 B**; `config.json` was 123 B and was not changed.
- The file was 0 bytes, so it had **no other keys** and no other MCP server entry to preserve. The change was allowed to proceed; no stop-and-hand-back condition arose.
- Exact byte copy kept in the lane at `probes/T-HESPER-0062/backup/mcp_config.pre`: **0 B**, digest `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262`, sha256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`, copied by a door script with ticket read of the live file. The backup digest matches the live pre-change digest exactly.

## Wired content and parse proof

The new content was written through the door as valid JSON with one top-level key, `mcpServers`, and one server entry, `mcpServers.kiroku`:

- `command`: `F:/Documents/systems_orchestration_manager/lives/hesper/tools/kiroku/kiroku.exe` (the installed binary from T-HESPER-0061, digest `blake3:109bfbf4a75c20b6e3d5a76e91f95f002c2c5b111179cf2cfb1699d7cba2d313`).
- `args`: `["mcp"]`.
- `env`: `KIROKU_DATA_DIR` = `F:/Documents/systems_orchestration_manager/lives/hesper/tools/kiroku/data-live`; `KIROKU_AGENT_ID` = `hesper`; `KIROKU_BRIEF_BUDGET` = `8192` (the text-only plan setting from T56).
- No `serverUrl` and no `cwd` were added; the entry uses exactly one transport, the local stdio `command` transport. Nothing else was added.

Door write returned held true; door readback returned **378 B**, digest **`blake3:ed93c66dd837ae588eff9c3697a5976a844c6a4f527a38e9647cc20455623e29`**. Parsing the readback gave valid JSON, top-level keys `["mcpServers"]`, `mcpServers.kiroku` keys `["command","args","env"]`, env keys `["KIROKU_DATA_DIR","KIROKU_AGENT_ID","KIROKU_BRIEF_BUDGET"]`, `serverUrl` absent, and exactly one transport. Door readback digest and bytes equal the write receipt.

## Live rollback proof and final wired state

1. Kept byte copy (`0 B`) was written back to the live file through door with `--if-digest` of the wired content. Door write held true, digest `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262`.
2. Door read of the live file returned `content-absent`, **bytes 0**; door hash returned `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262`. **The digest and byte count match the pre-change values exactly**; rollback proof held on the live file.
3. The new content was written back once more through door with `--if-digest` of the empty file. Door write held true, digest `blake3:ed93c66dd837ae588eff9c3697a5976a844c6a4f527a38e9647cc20455623e29`.
4. Door final read returned **378 B**, digest `blake3:ed93c66dd837ae588eff9c3697a5976a844c6a4f527a38e9647cc20455623e29`, valid JSON with the same one-key block. Door final list showed `mcp_config.json` **378 B**. The live file ends in the wired state.

## The switch and exact steps to turn it off

**Switch rule:** the setting is **on** when the key **`mcpServers.kiroku`** is present in `C:/Users/ala/.gemini/config/mcp_config.json`, and **off** when that key is absent. The pre-change file was the exact off state: 0 bytes, `blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262`.

**Shared file:** Ala's Antigravity App, IDE and CLI share this one user-level file `C:/Users/ala/.gemini/config/mcp_config.json`; the switch applies to all three. A change here lands on all three and on all projects using this profile.

**Exact steps to turn it off, one line each:**
1. Close any running Antigravity App, IDE or CLI session before editing the file.
2. Keep a byte copy of the current `C:/Users/ala/.gemini/config/mcp_config.json` in a safe place.
3. Replace `C:/Users/ala/.gemini/config/mcp_config.json` with the kept 0-byte backup at `probes/T-HESPER-0062/backup/mcp_config.pre` (or edit the JSON to remove only the key `mcpServers.kiroku` and keep every other key).
4. Read the file back and confirm bytes **0** and digest **`blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262`** if you used the kept backup.
5. Stop any kiroku daemon started for `data-live` if you want no kiroku process running; if you edited JSON instead, confirm that `mcpServers.kiroku` is absent and no other server entry was dropped.
6. Restart Antigravity App, IDE and CLI so all three read the absent key.

## Field rules and what was not proved

- Antigravity reads `mcpServers` from this one global file; each entry needs exactly one transport; a local server uses `command`, `args`, `env` and optional `cwd`; a remote server uses `serverUrl`. Kept servers stay in the file; a write that drops an existing entry is a fault. The pre-change file was empty, so no existing server entry was dropped.
- Tool call timeout defaults are about **300 s to connect** and **180 s per call**; a slow first start inside those limits is not a fault.
- **What this piece does not prove:** no Antigravity App, IDE or CLI session was started or restarted, so the live load and the live tool call are unproven. No kiroku daemon was started for `data-live`, and `data-live` was not initialized or tested. No timeout behavior was observed. No other keys existed in the file; no other server entry was tested for preservation. No permissions or ACL checks were done, no direct DB read was done, no new binary was installed, and Freebuff is not wired. Rollback proof is on the live file through the door, and the final state is wired again.

## Recorded decisions and rows

| Row | Type | Subject | Status / rule |
|---|---|---|---|
| D-62-01 | Owner decision recorded | Keep the auto-spawn path for future Antigravity wiring; explicit remote mode stays for the shared many-agent case later. | Recorded; no work beyond this config wiring. |
| D-62-02 | Owner decision recorded | A-61-01 stays a recorded ask; `data-test` stays as a retained fixture; installed binary stays at `lives/hesper/tools/kiroku/kiroku.exe`; FTS-only stays until an ONNX memory test is done on purpose. | Recorded; no work in this piece. |
| D-62-03 | Owner decision recorded | Observation `.client.jsonl` comparison gets its own later ticket. | Recorded row only; no work now. |
| D-62-04 | Owner decision recorded | 81 ms start and 6.9 s first health split accepted; future run polls health every 100 ms to name the gap more tightly. | Recorded. |

## Lifestream and gate

Lifestream check-in to Marlowe and Oriel refused `lifestream-not-answering` for both (192.168.0.2:8842 active refusal): **2 refusals**; no delivery claim. No Debian claim was made; WSL Debian carrier was used only for door Python scripts. Authority row `logs/authority/2026-12-26-hesper-kiroku-antigravity-wiring.jsonl` receipt blake3:d760ad5afa3e4eda20fcfb3f72b56f3dd24d109ee7af90fd22fc4a8b42a91fbc. Gate writer rewrite and pinned gate run: findings 138, prose strings 94, files walked 1, floor 1, gate digest blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a, pin 3de8be73c521526792cc28bd4ebb726b8dbbe13e, receipt blake3:78d7dc8467d202b1041485b46f8f3760b73c220f5eba1afe72529a65f0a01808. Tracker section gate counts and receipt are recorded in the tracker section. Mirror lean under `probes/T-HESPER-0062/`; commit as Hesper <hesper@family> on `life/hesper`, push `life/hesper:life/hesper`, never merge.
