# T-HESPER-0029 - canonical_bytes stdlib edges and subject cap

Status: open. Opened 2026-12-25 by Hesper (she and her). Completed and landed on 2026-12-25.

Project: systems_orchestration_manager. Target project: secure_shell_v2. Branch: life/hesper.

Agents register: agents=blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296@systems_orchestration_manager.

## Clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-HESPER-0029`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy brief of 2026-12-25: port canonical_bytes stdlib edges and subject cap as real ports, not accepted gaps. Port UTF-8 encode edge behaviour, repr where source uses it, and _check_name where a caller reaches it, or record named not-found rows with exact source lines. Match Python floats on at least 12 values including 0.1, 1e16, 1e17, 1e-5, 1e-6, -0.0, largest and smallest doubles. Match or name refusal for NaN, Infinity and -Infinity. Prove big integers at 2^63-1, 2^63, 2^64, -2^63-1 and 200 digits without silent truncation. Prove duplicate JSON keys last wins and the real loader path. Port subject ellipsis suffix and remove adaptation note once matched. Write golden vectors in ticket. Compare one real secure_shell_v2 manifest bytes and package digest in Python and Blood. Probes only in probes/T-HESPER-0029/. Small profile build and twin proof through door. Ticket, T-HESPER-0008, authority row, family writers, pinned gate, commit and push on life/hesper. No change to secure_shell_v2 |
| 3. Governing clause | contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` clauses 16, 17, 18, 20 and 42 |
| 4. Exact objective | extend the Blood canonical_bytes cut with sound Python stdlib edge behaviour, prove every edge against Python through the door, record golden vectors in the ticket, compare a real secure_shell_v2 manifest, then land ticket, tracker, authority row, gate and push on life/hesper |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `C:/Users/ala/Documents/secure_shell_v2` read-only |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `prove-write`, `record`, `script`, `run`, `commit`, `push`, `lifestream`, `rewrite`, `gate`, `envelope` |
| 7. Source material | `impl/packages/identity.py`, `impl/packages/canonical.py`, `impl/packages/loader.py`, `impl/packages/mongo_store.py`, `impl/packages/stream.py`, `tests/packages/run_cases.py`, `tests/packages/run_cases_canonical.py`, `tests/packages/run_cases_loader.py` read through the door, `AGENT-language.md`, development contract revision 1.2, own `AGENTS.md` |
| 8. Dependencies | office door, Blood 0.0.22, Clang 21.1.8, Debian python3 through door script, family prose writers and pinned gate |
| 9. Expected changes | `lives/hesper/tree/blood/secure_shell/canonical.blood` and `revision.blood`, `lives/hesper/build/secure-shell-canonical.exe`, `lives/hesper/build/secure-shell-canonical-edges-twin.py`, `probes/T-HESPER-0029/*` receipts, `tickets/T-HESPER-0029.md`, `tickets/T-HESPER-0008.md`, `logs/authority/2026-12-25-hesper-canonical-edges.jsonl` |
| 10. Acceptance criteria | all edge cases ported or named not-found with source lines. float table at least 12 values matches. specials exact. big integers exact without truncation. duplicate keys last wins and real loader path proved. ellipsis suffix matches byte for byte. golden vectors in ticket. real manifest bytes and digest match. build and captures kept. no secure_shell_v2 change. gate, commit and push in place |
| 11. Tests and probes | door `read`, `search`, `hash`, `prove-write`, `record`, `script`, `run`, `commit`, `push`, `lifestream`. Python twin tool through door script. Blood build and run. family rewrite and pinned gate |
| 12. Evidence requirements | source digests. edge table with Python and Blood bytes, lengths and blake3 digests. golden vector rows. real manifest bytes and package digest. build receipt and markers. captures. gate receipt digest and pin. ticket and authority digests |
| 13. External side effects | `life/hesper` branch commit and push only. read-only target reads |
| 14. Required human approvals | none |
| 15. Delegation permissions | none |
| 16. Known risks | no unresolved edge gap remains in this slice. The source UTF-8 encode can refuse a lone surrogate and Blood str is valid UTF-8, recorded as a named not-found row with source lines. The source repr is arbitrary Python repr and Blood ports repr for every CanonValue variant while Bad carries the caller repr text, recorded with source lines. Blood JSON parse covers the manifest value grammar used by the real loader path |
| 17. Completion and refusal conditions | complete when edges, proofs, golden vectors, real manifest, build, captures, ticket, tracker, authority row, gate and push are in place. Refuse any write outside the door |

## Source rows

Target reads are kept in probes/T-HESPER-0029/. identity.py digest is blake3:567ede via read-identity.txt. canonical.py digest is blake3:8ab0 via read-canonical.txt. loader.py digest is blake3:34bc via read-loader.txt. mongo_store.py digest is blake3:9cb3 via read-impl_packages_mongo_store.py.txt. run_cases.py digest is blake3:d6acc via read-run-cases.txt.

| Item | Source file and exact lines | Ported in Blood or named not-found | Proof row |
|---|---|---|---|
| canonical_bytes | identity.py lines 223-228 | canonical_bytes in canonical.blood | all canonical and edge rows |
| UTF-8 encode and encode failure | identity.py line 226 json.dumps ensure_ascii=False then encode utf-8, lines 227-228 catch TypeError and ValueError | canon_escape and canonical_bytes encode valid Unicode scalars. A lone surrogate raises UnicodeEncodeError and is caught as ValueError in Python. Blood str is valid UTF-8 so it cannot hold a lone surrogate. Named not-found row at identity.py lines 225-228 with refusal manifest-malformed and subject cap from line 228 | utf8-string row matches byte for byte |
| repr where source uses it | identity.py lines 86-88 _subject calls repr(value) when value is not str | canon_repr ports Python repr for Null, Bool, Int, Big, Float, Str, Array, Object and Bad. Bad carries the caller repr_text because Python custom object repr is outside the CanonValue tree. Named not-found row at identity.py lines 86-88 for arbitrary Python custom types | ellipsis-bytes row uses Python bytes repr and matches byte for byte |
| _check_name and NAME | identity.py line 27 NAME pattern, lines 91-94 _check_name, callers parse_identity line 151 and format_identity line 197 | check_name ports the pattern and the name-invalid refusal with subject cap and exact reason. parse_identity and format_identity are outside this slice, so their call sites are recorded here with exact lines | checkname-valid and checkname-invalid rows |
| refusal and subject cap | identity.py lines 63-79 Refused, lines 82-83 _refuse, lines 86-88 _subject | canon_refuse and subject_of in revision.blood now append U+2026 when len exceeds 96 | ellipsis-bytes row and revision rows |
| floats | identity.py line 226 json.dumps float spelling | canon_float_text uses std.text.push_f64_shortest, maps inf to Infinity and -inf to -Infinity, keeps NaN and pads exponent to Python e+NN or e-NN form | 14 float rows |
| specials | identity.py line 226 json.dumps default allow_nan=True | match Python bare literals NaN, Infinity and -Infinity, one choice recorded here | special-nan, special-inf and special-neg-inf rows |
| big integers | identity.py line 226 json.dumps Python unbounded int | CanonValue.Big uses std.bigint.BigInt parse and to_str. No i64 cast and no silent truncation | five big rows |
| duplicate JSON keys | canonical.py line 315 json.loads manifest, mongo_store.py line 80 sorted compact dumps, identity.py line 226 sorted compact dumps | load_json parses JSON and canon_json keeps last value per key. Python json.loads and target canonical.main manifest path are both proved | json-dup-a, json-dup-nested, dup-manifest-bytes, dup-manifest-package-digest and loader rows |
| EXCLUDED and package_digest | identity.py lines 23-24 SCHEMA and DOMAIN, lines 34-45 EXCLUDED, lines 231-248 package_digest | canon_excluded, canon_kept and canon_package_digest use the same domain, eight big-endian length bytes and field order | dup-manifest-package-digest and real-manifest-package-digest rows |
| real loader digest path | canonical.py lines 202-208 content_segments, lines 215-223 package_digest, lines 226-240 chunked_package_digest, lines 314-318 manifest command | Python tool calls identity.package_digest, canonical.package_digest, canonical.chunked_package_digest and canonical.main manifest. Blood canon_package_digest matches | real-manifest rows and dup-manifest-loader rows |

## Adaptation note removed

T-HESPER-0028 left an adaptation note because subject_of cut at 96 bytes without the source ellipsis suffix. That note is removed in this slice. revision.blood subject_of now appends U+2026 when the subject is longer than 96 bytes. The ellipsis-bytes row proves the subject is 99 bytes and matches Python byte for byte. The source branch is reachable at identity.py line 88 and is reached by bytes(120) in the twin tool.

## Edge choices

Floats: the Blood implementation uses std.text.push_f64_shortest for the shortest round-trip decimal. canon_float_text maps inf to Infinity and -inf to -Infinity, keeps NaN, adds the positive exponent sign and pads a one-digit exponent to two digits. Python fixed and exponent thresholds match on all 14 values below. The smallest double is std.f64.from_bits(1) and matches Python 5e-324. The largest double is std.f64.MAX and matches Python 1.7976931348623157e+308.

Specials: one choice is recorded. Blood matches the Python json.dumps default bare literals NaN, Infinity and -Infinity byte for byte. These are not strict JSON and that is the source behaviour. Blood does not refuse them.

Big integers: Blood uses std.bigint.BigInt parse and to_str. Values beyond i64 and u64 print every digit and never truncate. A malformed integer parse returns Bad with type integer and is never silently converted to zero. The 200-digit vector is 200 copies of digit 9.

Duplicate keys: Python json.loads keeps the last value for a repeated key. The Blood JSON parser keeps object fields in input order and canon_json replaces each repeated key with its last value before sorting. The proof uses json.loads in the twin tool and load_json in Blood. The real loader path is target canonical.main manifest on probes/T-HESPER-0029/dup-manifest.json. It returns state held, rc 0, name secure-shell-dup, revision 2 and digest blake3:e850b660015655dba91933ba9f25f6b8b88814d061be49d9d61c3c683d7aa399. That digest equals identity.package_digest and the Blood package digest. The duplicate input file has two name keys and two revision keys and the last values win.

UTF-8 and repr: canon_escape escapes quote, backslash, backspace, formfeed, newline, carriage return, tab and other control bytes below 32 as lowercase u00xx, and keeps valid non-ASCII UTF-8 bytes raw. utf8-string mixes multibyte characters, an emoji and control escapes and matches Python at 20 bytes. canon_repr covers every CanonValue variant. The ellipsis proof passes the exact Python bytes(120) repr text as Bad repr_text and matches the capped subject at 99 bytes including U+2026.


## Golden vectors

The table below is the fixed expected vector set for this slice. Each row is the Python output and the Blood output is byte for byte identical on every canonical row. Length is the byte length. Digest is blake3 over the bytes. On refused rows the table shows the refusal, subject and reason, and the length and digest are for the subject bytes. A later run can check all rows with no Python at all.

| Case | Expected bytes or refusal | Length | blake3 digest |
|---|---|---|---|
| float-zero | 0.0 | 3 | blake3:7903dac489f2c03abc3a1c48e5aae6ddcc6be979739ca5764f32aab72acdee9e |
| float-neg-zero | -0.0 | 4 | blake3:d79fad4210b23fe0acd772f71d46037f0aaabe0217950ae8471baf2478f60297 |
| float-0.1 | 0.1 | 3 | blake3:db893290c1df49e08dc1a0ea78db0ccf987a4f7e685a549e8da86143c5f98adc |
| float-one | 1.0 | 3 | blake3:ecf87622ea5c78b2b1f44016ea95d14feb3bd825f7544e7201862f3d12b4cd1b |
| float-123456789.125 | 123456789.125 | 13 | blake3:fb397f8aec351ee17c8de13603fd4bfe5715752dce7a74ccec3905c655ed2932 |
| float-1e-6 | 1e-06 | 5 | blake3:99130892bd3379071ac84f67e41f9287177e405721131d02c3a86070ae1fbae3 |
| float-1e-5 | 1e-05 | 5 | blake3:b43604da54eaea9ed589544cdd23ac0d2d79c9c6af22fc9b48e57f38f181539d |
| float-1e-4 | 0.0001 | 6 | blake3:4316daf4dc848c3b564cc6caf57d0be0b99fba9860baf0fd3c3f9786e0d0e2b0 |
| float-1e15 | 1000000000000000.0 | 18 | blake3:f099c307a880bbcc2f0131232254265185d85555833dad09ab103bac3f3fad7d |
| float-1e16 | 1e+16 | 5 | blake3:6740883d834758cd98640d2ea39b3f8f2eb7a2ef3f7e1bfa2bc39629dc264a6a |
| float-1e17 | 1e+17 | 5 | blake3:3b6afeaa1586d607c9979a102b52c4e8c33fb834745eea753c3ebc9409a85619 |
| float-max | 1.7976931348623157e+308 | 23 | blake3:da99a8e4a1992e0406c3dfe6b4a15434e5adb231842565cb4b7065e8e130ddd0 |
| float-min-positive | 5e-324 | 6 | blake3:85dffffd8b8e577571f2dc4f0a2795fdeb8b6f63882fb9cb14da5d20aa46ff16 |
| float-neg-max | -1.7976931348623157e+308 | 24 | blake3:344f9bb4fa99dbf248bd296ed0764b10a2aac46a7074b829a53009db6a806f6c |
| special-nan | NaN | 3 | blake3:20590bfaf159fb719ae252e62c072160efe6e065ae426050240cd36d4b40bbdc |
| special-inf | Infinity | 8 | blake3:31bb943c39a46ea6ee69ca6438e99acfe8b7b5e21878e976bc8d6d142ff4d773 |
| special-neg-inf | -Infinity | 9 | blake3:4592fc19eadc8cc5b66a7b0b13ced54bb292fd201c2f674d41774d12f3fdd267 |
| big-63minus1 | 9223372036854775807 | 19 | blake3:e58f700796e29eb028a4173a0bbc4dd9444ba3b97429986a350c3498965bdf51 |
| big-2pow63 | 9223372036854775808 | 19 | blake3:7e9db9037394d1e681c3e89e795ab46131055154f958ba2db40102f9ab57437e |
| big-2pow64 | 18446744073709551616 | 20 | blake3:3d880c79170e3be04ae8c753b4eeaa2095e61e8fc44c15c89719e1aebe089959 |
| big-neg-2pow63minus1 | -9223372036854775809 | 20 | blake3:2d97cacbff98e53778a44a9690c98edb52397e773b1178dab391e66795aca96c |
| big-200digit | 99999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999 | 200 | blake3:f9bdfa4d8990771f59cae41f399065b7b4e1a95ef369d00c88c31e96f5b50ef3 |
| utf8-string | "café … 😀\n\t" | 20 | blake3:1f23bb3511ed7e9641e4555345549c14acaeeceff6a888982a6ca2e4489ae9b3 |
| json-dup-a | {"a":2} | 7 | blake3:5fda73cb9b78d27ae30f2d84d0e26372e383616ea1315611b8cf320e7d7c5653 |
| json-dup-nested | {"a":false,"x":{"k":2}} | 23 | blake3:4dafd3433ab10676dcf9b818bd4f020bcfd8ac4353d6fbfe812b308280bfa9b7 |
| dup-manifest-bytes | {"dependencies":[],"entry_points":["a.js"],"lengths":{"files":1,"payload":0},"name":"secure-shell-dup","revision":2,"schemas":["secure-shell.package/1"]} | 153 | blake3:3605327f187ad772e2dec3562a86bf900056ad79146715e09b6d64701dbad57a |
| dup-manifest-package-digest | digest-only expected | - | blake3:e850b660015655dba91933ba9f25f6b8b88814d061be49d9d61c3c683d7aa399 |
| dup-manifest-loader | status held rc 0 name secure-shell-dup revision 2 | - | blake3:e850b660015655dba91933ba9f25f6b8b88814d061be49d9d61c3c683d7aa399 |
| dup-manifest-loader-equal | value True | - | - |
| ellipsis-bytes | refused manifest-malformed subject b'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx… reason value is not canonically serializable: Object of type bytes is not JSON serializable | 99 | blake3:07e5fbd512feb31d02aaaeb1275fb8740d387afe014e91e6355220dc1a14c6d2 |
| checkname-valid | secure-shell-store | 18 | blake3:965a88c687777090f9151187ec2e88db3d1e964ce96d63a9745d7b0ef9c0b635 |
| checkname-invalid | refused name-invalid subject Bad_Name reason name must be lowercase hyphen-separated [a-z0-9-] | 8 | blake3:893f256e3fefc53bdcbae3f8162bd4cd487b223779e1eceeab4fb15e000ed8bb |
| real-manifest-bytes | {"dependencies":[],"entry_points":["openlock_shell_data.js"],"lengths":{"files":1,"payload":184},"name":"secure-shell-openlock-shell-data","revision":1,"schemas":["secure-shell.package/1","secure-shell.stream/1"]} | 213 | blake3:9d499eee48c3c447b0857829a71c3c1aa84a0ac64670799afe7f897d329f5949 |
| real-manifest-package-digest | digest-only expected | - | blake3:682d5fe37b0061d9ae7dc063b8894677484564ea201a8a33ffca0d73b630bb4c |
| real-manifest-canonical-digest | digest-only expected | - | blake3:682d5fe37b0061d9ae7dc063b8894677484564ea201a8a33ffca0d73b630bb4c |
| real-manifest-chunked-digest | digest-only expected | - | blake3:682d5fe37b0061d9ae7dc063b8894677484564ea201a8a33ffca0d73b630bb4c |

## Real-world sanity check

The real manifest is C:/Users/ala/Documents/secure_shell_v2/.cache/realpkg/manifest.json, 289 bytes, digest blake3:df80b06cc9e3916c54a52fee8271cbee00b17d7fe89f8d940783588a2b5d5e7b. The payload is.cache/realpkg/payload.bin, 184 bytes, digest blake3:e09853d18eb18db3729ea41bba80fb3966d92da445e0ee40d0a648ded55fa03c. The Python tool reads both files from the target. The Blood program carries the manifest JSON and payload bytes from those reads and runs them through load_json, canonical_bytes and canon_package_digest. Both produce 213 canonical bytes with digest blake3:9d499eee48c3c447b0857829a71c3c1aa84a0ac64670799afe7f897d329f5949. Both produce package digest blake3:682d5fe37b0061d9ae7dc063b8894677484564ea201a8a33ffca0d73b630bb4c. The Python target identity.package_digest, canonical.package_digest and canonical.chunked_package_digest all return that same package digest. What held is byte match for canonical bytes and exact match for the package digest on the real manifest and real payload.


## Twin proof

The Python twin tool lives/hesper/build/secure-shell-canonical-edges-twin.py is 4339 bytes, digest blake3:320bb17d28eb89f62dfd01649d6c4ef094ff28d24bc362e6d2dd4c4a302cc418. Door script ran it on the Debian python3 interpreter wsl.exe -d Debian -e python3 with a dual-signed claim. It held true, exit 0, and imported real blake3. Tool claim probes/T-HESPER-0029/python-edges-claim.txt, proof probes/T-HESPER-0029/python-edges-proof.json digest blake3:adc9342cd346c95250edca9539421cc170fda4ba34766a0e4de4722c4419ba34. Python run receipt probes/T-HESPER-0029/python-edges-run.json digest blake3:ce3741ca33b506aec6c14056e84beb221be55a8a9100b8bf723bdca84408b11f. Python capture probes/T-HESPER-0029/python-edges-capture.txt digest blake3:652fff466c6ff027ea350ae44a1b69bd9ddd14d5d1be878450802332e27bd4e7.

The Blood program ran through the door. Run receipt probes/T-HESPER-0029/canonical-run.json digest blake3:c9b47118755e7845f4b1c2d223b7fe31192036c7b833fb14ec42611932279555 held true, exit 0. Blood capture probes/T-HESPER-0029/canonical-run-capture.txt, 6309 bytes, digest blake3:c0cd8c34f9164785aaf2bed84d243f51254554b37352119a440a7c0f654bc7dd.

The comparison probes/T-HESPER-0029/edge-compare.txt digest blake3:8059ae6eb8f0ab50b7c80eaea603cc9f6f93c55c8898f6de9c75983075f85845 reports 32 common canonical rows exact byte for byte and zero mismatches. The only rows outside the common set are the Python target canonical and chunked digest aliases for the real manifest, which equal the Blood package digest blake3:682d5fe37b0061d9ae7dc063b8894677484564ea201a8a33ffca0d73b630bb4c, and the target loader rows for the duplicate manifest, which held with name secure-shell-dup, revision 2 and digest blake3:e850b660015655dba91933ba9f25f6b8b88814d061be49d9d61c3c683d7aa399 equal to the Blood package digest. The earlier six revision rows and four canonical rows also stayed held in the Blood capture.

## Build and run

Family small profile build with Blood 0.0.22 and Clang 21.1.8 held true, exit 0. The profile is release with no full debug info, strip symbols and no incremental data, with BLOOD_OBJ_CACHE=0 and one shared target dir lives/hesper/build/secure-shell-db. Entry is hesper_secure_shell.main. Binary lives/hesper/build/secure-shell-canonical.exe digest blake3:227f625ad72bcc6462119b09a87ba08870394540236342f0c081a36161305684. Source digests are package.blood blake3:3c339f775263c605ee88e7f2474adf33e6724320754d4b9ce286a345701f93d6, revision.blood blake3:e71bace39191a163482bc67fd262ba6e6e01aa2d97916891ffe5e24a79b905cf and canonical.blood blake3:2908912ffdc1ccb645453f4ced6cb94ec6816e143a1377afc2a977b3a0089416. Build receipt probes/T-HESPER-0029/canonical-build.json digest blake3:1ade82922fe02300341b7add90c57e3037fc48bc6b40778e9ade29cacff8a06d. Build summary probes/T-HESPER-0029/canonical-build-receipt.json digest blake3:3186c989b0e8ecc49505fa9bcc60d3e42c73e2e19dadf0f7d37e3dfb16c1fd54. Build markers are lives/hesper/build/secure-shell-db/k2-cache/checkout-root.main digest blake3:a5acd64e8791f5955dfca3ced779cd227b4321be0e20f96e6d5133e6d7ffc78f and checkout-store.main digest blake3:6ba764441cb462be4a32b5c1c3dfa8e2767fbff6ae51af6da622331abd15f754. Neither marker is in the family source folder.

## Gate, prose and authority

Normal counts for this slice are in the gate receipt and the authority row logs/authority/2026-12-25-hesper-canonical-edges.jsonl. The ticket goes through the family writer lives/sable/build/stream-gate-runner.exe rewrite, then the pinned gate lives/sable/build/stream-gate-runner.exe gate. Gate digest blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a, pin 3de8be73c521526792cc28bd4ebb726b8dbbe13e. Gate receipts are probes/T-HESPER-0029/ticket-gate.json and probes/T-HESPER-0029/t0008-gate.json. T-HESPER-0008 gets a dated section for this slice. Code commit: cc089086187192382fc0ed99951286b84dc7ee1d. Ticket bodies do not carry the pushed head. This slice changes no file in secure_shell_v2.

## Refusals and not-found rows

| Refusal or not-found row | Route | Detail |
|---|---|---|
| ticket-window-absent | opening prove-write of tickets/T-HESPER-0029.md | clause 17 table named no backticked authorized root. Fixed by backticked roots and tools then prove-write held |
| lifestream-not-answering | check-in to Marlowe | 192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061) |
| lifestream-not-answering | check-in to Oriel | 192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061) |
| lone surrogate UTF-8 encode | named not-found row | identity.py lines 225-228 catch ValueError from encode. Blood str is valid UTF-8 and cannot hold a lone surrogate |
| arbitrary Python custom repr | named not-found row | identity.py lines 86-88 call repr on arbitrary values. Blood ports canon_repr for every CanonValue and Bad carries caller repr_text |


## Closing amendment: standalone golden vectors (2026-12-25)

The golden vector table is now a standalone plain-text file at probes/T-HESPER-0029/golden-vectors.txt, digest blake3:6bd519ba0f4b2e9475b6d79f61dfa3fca1280a3480d9631986ff4413f19eb7bf, 4536 bytes, 36 scenario lines. Each line is one scenario with case, byte length, blake3 digest and expected bytes or refusal, in tab-separated plain text. The file has no timestamps and no generated ids. A later tool can read it with no Python. The vector file is committed through the ordinary door commit form. The gate receipt is probes/T-HESPER-0029/t0029-vector-gate.json. Gate digest blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a, pin 3de8be73c521526792cc28bd4ebb726b8dbbe13e. Normal gate counts are recorded in the authority row logs/authority/2026-12-25-hesper-canonical-edges.jsonl. No file in secure_shell_v2 changed.
