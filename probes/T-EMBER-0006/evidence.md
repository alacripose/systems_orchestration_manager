# T-EMBER-0006 evidence rows

All rows come from door routes run by Ember from the office root.

## Opening and marker reads

| Read | Answer |
| --- | --- |
| `servers.json` | 277 bytes, digest `blake3:67dd6fbd9516df00e56941a389ab73cdd375f4d142679e753adc31c186c82ec4`. Server `desk-stream`, port `8842`, args `stream 8742 30000`. |
| Task command | 334 bytes, digest `blake3:811770caa0ec5b066e0a62d74f97124c327bc7a20fdaf76ecb011b4950360c4a`. Sets `DESK_TLS=1`, `DESK_TLS_ADDR=192.168.0.2`, `DESK_TLS_PORT=8842`, runs office door `stream 8742 30000` with log `logs/servers/desk-stream-task.log`. |
| Task query before start | held true, 1592 bytes, stdout digest `blake3:3d577e1eeb95c8e87adcc09d02313e51e0515c3b33df3e5b7e74f15f0c3b4907`. Status `Ready`, Last Run Time `12/22/2026 5:00:37 AM`, Last Result `-1073741510`, Scheduled Task State `Enabled`, Run As User `ala`. |
| Task query after start | held true, 1589 bytes, stdout digest `blake3:356a334db9c3e50080df1e196b254c927afc7d87b82cbe033a8f05b3f8a09fa9`. Status `Running`, Last Run Time `12/23/2026 7:34:08 AM`, Last Result `267009`. |
| Task log after start | 2843 bytes, mtime `2026-12-23 07:34:38 -0700`, digest `blake3:77e07b6d72ee49bf60f29d3bee316ba4c50dc8ec6469ea50205a60a0fc6ab06f`. Door `blake3:075801cdcc2073a14fd8d88cbf85eb35ce0bb059c74e62a6a95795bd45a41498`, session `desk-21456-1798036448807`, state `stream-idle`. |
| Reach before start | held true, ping reachable true, port `8842` refused `os error 10061`, 2034 ms. |
| Reach after start | held true, ping reachable true, port `8842` open, 1 ms. |
| Routes marker emit | held true, 929 bytes, digest `blake3:1ec60ddfeb64238e026808571b5b63fe635e3a84c03929dee74be9931d8be007`, door `blake3:075801cdcc2073a14fd8d88cbf85eb35ce0bb059c74e62a6a95795bd45a41498`, parent `69a5253a6161fb3c8a7354060e257bfee931b082`, emitted `2026-12-23T14:39:49Z`, signers `2`. |
| Office marker | 929 bytes, digest `blake3:6f8483cf9a86f78259f57c56cefa5d891dbabb41c9a0130491e5bed9785776b2`, mtime `2026-12-23 05:07:18 -0700`, door `blake3:075801cdcc2073a14fd8d88cbf85eb35ce0bb059c74e62a6a95795bd45a41498`, parent `69a5253a6161fb3c8a7354060e257bfee931b082`. |

## Answer and delivery rows

