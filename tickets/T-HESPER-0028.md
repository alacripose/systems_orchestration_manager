# T-HESPER-0028 - canonical_bytes in Blood with twin proof

Status: open. Opened 2026-12-25 by Hesper (she and her).

Project: systems_orchestration_manager. Target project: secure_shell_v2. Branch: life/hesper.

Agents register: agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-HESPER-0028`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy brief of 2026-12-25: read `canonical_bytes` and every function it calls through the door, one source row per item with file and line, absent rule as not-found row; cut it in `lives/hesper/tree/blood/secure_shell/` under the existing workspace; twin proof with three `tests/packages/run_cases.py` cases that reach canonical bytes, same bytes in Python code and Blood, compare side by side with length and blake3 digest, report any difference honestly; refuse by name whatever Python refuses by name, naming refusal, subject and reason as `identity.py` does; build with family small profile, run through door, keep capture and digest; ticket, authority row, family writers, pinned gate, commit and push on `life/hesper`; no change to `secure_shell_v2` |
| 3. Governing clause | contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` clauses 16, 17, 18, 20 and 42 |
| 4. Exact objective | port `canonical_bytes` with its named refusal into Blood, prove three canonical-byte cases against Python code side by side, build and run through the door, then land ticket, T-HESPER-0008, authority row, family writers, gate and push on `life/hesper` |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `C:/Users/ala/Documents/secure_shell_v2` read-only |
| 6. Permitted tools | `scope`, `read`, `list`, `search`, `hash`, `write`, `prove-write`, `record`, `remove`, `gate`, `envelope`, `script`, `run`, `push`, `lifestream`, and the family writers and gate runner for prose |
| 7. Source material | `impl/packages/identity.py`, `impl/packages/canonical.py`, `tests/packages/run_cases.py` read through the door, `AGENT-language.md`, development contract revision 1.2, own AGENTS.md |
| 8. Dependencies | office door `orchestration-devkit/target/release/devkit-example.exe`, git through the door, Blood 0.0.22 at `probes/T-RUAN-0054/build/blood/bin/blood.exe`, Clang 21.1.8 at `F:/agent_god_build/tools/llvm-21.1.8/bin/clang.exe`, family prose writers and gate runner |
| 9. Expected changes | `lives/hesper/tree/blood/secure_shell/canonical.blood` and updated `revision.blood`, `lives/hesper/build/secure-shell-canonical.exe`, `probes/T-HESPER-0028/*` receipts, `tickets/T-HESPER-0028.md`, `tickets/T-HESPER-0008.md`, `logs/authority/2026-12-25-hesper-canonical.jsonl` |
| 10. Acceptance criteria | source rows with file and line and not-found rows for absent rules; Blood canonical serialization and `manifest-malformed` refusal; three `run_cases.py` cases shown side by side in Python and Blood with length and blake3 digest; build and run captures with digests; no change to `secure_shell_v2`; ticket, T-HESPER-0008, authority row, gate and push in place |
| 11. Tests and probes | door `read`, `search`, `hash`, `prove-write`, `record`, `script`, `run`, `push`, `lifestream`; Blood build and run; Python twin tool through door script; family rewrite and pinned gate |
| 12. Evidence requirements | source read digests; source rows; refusal differences or matches; Python and Blood outputs with length and digest; build receipt; run capture digest; gate receipt digest and pin; ticket digest; authority row digest; refusal receipts |
| 13. External side effects | `life/hesper` branch commit and push only; read-only door read of `secure_shell_v2` |
| 14. Required human approvals | none |
| 15. Delegation permissions | none |
| 16. Known risks and unresolved matters | Blood uses a local `CanonValue` tree; the twin tool calls the target `identity.py` function with real blake3 import in Debian python3; duplicate JSON object keys, floats and big integers are stdlib rules not ported; the reused 96 byte subject cap omits the source ellipsis suffix and the proof uses short subject `{1, 2}` |
| 17. Completion and refusal conditions | complete when source rows, Blood cut, twin proof, build, run, ticket, T-HESPER-0008, authority row, gate and push are in place. Refuse any write outside the door |

## Target reads and source rows

Door reads saved in `probes/T-HESPER-0028/`: `identity.py.txt` 12114 bytes `blake3:567ede6367f8677f80f7b625f1640fd91ffa69fd7bf1880c79191fe538c367b1`. `canonical.py.txt` 15079 bytes `blake3:8ab0e075c6394e2977f886902e8f109eed82f13430482b8bdc95ee756134df00`. `run_cases.py.txt` 8137 bytes `blake3:d6acc34d7c13e50f56559f27784d41298ae8e175eaab86f0b21fd3a4a46fec4f`. Language register `AGENT-language.md` 2952 bytes `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a`.

