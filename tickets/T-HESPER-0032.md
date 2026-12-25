# T-HESPER-0032 - first Blood slice on openlock_modern

Status: open. Opened 2026-12-25 by Hesper (she and her). Project: systems_orchestration_manager. Target project: openlock_modern. Branch: life/hesper.

Agents register read before the act: agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-HESPER-0032`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy brief of 2026-12-25 for the next oldest project `openlock_modern` created 2026-11-06: open the ticket first, read registers and `openlock_modern` through the door with this ticket, take its root from `scope --list`, never `worktree --add`, never guess a path; inventory the real tree with languages, entry points and test material; pick the single smallest module with one clear input and one clear output and write the reason here; port it to Blood under `lives/hesper/tree/blood/name`; prove the twin on at least 8 real inputs taken from `openlock_modern` itself plus its own edge cases including empty, large and malformed and its own refusal names; show one real-world row with input digest, output digest and exact bytes; record ticket, tracker, authority row, gate and push on `life/hesper`; carry the T-HESPER-0031 authority amendment into the lane copy and name the office file authoritative in the ticket |
| 3. Governing clause | contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` clauses 16, 17, 18, 20 and 42 |
| 4. Exact objective | read `C:/Users/ala/Documents/openlock_modern` through the door with this ticket, inventory its real tree and test material, choose the smallest module with one input and one output, write the reason in this ticket, port it to Blood, prove original and port byte for byte on at least 8 real inputs and edge cases, show one real-world input and output digest and exact bytes, then land ticket, tracker, authority row, gate and push |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`; `C:/Users/ala/Documents/openlock_modern` read-only for source; `lives/hesper` tree for the branch |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `record`, `gate`, `envelope`, `run`, `script`, `commit`, `push`, `lifestream`, `scope`, `ticket` |
| 7. Source material | door `scope --list` digest `blake3:d52e8d62e35bf972b2930cdcff7a6c7c28f2ac6a138ed3cab2f5681afb89c99d` has `openlock_modern` root `C:/Users/ala/Documents/openlock_modern`; root list digest `blake3:0bb10c7da7705f6c777258b04fd42ff97e5288c7f494fb7d38a185aa1d0a3c97`; README digest `blake3:50637b4c6a3b3e960ddf32230b5f9368e11a373b4b65f6a9ae92074d97af94bb`; `tools/pack_vpk.py` 2664 bytes digest `blake3:c2e3c413184e720552aec378cc231c7c27bdff49b6cfaffb48313b9414397b9a`; contract digest above; AGENT-language digest `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a` |
| 8. Dependencies | office door, Blood 0.0.22, Clang 21.1.8, one shared target dir, family small profile, Debian rustc/original runtime or Debian Python 3.13.5 through door script, family prose writers and pinned gate |
| 9. Expected changes | `lives/hesper/tree/blood/pack_vpk/main.blood` and `package.blood`, `lives/hesper/build/hesper-pack-vpk.exe`, `probes/T-HESPER-0032/*`, this ticket, `tickets/T-HESPER-0008.md` dated section, `logs/authority/2026-12-25-hesper-pack-vpk.jsonl`, lane authority copy of T-HESPER-0031 |
| 10. Acceptance criteria | root found from scope list without guessing; reason for module choice written; source digests, compiler line and binary digest recorded; at least 8 real inputs from openlock_modern plus empty, large, malformed and project messages byte for byte; one real-world row with input digest, output digest and exact bytes; gate digest and pin recorded; commit and push hold; no write to openlock_modern, secure_shell_v2 or testport1 |
| 11. Tests and probes | door read, list and hash; Blood load, build and run through the door; original Python module on the same inputs through door script on Debian; twin comparison; real-world check; family writer and pinned gate |
| 12. Evidence requirements | source digests, build receipt, binary digest, run capture digest, compare digest, real-world input and output digests and exact bytes, gate digest and pin, ticket digest, authority row |
| 13. External side effects | life/hesper branch and office probes and tickets only. no write to openlock_modern. no change to secure_shell_v2 or testport1. no commit to main |
| 14. Required human approvals | none |
| 15. Delegation permissions | none |
| 16. Known risks | original runtime must run on real Debian source; original Python module run through door script on Debian from the real openlock_modern source, not a Windows stand-in. Output VPK bytes are compared exactly because packing is deterministic. gate defect 167 flags code spans and table cells and normal counts are recorded not chased to zero |
| 17. Completion and refusal conditions | complete when module, port, build, twin proof, real-world row, ticket, tracker, authority row, gate and push are in place. refuse writes outside the door, writes to openlock_modern, secure_shell_v2 or testport1 |

## Root and inventory

Door `scope --list` held at `probes/T-HESPER-0032/scope-list.json` digest `blake3:d52e8d62e35bf972b2930cdcff7a6c7c28f2ac6a138ed3cab2f5681afb89c99d` has the row `openlock_modern` with root `C:/Users/ala/Documents/openlock_modern`. No `project-root-absent` refusal applies and `worktree --add` was not used. Door `list` on the root held 24 entries, digest `blake3:0bb10c7da7705f6c777258b04fd42ff97e5288c7f494fb7d38a185aa1d0a3c97`, receipt `probes/T-HESPER-0032/root-list.json`.

| Area | Real count and role | Entry or sample paths |
|---|---|---|
| Python tools | `tools/` 59 entries; 42 Python modules plus 2 PowerShell, 4 JS and a `blender` directory; the main harness is `tools/proto.py` 147255 bytes with `doctor`, `build`, `gate`, `selftest`, `run`, `witness` and `clean` | `tools/pack_vpk.py` 2664 bytes, `tools/mdmp_stack.py` 5125 bytes, `tools/frame_verify.py` 5025 bytes, `tools/proto.py` 147255 bytes, `tools/cua_loop.py` 54760 bytes |
| Prototype content | `proto/` holds the addon manifest `addon.json` and `panorama/`; `docs/ingest/` holds `new-secure-shell.decl`; `docs/` holds 13 entries including design and plan documents | `proto/addon.json`, `docs/ingest/new-secure-shell.decl`, `docs/CAPABILITY-MODEL.md` |
| Test material and evidence | `artifacts/` 38 entries with capture, frames, maps, evidence and witness files; `logs/` 346 entries with authority and run logs; `ledger/` holds `ledger.jsonl` 315879 bytes, `failures.jsonl` 49103 bytes; root holds five Windows minidumps and `exceptions.txt` | `artifacts/frames/defence.png`, `artifacts/witness-ol_plains-1.png`, `ledger/ledger.jsonl`, `dmxconvert_2026_1106_055052_0_accessviolation.mdmp` |
| Tickets and governance | `tickets/` 5 entries with `TICKET-0001-capability-model.md` through `TICKET-0004-secure-shell-fleet.md`; `STATUS.md`, `TODOS.md`, `DECISIONS.md`, `AGENTS.md` | `tickets/TICKET-0004-secure-shell-fleet.md` 4281 bytes |

## Module choice and reason

The chosen module is `openlock_modern/tools/pack_vpk.py`, 2664 bytes, digest `blake3:c2e3c413184e720552aec378cc231c7c27bdff49b6cfaffb48313b9414397b9a`, 83 lines. It is the smallest standalone module in the tree with one clear input and one clear output: one content directory goes in and one Source VPK version 1 inline archive comes out. It imports only Python standard library modules `pathlib`, `struct`, `sys` and `zlib`. Its own messages are `usage: pack_vpk.py <content-dir> <out.vpk>`, `<root>: not a directory` and `<root>: no files to pack`, with exit codes 2 and 1. Smaller files in `tools/` are not single-input single-output modules: `hud_probe.js` 547 bytes and `defence_scenario.js` 1290 bytes are browser scripts; `s2v/` is empty; `capture_window.ps1` 3408 and `placeholder_assets.py` 3496 are helpers with no archive output. `pack_vpk.py` writes a deterministic sorted archive, so the original and port can be compared byte for byte on real directories from openlock_modern itself.

## Carry-over from T-HESPER-0031

The office authority file `logs/authority/2026-12-25-hesper-inflate.jsonl` is authoritative. It keeps the original first row line and the amendment as its own second line. The lane copy `lives/hesper/tree/logs/authority/2026-12-25-hesper-inflate.jsonl` follows the office file and is carried into a later commit with both lines. The office file wins.