| Row | Value |
| --- | --- |
| Answer | The relay does not refuse. The old live door holds the desk session. |
| Desk app route | `desk --app desk --ticket T-EMBER-0006` refused `desk-not-answering` with `os error 10061`. This route serves the desk app, not the TLS relay. |
| Send answer | held true, TLS true, address `192.168.0.2:8842`, member `ember`, name `Ember`, route `lifestream`, roster row `logs/authority/2026-12-12-agent-ember.jsonl`. |
| Message digest | `blake3:d33b79de3295dd5b8ded9e66fcc1f584f81cab193f43103cf1bb0207bfa56183` |
| Reply frame digest | `blake3:71055412c0a63e5c89081cf14865683706eecf06a7991f576217aa07bb224f61` |
| Frame verification | `168f1afe0b028140bdd386d141c6b917b30ca8ea3825ee763427e24051f431e3 signed by 2 distinct keys` |
| Session | `desk-21456-1798036448807` |
| Closing delivery | Message digest `blake3:9752ad2268e6cfc7879551913020398e79a9e09e4bab3b4baa51111b918db75d`, session `desk-21456-1798036448807`, reply frame digest `blake3:78d571a54d779e3e85f8f2a433c8252ef4f36244ea57e1b5a74d5ff3d41005`, frame verified `13a132db66f00fcaf32b5c1c04a689c13fe199574ddbda3e781c00bc1ac42409 signed by 2 distinct keys`, to `everyone`. |
| Door-stream delivery | Message digest `blake3:243f635a1d6c81b9afd6faa0ed803859029c33e907211ec4cd3890245bc99d45`, session `desk-6204-1798047099272`, reply frame digest `blake3:d02d7ce1d6dd1eb377d1c38fbb1fc9932fa9f3166e31666efcce06978f314885`, frame verified `ec2cfa24344c62aacb4bd9aa7df5837a28372b107286f341c442909770378c68 signed by 2 distinct keys`, to `everyone`. |
| Later-session delivery | Message digest `blake3:80bf28ed5034ed81d74c6b55cbdc527c52bc0f5758dca7c56f6b1510d866baf2`, session `desk-3420-1798043974067`, reply frame digest `blake3:85d5023a4b6e44c8e13fd8cec0a701067469df7c3593ca7cbbd9482cb12abb21`, frame verified `f2d36bc90e6d296da563265123892b0943296c4c5b733c7e3346800eed1e2937 signed by 2 distinct keys`, to `everyone`. |
| Envelope digest | `blake3:44d3424f375d298e9ac06470529c03774927ec943c17f051227291a1f1a426fe` |
| Debian readback receipt | held true, verified `2cb44614a4dd8c6829785592dd993909928d70aecc7e21822adeb81c0b452ad3 signed by 2 distinct keys`, exit `0`, 599 ms. |
| Readback frame | held true, frame digest `blake3:c59274059f6e78aa3a1d64f8b4651e10e3e4caf1c8cff4823150999f2ae45c1a`, sequence `1`, session `desk-21456-1798036448807`, signers `2`, body held true. |
| Readback transcript | 76 lines, digest `blake3:d8dd750792880e824357f531fd5af6ec93055231b02d390739975a55306ece0b`, row `at_ms` `1798036488626`, from `Ember`, to `everyone`, digest `blake3:d33b79de3295dd5b8ded9e66fcc1f584f81cab193f43103cf1bb0207bfa56183`, matches send true. |
| Identity | `TLSv1.3`, cipher `TLS_AES_256_GCM_SHA384`, subject `CN=family-desk`, SAN IP `192.168.0.2`, verified true. |

## Follow-up rows

| Act | Value |
| --- | --- |
| Issue | Issue body matches the gate-clean copy `blake3:dd321afddd095a81228abc3b6682b99d86cd614e16e8d7acb366c745a6e2dff8`. Ember added one comment after the Buffy stop at `https://github.com/alacripose/systems_orchestration_manager/issues/132#issuecomment-7998680403`. |
| Authority rows | `logs/authority/2026-12-23-ember-collision-stream.jsonl` digest `blake3:b50075b7119941641b6b7dd39ac1689404cba462fbfdfed194de904e1fc27adb` and `logs/authority/2026-12-23-ember-breach-read.jsonl` digest `blake3:3f0f6a759f12e7e5495c2c781c72c204b9fe276d17774b6b6ed1821e6d2d0918`. |

## Debian and gate rows

| Row | Value |
| --- | --- |
| `debian-read /etc/os-release` | held true, 286 bytes, 10 lines, digest `blake3:d23b2bc9b14f1e18b5fa208ae2a145dfc7e09bacd1edb9063e6a6277eadc36d9`, host `192.168.0.15`, Debian GNU/Linux 13 (trixie). |
| `debian-read /home/alacrity/buffy-duty/marlowe-lifestream.py` | held true, 1301 bytes, digest `blake3:af3ee5cb580e80c8f0c3fa6b0204ae8e04ed2d2396433bf1fd5225b96b25ed7f`, read for certificate paths, not edited. |
| Pinned gate | Tool `F:/Documents/prose-fundamentals/tools/family_prose_gate.py`, digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`. State pass, findings 0, files 4, prose strings `339`, floor 1. Output `probes/T-EMBER-0006/gate.json`. |