| Item | File | Lines | Ported rule or call |
|---|---|---|---|
| `canonical_bytes` | `impl/packages/identity.py` | 223 to 228 | try `json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")`; catch `(TypeError, ValueError)` and call `_refuse("manifest-malformed", _subject(value), f"value is not canonically serializable: {error}")` |
| `_refuse` | `impl/packages/identity.py` | 82 to 83 | raise `Refused(refusal, subject, reason)` |
| `Refused.__init__` | `impl/packages/identity.py` | 63 to 70 | assert refusal matches `NAME`; store refusal, subject and reason; `Exception` message is reason |
| `Refused.as_dict` | `impl/packages/identity.py` | 72 to 79 | schema `SCHEMA`, state `refused`, refusal, subject, reason |
| `_subject` | `impl/packages/identity.py` | 86 to 88 | str value else `repr(value)`; cap 96 characters and add ellipsis; Blood reuses `subject_of` 96 byte cap without ellipsis, short proof subject matches |
| `SCHEMA` | `impl/packages/identity.py` | 23 | `secure-shell.package/1` |
| `NAME` | `impl/packages/identity.py` | 27 | refusal name pattern `^[a-z0-9]+(?:-[a-z0-9]+)*$` checked by `Refused.__init__` line 66 |
| `manifest-malformed` | `impl/packages/identity.py` | 54 | refusal name in `REFUSALS` tuple; exact name used by `canonical_bytes` line 228 |
| `json.dumps` | Python standard library | not-found | target source has no line for stdlib; Blood implements sorted object keys, compact separators, UTF-8 and JSON string escaping |
| `str.encode` | Python standard library | not-found | target source line 226 calls UTF-8 encode; Blood returns UTF-8 bytes through `std.bytes.of_str` |
| `repr` | Python builtin | not-found | target source has no line for builtin; Blood carries `Bad.subject` text for `_subject` |
| `package_digest` | `impl/packages/identity.py` | 231 to 248 | caller for cases 2 and 3; filters `EXCLUDED` at line 242 then calls `canonical_bytes(kept)` line 245; no excluded keys in chosen cases; not ported |
| `EXCLUDED` | `impl/packages/identity.py` | 34 to 45 | excluded manifest keys used by `package_digest` line 242; not called by `canonical_bytes`; not ported |
| `_check_name` | `impl/packages/identity.py` | 91 to 94 | not called by `canonical_bytes`; not ported |

## Not-found rows and adaptations

| Item | Source finding | Status |
|---|---|---|
| success envelope fields `allowed`, `state`, `held` | no success envelope exists in `identity.py`; `Refused.as_dict` lines 72 to 79 returns only the refusal object | not-found in source; local `CanonAnswer` field names `allowed`, `state` and `held` are ours, and `held` is the not-found local success state |
| subject ellipsis suffix | `_subject` lines 86 to 88 caps at 96 characters and adds an ellipsis | Blood reuses `subject_of` with 96 byte cap and no suffix; the proof subject `{1, 2}` is short and matches; adaptation inherited from T-HESPER-0027 |
| `_check_name` folding | `identity.py` lines 91 to 94 define `_check_name` | `canonical_bytes` never calls `_check_name`; no fold needed |
| duplicate JSON object keys | no target source rule; Python stdlib `json.dumps` decides | not-found in target source; `CanonValue.Object` keeps a field list and sorts them. Chosen cases have unique keys |
| floats, NaN, Infinity, arbitrary precision integers | no target source rule; Python stdlib `json.dumps` accepts them | not-found in target source; Blood `CanonValue` has Null, Bool, i64 Int, Str, Array, Object and Bad; float and big integer not ported |
| `REFUSALS` membership check | `REFUSALS` lines 47 to 57; `Refused.__init__` line 66 checks `NAME`, not `REFUSALS` membership | `manifest-malformed` is declared at line 54; no membership assertion exists in the `canonical_bytes` path |

## Twin proof

The Python twin tool `lives/hesper/build/secure-shell-canonical-twin.py` is 1486 bytes, `blake3:7ef563285c7a286923fe5a2d27da7e504908e333ae7a5e328a697f989ce38afe`. Door `script` ran it with a dual-signed claim, interpreter `wsl.exe -d Debian -e python3`, held true, exit 0 and `real-blake3-import`. It calls `identity.canonical_bytes` from the read target source. Tool claim `probes/T-HESPER-0028/python-twin-claim.txt` digest `blake3:26719616b09b7e5ca12abc5ec0e3a5e7c2904b13a97e058f8d2711837bd9f8cc`. proof `python-twin-proof.json` digest `blake3:baa6f36d1b289a3913ae54d8f126be2d26f8b9c469c74d2f004a2a3642847705`. Python run receipt `python-twin-run.json` digest `blake3:a37f991791c28c851f34be2dbf63bcc592da7e4aa3d8db7ca633f1d1fef024f1`. stdout capture `python-twin-capture.txt` 1966 bytes `blake3:91c335bee80a9f8d2c81bae5bf0bad8e6c59cd4d417dee4608aeeb3514f71baa`.

Blood `canonical_proof` in `canonical.blood` verifies both key orders and computes BLAKE3 with `std.hash.blake3`. Door run held true, exit 0, capture `probes/T-HESPER-0028/canonical-run-capture.txt` 1451 bytes `blake3:28dc757ec448d393d1e141c6969e1fbacc62eeff2d9dda415eefcf4b1263720e`.

| Case and source | Python bytes and length | Python blake3 digest | Blood blake3 digest | Result |
|---|---|---|---|---|
| `serialization_is_deterministic_across_key_order` `run_cases.py` 165 to 168, both orders | `{"a":2,"b":1}` length 13 | `blake3:aec0c27dfce8daa9a0e36db913d1688ec539ca7f764997c4de8b9f3101f6418b` | `blake3:aec0c27dfce8daa9a0e36db913d1688ec539ca7f764997c4de8b9f3101f6418b` | match |
| `digest_is_stable_across_key_order` `run_cases.py` 172 to 175, `package_digest` with payload and both orders; canonical input is kept manifest | `{"name":"secure-shell-store","revision":1}` length 42 | `blake3:9992c79372f81bf8c332849007c8579523a09fb1fc98b55b284cc00a7d419c11` | `blake3:9992c79372f81bf8c332849007c8579523a09fb1fc98b55b284cc00a7d419c11` | match |
| `digest_changes_with_payload_and_with_content` `run_cases.py` 179 to 182, base manifest with payload one; canonical manifest bytes | `{"name":"secure-shell-store"}` length 29 | `blake3:588033d8c3b4e2034dcff73df2e85eb1cb6df86a7101e0ea11edf19c69ac9a52` | `blake3:588033d8c3b4e2034dcff73df2e85eb1cb6df86a7101e0ea11edf19c69ac9a52` | match |
| `digest_changes_with_payload_and_with_content` `run_cases.py` 179 to 182, extra manifest with payload one; canonical manifest bytes | `{"extra":true,"name":"secure-shell-store"}` length 42 | `blake3:21401f693a25791234ae270166c78b499ac771e7f764d88b9c50a10011c8f322` | `blake3:21401f693a25791234ae270166c78b499ac771e7f764d88b9c50a10011c8f322` | match |

No twin byte difference. The third case also checks that payload one and two change the package digest. those two calls share the same canonical manifest bytes shown in the base row, and the extra manifest changes the canonical bytes to the fourth row.

Refusal comparison for input `{1, 2}`: Python raises `Refused` with schema `secure-shell.package/1`, state `refused`, refusal `manifest-malformed`, subject `{1, 2}` and reason `value is not canonically serializable: Object of type set is not JSON serializable`. Blood `CanonValue.Bad` returns the same schema, state, refusal, subject and reason. Match.

## Build, run and receipts

Source cut in `lives/hesper/tree/blood/secure_shell/`: `canonical.blood` 6929 bytes `blake3:c26119270d771f970851148ac3485bc28b6cdf081696b68895f644ad2fc4b1fc`. updated `revision.blood` 3728 bytes `blake3:747f6dbe4fbdf0368297e35ac72a67c7174147a172be430e865c7b094b7f4fa1`. `package.blood` 82 bytes `blake3:3c339f775263c605ee88e7f2474adf33e6724320754d4b9ce286a345701f93d6`.

Family small profile build with Blood 0.0.22 and Clang 21.1.8 held true, exit 0: `lives/hesper/build/secure-shell-canonical.exe` digest `blake3:d392c0c2c3e84e1a5576a520fa0dd097b05e536c291869f1b778f50fb95fed4f`. Build receipt `probes/T-HESPER-0028/canonical-build.json` digest `blake3:887d85a4add904d4e750c718d51d2d1e137a78270bdcb37f7a688ebb37eb90a2`. Build summary `probes/T-HESPER-0028/canonical-build-receipt.json` digest `blake3:0712fba78f64d9c76750f1ae4a12c86bb3ae20386a22b0e7d974c9a139c9ac59` names both build marker files with digests: `lives/hesper/build/secure-shell-db/k2-cache/checkout-root.main` `blake3:a5acd64e8791f5955dfca3ced779cd227b4321be0e20f96e6d5133e6d7ffc78f` and `lives/hesper/build/secure-shell-db/k2-cache/checkout-store.main` `blake3:6ba764441cb462be4a32b5c1c3dfa8e2767fbff6ae51af6da622331abd15f754`. Neither marker is in the family source folder. Door run receipt `probes/T-HESPER-0028/canonical-run.json` digest `blake3:6659d4b44b128d02abebc06bbb18a16fbd87f8a181860492f6bc8cdd5be0b335` held true, exit 0. The Blood program prints the six held `next_revision` rows from the prior cut plus four canonical byte rows and one refusal row, all held.

## Gate, prose and authority

Normal counts for this slice are in the gate receipt and the authority row `logs/authority/2026-12-25-hesper-canonical.jsonl`.

The ticket goes through the family writer `lives/sable/build/stream-gate-runner.exe rewrite`, then the pinned gate `lives/sable/build/stream-gate-runner.exe gate`. Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`. Gate receipts are `probes/T-HESPER-0028/ticket-gate.json` and `probes/T-HESPER-0028/t0008-gate.json`. T-HESPER-0008 gets a dated section for this slice. Code commit: ffe5abf68563efff2cc818b52eb9e446ffec294f. Ticket bodies do not carry the pushed head. This slice changes no file in `secure_shell_v2`. Marlowe and Oriel check-ins refused `lifestream-not-answering`.
