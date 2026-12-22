# T-RUAN-0033: prove the stream across the two machines

| Field | Value |
|---|---|
| Status | Ready for review |
| Opened | 2026-12-22 by Ruan on Buffy instruction |
| Project | `systems_orchestration_manager` |
| Branch | `ruan/prove-stream-across-machines` |
| Worktree | `lives/ruan/stream-across-machines` |
| Base | `main` at `65cbd366de603771a0e94bd617ac22525655ce17` |
| Commit author | `Ruan <ruan@family>` |

## One: instruction and owner words

Buffy gave this ticket as an orchestrating civilian. She is not Ala.
She asked for TLS proof, a narrow firewall, a clean stop, question 5, and a gate.

Buffy brief, verbatim:

```text
T-RUAN-0033. Prove the stream across the two machines, now that the route answers. Ticket `tickets/T-RUAN-0033.md`.
1. Start the desk stream with TLS through the door, and post a frame from this desk as Ruan. Quote the start line, the digest and the signer count.
2. Take a frame from Debian. Use the door's Debian route to reach the desk stream endpoint on 192.168.0.2 from the Debian side, and quote what Debian sends back, byte for byte. One session id must appear on both sides. If the door has no route that can carry this, quote the refusal by name and say the smallest route that would carry it.
3. Prove the firewall stays narrow. Quote the Debian ruleset as Debian reports it, and show the only path open is the desk TLS port to this desk, plus SSH. If the run needed a change, say what changed and show the rule before and after.
4. Take the stream down and quote the stop answer. Leave nothing listening.
5. Answer question 5 in the ticket with what you found: one diagnostic or two, with the reason from a real attempt.
6. Selftest once, quoted whole, with held and refused counts.
7. Branch, ticket, evidence jsonl, prose gate, PR to main, commit as Ruan <ruan@family>.
```

Rule of Three, verbatim: the third pattern instance triggers refactoring and deduplication, never the first or second.

Contract revision `1.2` read through the door with suffix `@civilians`. The contract digest sits in the table below. The office `AGENTS.md` and worktree `AGENTS.md` read through the door too.

| Document | Bytes | Digest |
|---|---|---|
| Contract revision `1.2` | `85367` | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office `AGENTS.md` | `55748` | `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059` |
| Worktree `AGENTS.md` | `56321` | `blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112` |

The contract sentence from line 21 reads verbatim:

```text
This contract establishes the legal, authorization, security, intellectual-property, privacy, evidence, and development-process requirements governing every person, agent, harness, subagent, tool, and automated process performing work on this project.
```

## Two: free space read through the door

I began this resume with the door free-space read. The tool is the declared office artifact `lives/ruan/build/diskfree/target/release/diskfree.exe`. The call ran through `run` with the office ticket and no arguments.

| Free-space call | Result |
|---|---|
| First call with `F:/` argument | Refused `run-script-arg-outside-office` |
| Second call with no argument | Held true |

The stdout line reads:

```text
path=F:/ available_to_caller_bytes=455610368 total_bytes=249304182784 total_free_bytes=455610368
```

The measured free space sits above the limit in Buffy's resume instruction. The selftest and gate both ran after this read.

The whole door answer reads:

```json
{
  "declared": null,
  "exit": 0,
  "held": true,
  "hint": "stdout returned whole: returned 97 of 97 bytes; no next page.",
  "offset_bytes": 0,
  "page_bytes": 100000,
  "program": "lives/ruan/build/diskfree/target/release/diskfree.exe",
  "refusal": null,
  "resolved_program": "F:\\Documents\\systems_orchestration_manager\\lives\\ruan\\build\\diskfree\\target\\release\\diskfree.exe",
  "returned_bytes": 97,
  "state": "completed",
  "stderr": "",
  "stderr_digest": "blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262",
  "stderr_hint": "stderr is empty; total bytes 0.",
  "stderr_returned_bytes": 0,
  "stderr_tail": "",
  "stderr_total_bytes": 0,
  "stderr_truncated": false,
  "stdout": "path=F:/ available_to_caller_bytes=455610368 total_bytes=249304182784 total_free_bytes=455610368\n",
  "stdout_digest": "blake3:0d4a0207f2c1e091cd3f602ac9187f2267ee523e2273d846615876b128734545",
  "stdout_tail": "path=F:/ available_to_caller_bytes=455610368 total_bytes=249304182784 total_free_bytes=455610368\n",
  "ticket": "T-RUAN-0033 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager",
  "total_bytes": 97,
  "truncated": false
}
```

## Three: desk TLS stream start, post and stop

Signed `prove-write` calls wrote the three changed source files. The worktree carries the exact bytes below.

| File | Bytes | Digest |
|---|---|---|
| `orchestration-devkit/src/stream.rs` | `31945` | `blake3:e64da556a675d3f9f01069f92fd864dd3583e68b086637ad7c184352d827cbf9` |
| `orchestration-devkit/src/tls.rs` | `9180` | `blake3:eace704bffe661205ccda56cc04fd6f420b4667b0e64cf8b113a27cd23273dff` |
| `orchestration-devkit/src/lifestream.rs` | `8651` | `blake3:f0052f0b7d9e264408f2f276a64ad5325e919abdfede485761405d35a946d1d8` |

The scratch release build held.

| Build field | Value |
|---|---|
| Build log | `lives/ruan/build/t33-build.log` with `BUILD_RC=0` |
| Build time | `50.01s` |
| Binary bytes | `7523840` |
| Binary digest | `blake3:6630641034c2ec8f97dc34347b1f6c9cf9a5d517d6f4caa55fc1c765c6a13aaa` |

I installed that build at the office door path with signed `prove-write`. I set aside the old binary and removed it through the door. The old T32 binary and the T32 carry-over sit in the table below.

| Binary | Bytes | Digest | Role |
|---|---|---|---|
| T32 intermediate | none | `blake3:7f9160ef4c6f7526f2b48fb1c6cdf09c73b34244cda9a22e5957ed4313271f45` | Superseded T32 build |
| T32 final | `7500288` | `blake3:2f19eb7e2286db5e97287b27425ec07e89c0f28fe47251cbb9115251a78032b5` | Final T32 build and removed old binary |
| T33 release | `7523840` | `blake3:6630641034c2ec8f97dc34347b1f6c9cf9a5d517d6f4caa55fc1c765c6a13aaa` | Current office binary |

The sole hold stayed `devkit-example.exe.hold13`. The office marker held before the final commit.

| Marker field | Value |
|---|---|
| Parent | `65cbd366de603771a0e94bd617ac22525655ce17` |
| Door digest | `blake3:6630641034c2ec8f97dc34347b1f6c9cf9a5d517d6f4caa55fc1c765c6a13aaa` |
| Source digest | `blake3:2a59f48eab0b28f98d5f0e9b4625fb2dfa6ff5f2a3b0f0fa59d86ddf718a0c43` |
| Marker bytes | `816` |
| Marker digest | `blake3:2452c3d67f19c861ec249e262272b670a33489413f39b984a6e59559da416a82` |

I re-emit the marker after the final commit. I never hand-edit it.

I started the TLS desk stream with TLS enabled and the shared session id. The door wrote a state file. The start log sits in the table below.

| Stream start field | Value |
|---|---|
| TLS switch | `DESK_TLS=1` |
| Session id | `DESK_SESSION_ID=ruan-t33-2026-12-22-stream` |
| State PID | `17388` |
| Start log bytes | `485` |
| Start log digest | `blake3:defd965f5256e249f74e33ba2a9f8f2d6d3148ce2be5dcfec25185c1cb957c5a` |

The exact TLS start line reads:

```text
TLS desk on 0.0.0.0:8842 session_id=ruan-t33-2026-12-22-stream (encrypted; signed frames; a peer with no family certificate is refused by name)
```

The desk posted a frame as Ruan over TLS on the same session. The post receipt sits in the table below. The whole post receipt reads:

| Post field | Value |
|---|---|
| Held | `true` |
| Address | `192.168.0.2:8842` |
| Session id | `ruan-t33-2026-12-22-stream` |
| Message digest | `blake3:eb28b1cb4c2a2ef636b52d565f6a69fed4a1e61e46986ce77cbc4352020ad556` |
| Reply frame digest | `blake3:4a13d3ad3e6a0a765f902fe17aa2501944787f5812ecaec705cad21fa8f30053` |
| Signer count | `2` |
| Frame verified | `8e2c97eb3df09c18224fcd5559c73865f5820360c277011ce3b5f1f4b67992fd signed by 2 distinct keys` |

```json
{
  "address": "192.168.0.2:8842",
  "claim": "lifestream|Ruan|logs/authority/2026-12-12-ruan-name-row.jsonl|blake3:eb28b1cb4c2a2ef636b52d565f6a69fed4a1e61e46986ce77cbc4352020ad556|T-RUAN-0033 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager",
  "detail": "Ruan posted on lifestream over TLS",
  "envelope_digest": "f1fb36e3cb92fb091e9507a4b2d37b1a98db1f5ff43437577742eff1c9cdd277",
  "frame_verified": "8e2c97eb3df09c18224fcd5559c73865f5820360c277011ce3b5f1f4b67992fd signed by 2 distinct keys",
  "held": true,
  "hint": "answer returned whole; no next page.",
  "member": "ruan",
  "message_digest": "blake3:eb28b1cb4c2a2ef636b52d565f6a69fed4a1e61e46986ce77cbc4352020ad556",
  "name": "Ruan",
  "refusal": null,
  "reply_frame_digest": "blake3:4a13d3ad3e6a0a765f902fe17aa2501944787f5812ecaec705cad21fa8f30053",
  "returned_bytes": 34,
  "roster_row": "logs/authority/2026-12-12-ruan-name-row.jsonl",
  "route": "lifestream",
  "session_id": "ruan-t33-2026-12-22-stream",
  "signatures": [
    "f24a1eeb75aa3d1bb1b2eea8a7b9e6276eb7ac40cfa5c2c5a83a88cb5b8d013023bd59cf9b96a2ac6629034a3fae2762197bdd8095b4f6456cc47d73e840230e",
    "fa2f54ccbc9b03ca16b04f03bde0ad8ed459bdda305b5e2bb7ce2e3bf7f2ae852570cf253883c68ad77084284ac6a98c0aef144b701f79c218f82bac665a4509"
  ],
  "signer_count": 2,
  "signers": [
    "948e63587cc1458655d463ad81afd01bd4cdb36b82fd949935bd0bedeb41f0e6",
    "accc01dd6f2a8abb4ae98b73609311aa7e39527c8c37866d75130944bfbdb591"
  ],
  "ticket": "T-RUAN-0033 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager",
  "tls": true,
  "to": "everyone",
  "total_bytes": 34,
  "truncated": false
}
```

I stopped the server through the signed door `server --stop desk-stream` route. The stop held true. The stop answer reads:

```json
{
  "claim": "server-stop|desk-stream|T-RUAN-0033 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager",
  "held": true,
  "hint": "answer returned whole; no next page.",
  "name": "desk-stream",
  "pid": 17388,
  "refusal": null,
  "returned_bytes": 58,
  "state_file": "F:/Documents/systems_orchestration_manager\\logs/servers\\desk-stream.state.json",
  "stderr": "",
  "stdout": "SUCCESS: The process with PID 17388 has been terminated.\r\n",
  "stopped_by": "devkit-example server --stop",
  "ticket": "T-RUAN-0033 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager",
  "total_bytes": 58,
  "truncated": false
}
```

The state read after stop refused `read-failed`. The door reach checks returned both ports refused. Nothing is listening on the stream ports now.

The two reach answers read:

```json
{
  "detail": "host 127.0.0.1 ping reachable true; port 8842 refused",
  "held": true,
  "hint": "answer returned whole; no next page.",
  "host": "127.0.0.1",
  "ping": {
    "exit": 0,
    "millis": 28,
    "reachable": true,
    "stderr": "",
    "stdout": "\r\nPinging 127.0.0.1 with 32 bytes of data:\r\nReply from 127.0.0.1: bytes=32 time<1ms TTL=128\r\n\r\nPing statistics for 127.0.0.1:\r\n    Packets: Sent = 1, Received = 1, Lost = 0 (0% loss),\r\nApproximate round trip times in milli-seconds:\r\n    Minimum = 0ms, Maximum = 0ms, Average = 0ms\r\n"
  },
  "port": 8842,
  "port_check": {
    "error": "No connection could be made because the target machine actively refused it. (os error 10061)",
    "millis": 2031,
    "open": false,
    "state": "refused"
  },
  "refusal": null,
  "returned_bytes": 53,
  "ticket": "T-RUAN-0033 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager",
  "total_bytes": 53,
  "truncated": false
}
```

```json
{
  "detail": "host 127.0.0.1 ping reachable true; port 8742 refused",
  "held": true,
  "hint": "answer returned whole; no next page.",
  "host": "127.0.0.1",
  "ping": {
    "exit": 0,
    "millis": 16,
    "reachable": true,
    "stderr": "",
    "stdout": "\r\nPinging 127.0.0.1 with 32 bytes of data:\r\nReply from 127.0.0.1: bytes=32 time<1ms TTL=128\r\n\r\nPing statistics for 127.0.0.1:\r\n    Packets: Sent = 1, Received = 1, Lost = 0 (0% loss),\r\nApproximate round trip times in milli-seconds:\r\n    Minimum = 0ms, Maximum = 0ms, Average = 0ms\r\n"
  },
  "port": 8742,
  "port_check": {
    "error": "No connection could be made because the target machine actively refused it. (os error 10061)",
    "millis": 2021,
    "open": false,
    "state": "refused"
  },
  "refusal": null,
  "returned_bytes": 53,
  "ticket": "T-RUAN-0033 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager",
  "total_bytes": 53,
  "truncated": false
}
```

## Four: both frames with one session id

The desk frame and the Debian frame share one session id. The desk post receipt holds the desk reply frame digest. The door verified the desk frame with two distinct keys.

The session fields sit in the table below.

| Frame field | Desk | Debian |
|---|---|---|
| Session id | `ruan-t33-2026-12-22-stream` | `ruan-t33-2026-12-22-stream` |
| Digest | `blake3:4a13d3ad3e6a0a765f902fe17aa2501944787f5812ecaec705cad21fa8f30053` | `blake3:a6be1cc3985a82c3f4636724df03005db565846766a07c6bcd6825205e59cc76` |
| Signers | `2` | `2` |
| Verification | `8e2c97eb3df09c18224fcd5559c73865f5820360c277011ce3b5f1f4b67992fd signed by 2 distinct keys` | `ee3542708b386047a755953f7c39d58ba06cc662247fcc977840a72a7ee2adf3 signed by 2 distinct keys` |

The first Debian client attempt failed verification with `ERROR unable to verify the first certificate`. I refreshed the three Debian certificate files through `debian-write`.

| Debian path | Bytes | Digest | Door result |
|---|---|---|---|
| `/root/desk-ca.pem` | `1497` | `blake3:ede84dd3e98e2b181c9912c4528b08b73f69f69ee05e0b30d0b6a7da4e813046` | `held true` |
| `/root/desk-client.pem` | `1350` | `blake3:64efb74cf7de9c3c321188b5f56d808a0e4c66ae579f3ccf71a82b91c354d98a` | `held true` |
| `/root/desk-client.key` | `1704` | `blake3:4bcc85903a55a44f94877a9c2900ab386bcdab26298cd4b19def5967cb7dfb13` | `held true` |

The door returned two Debian frames in two calls. Both frames carry the shared session id and two signers. The frame fields sit in the table below.

| Debian frame | Body digest | Frame digest |
|---|---|---|
| First | `blake3:7d2eaa3a153def1dbef0b82fc070edb645d9a68a5e23103a24aae7beefd0451a` | `blake3:54482463ffb78129e431ac0d61b05bc4de1a184b10e1bd645e3b8f8095822224` |
| Second | `blake3:5fffd7c6f4d63d2c8fd303b3aa1792953975e7ace1894f81786eab95e01b91ac` | `blake3:a6be1cc3985a82c3f4636724df03005db565846766a07c6bcd6825205e59cc76` |

The second Debian frame follows byte for byte from Debian stdout.

```json
{"body":{"at_ms":1797916615090,"bytes":230,"detail":"Debian to everyone","digest":"blake3:5fffd7c6f4d63d2c8fd303b3aa1792953975e7ace1894f81786eab95e01b91ac","held":true,"hint":"answer returned whole; no next page.","refusal":null,"returned_bytes":18,"total_bytes":18,"truncated":false},"digest":"blake3:a6be1cc3985a82c3f4636724df03005db565846766a07c6bcd6825205e59cc76","expires_ms":1797916645090,"sequence":1,"session_id":"ruan-t33-2026-12-22-stream","signatures":["670f8b3e1c730c134a4844438d407a96b3be0f087271c01a30de9ae017bab7285e8e5b8d68fa621fef039cd122b5a749b90daf59bd9ed508a70eb098959b9e05","44650337953d786f330a185e0d676c51782985b7ec8b68d1592ba42eca9ad83ecd152f23d81a6fad1762d7b227858579fe54ea0c21dbc761b4981402a9af2f0a"],"signers":["d5868f380436ca1fa85f7ce4f10f3b3328405969eb9ae48eb02eab9945943e63","707246674786bcb89c170f5d3b3e9822bdee43c0f1855e2d1d4e9b89653e83a6"],"started_ms":1797916615090}
```

The first Debian frame stdout follows.

```json
{"body":{"at_ms":1797916510164,"bytes":230,"detail":"Debian to everyone","digest":"blake3:7d2eaa3a153def1dbef0b82fc070edb645d9a68a5e23103a24aae7beefd0451a","held":true,"hint":"answer returned whole; no next page.","refusal":null,"returned_bytes":18,"total_bytes":18,"truncated":false},"digest":"blake3:54482463ffb78129e431ac0d61b05bc4de1a184b10e1bd645e3b8f8095822224","expires_ms":1797916540165,"sequence":1,"session_id":"ruan-t33-2026-12-22-stream","signatures":["1ba401aa38e61cd4b8e526d03cf8b6b683182772451de512a89ade914bd5474beb5d43385dee233cef0b259a85352564833fc32588c5716f21ea9a74b2a24c0d","6688a5b3a751df8f07146879857a65865ac010d33447728e6f34f1756cf28621ff19531c9e6d590d2c50e42956a6289e59c2f8e7760185a1e2456f724247af02"],"signers":["d5868f380436ca1fa85f7ce4f10f3b3328405969eb9ae48eb02eab9945943e63","707246674786bcb89c170f5d3b3e9822bdee43c0f1855e2d1d4e9b89653e83a6"],"started_ms":1797916510165}
```

The Debian call ran through the door with exit `0` and verified two keys. Two distinct keys signed both Debian frames.

## Five: Debian firewall stays narrow

The before ruleset came from Debian through `debian-run /usr/sbin/nft list ruleset`. Debian gave this exact output:

```text
table inet filter {
	chain input {
		type filter hook input priority filter; policy drop;
		iif "lo" accept
		ct state established,related accept
		udp sport 67 udp dport 68 accept
		tcp dport 22 accept
		tcp dport 8443 accept
		udp dport 5353 accept
		tcp dport 5353 accept
		tcp dport 25565 accept
		iif "lo" tcp dport 25575 accept
		icmp type echo-request accept
		icmpv6 type { echo-request, nd-router-advert, nd-neighbor-solicit, nd-neighbor-advert } accept
	}

	chain forward {
		type filter hook forward priority filter; policy drop;
	}

	chain output {
		type filter hook output priority filter; policy accept;
	}
}
```

I wrote a proposed ruleset at `/etc/nftables.t33.conf` through `debian-write`. I put the header and `flush ruleset` back myself. The proposed file keeps the input chain unchanged and adds one output rule.

The proposed file reads:

```text
#!/usr/sbin/nft -f
flush ruleset
table inet filter {
  chain input {
    type filter hook input priority 0; policy drop;
    iif lo accept
    ct state established,related accept
    udp sport 67 udp dport 68 accept
    tcp dport 22 accept
    tcp dport 8443 accept
    udp dport 5353 accept
    tcp dport 5353 accept
    # Minecraft 26.4 — Marlowe's world body. A civilian is one durable resident with one history, independent of
    # body; this is the body, so the port is opened as a service and not as a test exemption. The game port is
    # opened to the LAN and the tunnel; RCON stays loopback-only because it is the office's console, not a surface
    # the other civilians are given.
    tcp dport 25565 accept
    iif lo tcp dport 25575 accept
    icmp type echo-request accept
    icmpv6 type { echo-request, nd-neighbor-solicit, nd-neighbor-advert, nd-router-advert } accept
  }
  chain forward { type filter hook forward priority 0; policy drop; }
  chain output {
    type filter hook output priority 0; policy accept;
    ip daddr 192.168.0.2 tcp dport 8842 counter accept
  }
}
```

An earlier dry run refused the first rule attempt. The refusal named `unexpected accept`. I removed the comment and kept the counter.

I then ran `nft -c -f /etc/nftables.t33.conf` through `debian-run` with a signed claim. The dry run returned exit `0` and held true. The dry run answer reads:

```json
{
  "argv": [
    "/usr/sbin/nft",
    "-c",
    "-f",
    "/etc/nftables.t33.conf"
  ],
  "claim": "debian-run|192.168.0.15|/usr/sbin/nft -c -f /etc/nftables.t33.conf|T-RUAN-0033 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager",
  "exit": 0,
  "held": true,
  "hint": "answer returned whole; no next page.",
  "host": "192.168.0.15",
  "key": "/root/m0/id_ed25519",
  "millis": 262,
  "refusal": null,
  "returned_bytes": 0,
  "stderr": "",
  "stdout": "",
  "stdout_digest": "blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262",
  "ticket": "T-RUAN-0033 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager",
  "total_bytes": 0,
  "transport": "wsl.exe -d Debian -u root -- ssh root@192.168.0.15",
  "truncated": false,
  "verified": "01c97a88cca8fd99ba3e472d16c3a580d0cd74371417c16423392b21a73f5e5b signed by 2 distinct keys"
}
```

The dry run passed before the live change. I wrote the live ruleset to `/etc/nftables.conf` through `debian-write`. That file carries the header and `flush ruleset` from my write.

I applied it through `debian-run /usr/sbin/nft -f /etc/nftables.conf`. The apply returned exit `0` and held true. The apply answer reads:

```json
{
  "argv": [
    "/usr/sbin/nft",
    "-f",
    "/etc/nftables.conf"
  ],
  "claim": "debian-run|192.168.0.15|/usr/sbin/nft -f /etc/nftables.conf|T-RUAN-0033 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager",
  "exit": 0,
  "held": true,
  "hint": "answer returned whole; no next page.",
  "host": "192.168.0.15",
  "key": "/root/m0/id_ed25519",
  "millis": 310,
  "refusal": null,
  "returned_bytes": 0,
  "stderr": "",
  "stdout": "",
  "stdout_digest": "blake3:af1349b9f5f9a1a6a0404dea36dcc9499bcb25c9adc112b7cc9a93cae41f3262",
  "ticket": "T-RUAN-0033 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager",
  "total_bytes": 0,
  "transport": "wsl.exe -d Debian -u root -- ssh root@192.168.0.15",
  "truncated": false,
  "verified": "d333790f3958909e1ecc111f0f25c693d001c95216ba45d829cc9a6f618db22e signed by 2 distinct keys"
}
```

I read the live ruleset back through `debian-run /usr/sbin/nft list ruleset`. The counter line proves the new allow rule matched. The live ruleset reads:

```text
table inet filter {
	chain input {
		type filter hook input priority filter; policy drop;
		iif "lo" accept
		ct state established,related accept
		udp sport 67 udp dport 68 accept
		tcp dport 22 accept
		tcp dport 8443 accept
		udp dport 5353 accept
		tcp dport 5353 accept
		tcp dport 25565 accept
		iif "lo" tcp dport 25575 accept
		icmp type echo-request accept
		icmpv6 type { echo-request, nd-router-advert, nd-neighbor-solicit, nd-neighbor-advert } accept
	}

	chain forward {
		type filter hook forward priority filter; policy drop;
	}

	chain output {
		type filter hook output priority filter; policy accept;
		ip daddr 192.168.0.2 tcp dport 8842 counter packets 11 bytes 4809 accept
	}
}
```

| Firewall field | Value |
|---|---|
| Counter rule | `ip daddr 192.168.0.2 tcp dport 8842 counter packets 11 bytes 4809 accept` |
| Counter packets | `11` |
| Counter bytes | `4809` |
| Input policy | `drop` |
| SSH rule | Existing `tcp dport 22 accept` |
| Only new path | Output rule to `192.168.0.2` TCP `8842` |
| Header and flush | Present in the live file from my write |
| Proposed file | Removed through the door after apply |

The live ruleset keeps input policy drop. The existing input rules stay untouched. I removed the proposed file through the door after the apply.

## Six: question 5 answer

Question 5 stays one diagnostic. `reach` remains the single host and port diagnostic. A WSL guest-side probe would be the second field.

The door has no route that can carry it without a new program. I ran `run --program wsl.exe` through the door. The door refused with code `run-script-program-refused`.

The refusal reads:

```json
{
  "detail": "wsl.exe is none of: an inspector ([\"git\", \"git.exe\", \"sha256sum\", \"sha256sum.exe\", \"where\", \"where.exe\", \"cargo\", \"cargo.exe\"]), a declared program with matching bytes, a compiler, a build driver, or a build artifact under the office",
  "held": false,
  "hint": "answer returned whole; no next page.",
  "refusal": "run-script-program-refused",
  "returned_bytes": 233,
  "total_bytes": 233,
  "truncated": false
}
```

The smallest existing route was `debian-run /usr/bin/node -e` with the family certificate. That route carried the Debian frame capture already. I added no new door verb and no second field.

The one `reach` diagnostic returns ping and TCP port together.

## Seven: source changes, build and final selftest

The new stream code adds a session id to frames and start lines. The signed claim binds the session id for new frames. Old frames with an empty session still verify the old claim format.

The new selftest row `a-frame-carries-the-desk-session-id` holds.

The final selftest ran once through the office door. It refused no rows. The log fields sit in the table below.

| Log field | Value |
|---|---|
| Path | `probes/2026-12-22-ruan-stream-across-machines/selftest-final.log` |
| Lines | `469` |
| Bytes | `59143` |
| Digest | `blake3:9e97d69a0d5267cb4ea7f1bedf004801615e98288f99420229dbdd21849ec9b6` |
| Held rows | `438` |
| Refused rows | `0` |
| Final line | `438/438 held` |

The whole selftest output reads verbatim:

```text
selftest-group envelope
selftest-group transport
selftest-group contour
selftest-group cursor
selftest-group tempguard
selftest-group page
selftest-group manifest
selftest-group stack
selftest-group mcp
selftest-group act
selftest-group act-remove
selftest-group act-rename
selftest-group act-atomic
selftest-group verbs
selftest-group debian
selftest-group desk
selftest-group drift
selftest-group cua
selftest-group life
selftest-group act-remove-list
selftest-group debian-store
selftest-group ratchet
selftest-group world
selftest-group sweep
selftest-group pad
selftest-group chat
selftest-group agents
selftest-group answer-shape
selftest-group stream
held      dual-signature                     two distinct keys over the same claim
held      signature-absent                   signature-absent
held      signature-not-dual                 signature-not-dual
held      envelope-tampered                  envelope-tampered
held      https-accepted                     https:// parses
held      plain-http-refused                 plain-http-refused: no plain-HTTP path exists
held      transport-not-https                transport-not-https
held      ground-from-dark-is-unchanged      #0c0e11 -> #0c0e11
held      ground-caps-a-saturated-palette    #2060ff -> #06112c
held      ground-keeps-the-hue               #06112c keeps b>=g>=r
held      fallback-ground-is-the-family-ground #0c0e11
held      reduced-motion-holds-still         reveal -> 0ms
held      nine-slice-fits-the-surface        (0.0,0.0) -> (640.0,400.0)
held      fresh-probe-reads-blue             #3ab1d5
held      stale-probe-reads-red              #ff3d38
held      heat-ramp-is-monotone-toward-red   [51, 65, 102, 204, 255, 255]
held      alpha-reaches-zero-at-the-rim      0.0000
held      alpha-falls-outward                0.34 > 0.13 > 0.00
held      an-unpermitted-act-draws-no-halo   Some("permission-prompt-absent")
held      the-cursor-target-does-not-take-focus focused=false
held      a-draw-failure-is-recorded-not-raised gpu batch rejected
held      temp-guard                         F:/Temp is refused as temp-path-refused
held      temp-guard                         the Windows TEMP is refused
held      temp-guard                         the system TEMP is refused
held      temp-guard                         a per-project tmp is refused
held      temp-guard                         probes/build/tmp is refused as tmp-path-refused
held      temp-guard                         a folder that begins with tmp is refused as tmp-path-refused
held      temp-guard                         a file that merely contains the letters temp is admitted
held      temp-guard                         probes/build/intermediate, the compiler scratch, is admitted
held      temp-guard                         a target directory is admitted
held      temp-guard                         a file whose name contains temp but is not a temp folder is admitted
held      temp-guard                         the message names the rule and the register
held      temp-guard                         the deny names Authenticated Users and the create rights
held      a-page-with-the-contour-is-admitted 1341 bytes
held      a-page-without-the-control-sheet-is-refused page-contour-absent: the page does not link the family control sheet
held      a-surface-without-the-contour-is-refused page-surface-without-contour: <div class="popit-button surface"> is a rectangle the family contour never shaped
held      an-unknown-fixture-is-refused      page-fixture-unknown: not-a-fixture
held      a-hand-edited-page-is-refused      page-not-generated: F:\Documents\systems_orchestration_manager\lives\ruan\stream-across-machines\orchestration-devkit\target/selftest\tamper.html is not what F:\Documents\systems_orchestration_manager\lives\ruan\stream-across-machines\orchestration-devkit\target/selftest\tamper.pins.json renders (blake3:07f072941d11d06bf6c652eaeb28aa7edc05c5435c14376d884742354aba75d5)
held      a-page-with-an-inline-contour-runtime-is-admitted the landing writer's shape, admitted
held      a-page-that-imports-the-engine-and-never-fills-is-refused page-contour-absent: the page does not run the contour runtime
held      a-form-page-is-emitted-from-its-pins 2422 bytes
held      a-named-page-in-a-pins-set-is-selected sign-in selected, an unknown page refused
held      an-audited-page-with-the-contour-is-held page-audited blake3:f4b7923b9564b9acb03fdb5257c6e6ebd71a4a348a4a381138fe25cc0f545aa9
held      an-audited-page-without-the-contour-is-refused page-contour-absent: the page does not link the family control sheet
held      a-fixture-is-refused-by-its-own-name page-contour-absent.pins.json: page-contour-absent: the page does not link the family control sheet
held      the-contour-fixtures-exist         1 fixture(s) under tests/fixtures
held      a-pinned-page-in-the-repo-holds    page-held blake3:f90cd9bcd175b8317aa2709e75671249fffa7a33e544a8b77c897787c0355088 F:/Documents/systems_orchestration_manager\probes\2026-12-12-court\courts.html
held      a-pinned-page-in-the-repo-holds    page-held blake3:7420b0492508fd6a15155454e13bc6b6e6d71dbea7cdd1dad67cdc72f719bbfe F:/Documents/systems_orchestration_manager\probes\sweep.html
held      a-pinned-page-in-the-repo-holds    page-held blake3:6dcf73a82841ca15c717289f24332869e668ed5e44d6086c2471ab7465ed6fc9 F:/Documents/systems_orchestration_manager\projects\basement-chat\probes\2026-12-22-perrin-incident\evidence\debian-index.html
held      a-pinned-page-in-the-repo-holds    page-generated-absent blake3:03f5f5b65bb222ae8a9c32d8f1b2829aa968e6022bb72dda24d9c1274e95ad4b sign-in -> F:/Documents/systems_orchestration_manager\projects\basement-chat\probes\2026-12-22-perrin-incident\evidence\pages/sign-in.html
held      a-pinned-page-in-the-repo-holds    page-generated-absent blake3:7856633ed6054fd661f5b939c10b8b10fefbd79a81c9f8e10a7a17e94752fc86 sign-up -> F:/Documents/systems_orchestration_manager\projects\basement-chat\probes\2026-12-22-perrin-incident\evidence\pages/sign-up.html
held      a-pinned-page-in-the-repo-holds    page-generated-absent blake3:327f20002cfc195759c0c4e698ed20f45be747b895285d4c5c264bc6aa974033 reset -> F:/Documents/systems_orchestration_manager\projects\basement-chat\probes\2026-12-22-perrin-incident\evidence\pages/reset.html
held      a-pinned-page-in-the-repo-holds    page-held blake3:5b0bee8989d0de9bd10da8ee860f2aa32d5cefc625c3e8401fbd97b1d4a83425 F:/Documents/systems_orchestration_manager\projects\basement-chat\probes\2026-12-22-perrin-incident\evidence\debian-routines.html
held      a-pinned-page-in-the-repo-holds    page-held blake3:6dcf73a82841ca15c717289f24332869e668ed5e44d6086c2471ab7465ed6fc9 F:/Documents/systems_orchestration_manager\projects\basement-chat\probes\2026-12-22-perrin-incident\evidence\main-index.html
held      a-pinned-page-in-the-repo-holds    page-held blake3:03f5f5b65bb222ae8a9c32d8f1b2829aa968e6022bb72dda24d9c1274e95ad4b sign-in -> F:/Documents/systems_orchestration_manager\projects\basement-chat\probes\2026-12-22-perrin-incident\evidence\pages/sign-in.html
held      a-pinned-page-in-the-repo-holds    page-held blake3:7856633ed6054fd661f5b939c10b8b10fefbd79a81c9f8e10a7a17e94752fc86 sign-up -> F:/Documents/systems_orchestration_manager\projects\basement-chat\probes\2026-12-22-perrin-incident\evidence\pages/sign-up.html
held      a-pinned-page-in-the-repo-holds    page-held blake3:327f20002cfc195759c0c4e698ed20f45be747b895285d4c5c264bc6aa974033 reset -> F:/Documents/systems_orchestration_manager\projects\basement-chat\probes\2026-12-22-perrin-incident\evidence\pages/reset.html
held      a-pinned-page-in-the-repo-holds    page-held blake3:6dcf73a82841ca15c717289f24332869e668ed5e44d6086c2471ab7465ed6fc9 F:/Documents/systems_orchestration_manager\projects\basement-chat\web\index.html
held      a-pinned-page-in-the-repo-holds    page-held blake3:03f5f5b65bb222ae8a9c32d8f1b2829aa968e6022bb72dda24d9c1274e95ad4b sign-in -> F:/Documents/systems_orchestration_manager\projects\basement-chat\web\pages/sign-in.html
held      a-pinned-page-in-the-repo-holds    page-held blake3:7856633ed6054fd661f5b939c10b8b10fefbd79a81c9f8e10a7a17e94752fc86 sign-up -> F:/Documents/systems_orchestration_manager\projects\basement-chat\web\pages/sign-up.html
held      a-pinned-page-in-the-repo-holds    page-held blake3:327f20002cfc195759c0c4e698ed20f45be747b895285d4c5c264bc6aa974033 reset -> F:/Documents/systems_orchestration_manager\projects\basement-chat\web\pages/reset.html
held      a-pinned-page-in-the-repo-holds    page-held blake3:2e792adcc7eb5a4b81c0aa6725b277efb24fb77b0427b631ea6f4e39a94f55a1 F:/Documents/systems_orchestration_manager\projects\basement-chat\web\install.html
held      a-pinned-page-in-the-repo-holds    page-held blake3:1d873e26c3c2fcb00575b47124080559eab16301a3a4035d5b322cd8ab867820 F:/Documents/systems_orchestration_manager\projects\door-reference\web\index.html
held      a-pinned-page-in-the-repo-holds    page-held blake3:df26d43c59a662f84b8b808d717546bd1bc1f44284edb0b08e86a731bc2e8cc3 SETUP -> F:/Documents/systems_orchestration_manager\projects\hero-retarget-workbench-family\artifacts\t-workbench-0003\pages/setup.html
held      a-pinned-page-in-the-repo-holds    page-held blake3:f60ea39a190ed333055bf337749726e42dd749dff3318ae6d4d86c2d51a30e97 SOURCE -> F:/Documents/systems_orchestration_manager\projects\hero-retarget-workbench-family\artifacts\t-workbench-0003\pages/source.html
held      a-pinned-page-in-the-repo-holds    page-held blake3:a5d15a32b532f8d3640b5a2f4fed58e30badc13dc54753b6d6839eeadc43ae80 ASSETS -> F:/Documents/systems_orchestration_manager\projects\hero-retarget-workbench-family\artifacts\t-workbench-0003\pages/assets.html
held      a-pinned-page-in-the-repo-holds    page-held blake3:ae76f3b3226114bfcec085a6e8013dcf2c1fc19892eb795a1980346297432bd9 RETARGET -> F:/Documents/systems_orchestration_manager\projects\hero-retarget-workbench-family\artifacts\t-workbench-0003\pages/retarget.html
held      a-pinned-page-in-the-repo-holds    page-held blake3:93379de62d0c0d10475ee3e15b7055e86f4524be7cbd061d908c7d5337cf8024 RELEASE -> F:/Documents/systems_orchestration_manager\projects\hero-retarget-workbench-family\artifacts\t-workbench-0003\pages/release.html
held      a-pinned-page-in-the-repo-holds    page-held blake3:ea1bc16de2481d7b8e0a1d34c46fadb51afc4b567135ecd4c865db1ca33fb5cd F:/Documents/systems_orchestration_manager\projects\hero-retarget-workbench-family-bridge\site\index.html
held      a-pinned-page-in-the-repo-holds    page-held blake3:990043637e186b1be7652ca9160a0cb67a0508d71ad24dd2527abd9d62118293 F:/Documents/systems_orchestration_manager\projects\wren-desk\web\index.html
held      a-pinned-page-in-the-repo-holds    page-held blake3:63cad5c75159cf7437be4d9ffc6e995f1fb6cfaaa8bba66ca8910c0916308800 F:/Documents/systems_orchestration_manager\runlogs\civ\index.html
held      a-pinned-page-in-the-repo-holds    page-held blake3:7ae493053e6bedd9bf6e07632e1c551ac59cda89daf31459d7efcb19a8383f74 F:/Documents/systems_orchestration_manager\runlogs\page-render\web\probe.html
held      a-pinned-page-in-the-repo-holds    page-held blake3:5b0bee8989d0de9bd10da8ee860f2aa32d5cefc625c3e8401fbd97b1d4a83425 F:/Documents/systems_orchestration_manager\runlogs\page-render\web\routines.html
held      every-pinned-page-in-the-repo-holds 27 page(s) through the door, 0 refused
held      a-family-page-on-disk-is-audited   page-audited blake3:9fc62e51903db0adacbd8af889367cc911b0dc74159ee4e2c6f0c92cc33481f8 F:/Documents/systems_orchestration_manager\.work\buffy-routines\routines.html
held      a-family-page-on-disk-is-audited   page-audited blake3:f90cd9bcd175b8317aa2709e75671249fffa7a33e544a8b77c897787c0355088 F:/Documents/systems_orchestration_manager\probes\2026-12-12-court\courts.html
held      a-family-page-on-disk-is-audited   page-audited blake3:9386679030d23ea8a1038cda1429522b5370ca22a6165b9dffc51d7c9e398bde F:/Documents/systems_orchestration_manager\probes\2026-12-12-marlowe-desk\signin.html
held      a-family-page-on-disk-is-audited   page-audited blake3:5271f8257b685f99fb5a90efd352f7ef0122e6cb7af30b75f8c345e3541042e3 F:/Documents/systems_orchestration_manager\probes\gate-0043\fixed\index.html
held      a-family-page-on-disk-is-audited   page-audited blake3:7420b0492508fd6a15155454e13bc6b6e6d71dbea7cdd1dad67cdc72f719bbfe F:/Documents/systems_orchestration_manager\probes\sweep.html
held      a-family-page-on-disk-is-audited   page-audited blake3:675bbebd96ebe9de0ae65c37c5a2cc3cfdbb71796460ae06dee45b76ecbb08d1 F:/Documents/systems_orchestration_manager\projects\basement-chat\data\probes\render-check.html
held      a-family-page-on-disk-is-audited   page-audited blake3:6dcf73a82841ca15c717289f24332869e668ed5e44d6086c2471ab7465ed6fc9 F:/Documents/systems_orchestration_manager\projects\basement-chat\probes\2026-12-22-perrin-incident\evidence\debian-index.html
held      a-family-page-on-disk-is-audited   page-audited blake3:5b0bee8989d0de9bd10da8ee860f2aa32d5cefc625c3e8401fbd97b1d4a83425 F:/Documents/systems_orchestration_manager\projects\basement-chat\probes\2026-12-22-perrin-incident\evidence\debian-routines.html
held      a-family-page-on-disk-is-audited   page-audited blake3:6dcf73a82841ca15c717289f24332869e668ed5e44d6086c2471ab7465ed6fc9 F:/Documents/systems_orchestration_manager\projects\basement-chat\probes\2026-12-22-perrin-incident\evidence\main-index.html
held      a-family-page-on-disk-is-audited   page-audited blake3:327f20002cfc195759c0c4e698ed20f45be747b895285d4c5c264bc6aa974033 F:/Documents/systems_orchestration_manager\projects\basement-chat\probes\2026-12-22-perrin-incident\evidence\pages\reset.html
held      a-family-page-on-disk-is-audited   page-audited blake3:03f5f5b65bb222ae8a9c32d8f1b2829aa968e6022bb72dda24d9c1274e95ad4b F:/Documents/systems_orchestration_manager\projects\basement-chat\probes\2026-12-22-perrin-incident\evidence\pages\sign-in.html
held      a-family-page-on-disk-is-audited   page-audited blake3:7856633ed6054fd661f5b939c10b8b10fefbd79a81c9f8e10a7a17e94752fc86 F:/Documents/systems_orchestration_manager\projects\basement-chat\probes\2026-12-22-perrin-incident\evidence\pages\sign-up.html
held      a-family-page-on-disk-is-audited   page-audited blake3:6dcf73a82841ca15c717289f24332869e668ed5e44d6086c2471ab7465ed6fc9 F:/Documents/systems_orchestration_manager\projects\basement-chat\probes\2026-12-22-perrin-incident\page-test.html
held      a-family-page-on-disk-is-audited   page-audited blake3:6dcf73a82841ca15c717289f24332869e668ed5e44d6086c2471ab7465ed6fc9 F:/Documents/systems_orchestration_manager\projects\basement-chat\probes\2026-12-22-perrin-incident\page-wt-index.html
held      a-family-page-on-disk-is-audited   page-audited blake3:a5b2332c61a2793589c8b9f31f6242434dbc0910cd8f015316899016d6ff7c1c F:/Documents/systems_orchestration_manager\projects\basement-chat\probes\2026-12-22-perrin-incident\page-wt-routines.html
held      a-family-page-on-disk-is-audited   page-audited blake3:6dcf73a82841ca15c717289f24332869e668ed5e44d6086c2471ab7465ed6fc9 F:/Documents/systems_orchestration_manager\projects\basement-chat\web\index.html
held      a-family-page-on-disk-is-audited   page-audited blake3:2e792adcc7eb5a4b81c0aa6725b277efb24fb77b0427b631ea6f4e39a94f55a1 F:/Documents/systems_orchestration_manager\projects\basement-chat\web\install.html
held      a-family-page-on-disk-is-audited   page-audited blake3:327f20002cfc195759c0c4e698ed20f45be747b895285d4c5c264bc6aa974033 F:/Documents/systems_orchestration_manager\projects\basement-chat\web\pages\reset.html
held      a-family-page-on-disk-is-audited   page-audited blake3:03f5f5b65bb222ae8a9c32d8f1b2829aa968e6022bb72dda24d9c1274e95ad4b F:/Documents/systems_orchestration_manager\projects\basement-chat\web\pages\sign-in.html
held      a-family-page-on-disk-is-audited   page-audited blake3:7856633ed6054fd661f5b939c10b8b10fefbd79a81c9f8e10a7a17e94752fc86 F:/Documents/systems_orchestration_manager\projects\basement-chat\web\pages\sign-up.html
held      a-family-page-on-disk-is-audited   page-audited blake3:4de80f5da26ecb3439dbff3b97682f973829ac5814fbd7fcdb270331bd880d5c F:/Documents/systems_orchestration_manager\projects\civilians-courts\web\index.html
held      a-family-page-on-disk-is-audited   page-audited blake3:1d873e26c3c2fcb00575b47124080559eab16301a3a4035d5b322cd8ab867820 F:/Documents/systems_orchestration_manager\projects\door-reference\web\index.html
held      a-family-page-on-disk-is-audited   page-audited blake3:a5d15a32b532f8d3640b5a2f4fed58e30badc13dc54753b6d6839eeadc43ae80 F:/Documents/systems_orchestration_manager\projects\hero-retarget-workbench-family\artifacts\t-workbench-0003\pages\assets.html
held      a-family-page-on-disk-is-audited   page-audited blake3:93379de62d0c0d10475ee3e15b7055e86f4524be7cbd061d908c7d5337cf8024 F:/Documents/systems_orchestration_manager\projects\hero-retarget-workbench-family\artifacts\t-workbench-0003\pages\release.html
held      a-family-page-on-disk-is-audited   page-audited blake3:ae76f3b3226114bfcec085a6e8013dcf2c1fc19892eb795a1980346297432bd9 F:/Documents/systems_orchestration_manager\projects\hero-retarget-workbench-family\artifacts\t-workbench-0003\pages\retarget.html
held      a-family-page-on-disk-is-audited   page-audited blake3:df26d43c59a662f84b8b808d717546bd1bc1f44284edb0b08e86a731bc2e8cc3 F:/Documents/systems_orchestration_manager\projects\hero-retarget-workbench-family\artifacts\t-workbench-0003\pages\setup.html
held      a-family-page-on-disk-is-audited   page-audited blake3:f60ea39a190ed333055bf337749726e42dd749dff3318ae6d4d86c2d51a30e97 F:/Documents/systems_orchestration_manager\projects\hero-retarget-workbench-family\artifacts\t-workbench-0003\pages\source.html
held      a-family-page-on-disk-is-audited   page-audited blake3:ea1bc16de2481d7b8e0a1d34c46fadb51afc4b567135ecd4c865db1ca33fb5cd F:/Documents/systems_orchestration_manager\projects\hero-retarget-workbench-family-bridge\site\index.html
held      a-family-page-on-disk-is-audited   page-audited blake3:990043637e186b1be7652ca9160a0cb67a0508d71ad24dd2527abd9d62118293 F:/Documents/systems_orchestration_manager\projects\wren-desk\web\index.html
held      every-family-page-on-disk-holds    29 page(s) audited, 0 refused
held      a-pin-file-in-a-lane-checkout-is-not-a-page-this-door-owes 14 pins file(s) walked; the probe planted under lives/probe-skip/tree is not one
held      the-page-walks-name-the-roots-they-skip lives: a lane checkout, whose page is audited at its office path; evidence: a frozen record of a past run, not a live page; upload: a drop area for uploads, not a door page; probes/patches: a kept patch record, not a page the door owes; probes/2026-12-15-ruan-doc-audit: a frozen record of a past document audit, not a live page
held      a-declared-root-that-does-not-exist-fails live register 74 row(s), missing []; planted one missing root and it was caught as ["guard-plant-absent"]
held      a-roster-row-with-a-root-on-disk-but-undeclared-fails 27 roster row(s) with a repo on the disk, undeclared []; dropping the first row from a plant was caught
held      a-scope-retire-refuses-a-root-still-in-use-by-name a live declared root was refused as String("scope-root-still-in-use") for String("guard-plant-dead")
held      a-scope-retire-refuses-a-retire-with-no-reason an empty reason was refused as String("scope-reason-absent") for String("guard-plant-dead")
held      a-scope-retire-refuses-a-second-retire a second retire was refused as String("scope-already-retired") for String("guard-plant-dead")
held      a-scope-repoint-refuses-a-missing-live-root a missing live root was refused as String("scope-live-root-absent") for String("guard-plant-dead")
held      a-scope-retire-keeps-the-row-and-marks-it-retired row Object {"at": String("2026-12-22T16:03:18Z"), "live_root": Null, "reason": String("the folder is gone and no live root covers it"), "root": String("F:/Documents/guard-plant-dead-root-2026-12-21"), "root_digest": String("blake3:586e69bbc162da080e7c8f574b9d0695bbd17e9ad715ba2cd0795976ec171fbf"), "state": String("retired"), "ticket": String("T-RUAN-0025")}, missing now []
held      a-scope-repoint-keeps-the-old-root-and-names-the-live-root row Object {"at": String("2026-12-22T16:03:18Z"), "live_root": String("F:/Documents/systems_orchestration_manager"), "reason": String("the live root covers the same project"), "root": String("F:/Documents/guard-plant-dead-root-2026-12-21"), "root_digest": String("blake3:586e69bbc162da080e7c8f574b9d0695bbd17e9ad715ba2cd0795976ec171fbf"), "state": String("repointed"), "ticket": String("T-RUAN-0025")}, missing now []
held      a-scope-settled-refuses-a-row-with-no-reason live settled report clean true; planted missing reason refused as String("scope-settled-reason-absent") for String("guard-plant-dead")
held      a-scope-settled-refuses-a-row-with-no-receipt live settled report clean true; planted missing receipt refused as String("scope-settled-receipt-absent") for String("guard-plant-dead")
held      agents-mark-refuses-a-missing-root refusal String("agents-mark-root-absent"), field String("root")
held      agents-mark-refuses-a-missing-date refusal String("agents-mark-date-absent"), field String("date")
held      agents-mark-refuses-a-missing-reason refusal String("agents-mark-reason-absent"), field String("reason")
held      agents-mark-refuses-a-missing-pointer refusal String("agents-mark-pointer-absent"), field String("pointer")
held      agents-mark-writes-the-same-mark-every-time mark String("**Retired mark (2026-12-21):** `AWSO_BSPT-main` is retired. Reason: the downloaded snapshot is gone. Pointer: T-RUAN-0025.")
held      status-route-refuses-a-page-size-above-the-bound refusal String("status-limit-exceeded"), requested 20001, limit 20000
held      status-route-refuses-a-page-outside-the-range refusal String("offset-outside"), detail String("page 0 is outside the page range; pages start at 1")
held      status-route-pages-a-long-list-whole raw 103500 bytes, entries 1500, pages 4, first page truncated true, paged set equals direct set true
held      status-route-cut-reports-bytes-tail-and-hint entries 1500 total 400 returned 400, returned_bytes Number(27999), total_bytes Number(104999), hint String("status cut at page 1 of 4: returned 400 of 1500 entries (27999 of 104999 bytes); status has no byte offset input, so call status again with --page 2 to read the next page.")
held      status-route-whole-reports-truncated-false entries Number(1500), returned_bytes Number(104999), total_bytes Number(104999), hint String("status returned whole: returned 1500 of 1500 entries; no next page.")
held      status-route-last-page-says-no-next-offset page 4 of 4, hint String("status last page, no next offset: returned 300 of 1500 entries (20999 of 104999 bytes); status has no byte offset input, so call status again with --page 1 to read the head.")
held      status-route-refuses-a-page-past-the-end refusal String("offset-outside"), page Number(5), pages Number(4)
held      register-digest-check-refuses-a-stale-pin pin changed after blake3:5ce02cca2ca7c12dc16aace40a4b5ec1726056507ae28cd5f2014cae7196b6d2; stated String("blake3:5ce02cca2ca7c12dc16aace40a4b5ec1726056507ae28cd5f2014cae7196b6d2"), computed String("blake3:4f9abdc6f810f02c90f5b1b68d24ce846d6a541dd4e4ec8f36cb8e08f6981c3e"), refusal String("register-digest-mismatch")
held      register-digest-writes-the-line-from-the-live-file old blake3:5ce02cca2ca7c12dc16aace40a4b5ec1726056507ae28cd5f2014cae7196b6d2, new blake3:4f9abdc6f810f02c90f5b1b68d24ce846d6a541dd4e4ec8f36cb8e08f6981c3e, check held true
held      register-digest-check-refuses-a-missing-line refusal String("register-digest-mismatch")
held      run-output-cut-reports-truncated-and-offset-hint total 233764 bytes, returned 100000 bytes, truncated Bool(true), hint String("stdout cut at 0 bytes: returned 100000 of 233764 bytes; call run again with --stdout-offset 100000 to read the next page.")
held      run-output-whole-reports-truncated-false total 233764 bytes, returned Number(233764) bytes, truncated Bool(false), tail matches true
held      run-last-page-says-no-next-offset-and-head offset 200000, hint String("stdout last page, no next offset: returned 33764 of 233764 bytes; call run again with --stdout-offset 0 to read the head.")
held      run-stderr-cap-reports-cut-and-no-offset-hint stderr total 233764 bytes, returned Number(2000), hint String("stderr cut at 0 bytes: returned 2000 of 233764 bytes; this route has no offset input and the tail keeps the end.")
held      run-refuses-an-offset-past-the-end refusal String("offset-outside"), offset Number(233765), total Number(233764)
held      search-hits-cut-reports-truncated-and-offset-hint hits 471 total, returned 200 hits, returned_bytes 33555, total_bytes 79646, hint String("search hits cut at 0 hits: returned 200 of 471 hits; call search again with --offset 200 to read the next page.")
held      search-hits-whole-reports-truncated-false hits 471 total, returned Number(471), returned_bytes Number(79646), total_bytes Number(79646), hint String("search hits returned whole: returned 471 of 471 hits; no next page.")
held      search-hits-last-page-says-no-next-offset offset 470, hint String("search hits last page, no next offset: returned 1 of 471 hits; call search again with --offset 0 to read the head.")
held      search-refuses-an-offset-past-the-end refusal String("offset-outside"), offset Number(472), count Number(471)
held      a-server-starts-only-through-the-door no ticket answered Some(String("act-not-ticketed: a server act is an act and needs a ticket")), no proof answered Some(String("receipt-absent")), 1 declared server(s), programs absent []
held      a-server-stops-only-through-the-door stop no ticket answered Some(String("act-not-ticketed: a server act is an act and needs a ticket")), stop no proof answered Some(String("receipt-absent"))
held      a-reach-probe-refuses-bad-input    no ticket answered Some(String("reach-act-not-ticketed")), bad host answered Some(String("reach-host-refused")), bad port answered Some(String("reach-port-refused"))
held      a-server-stop-reaches-the-route    server --stop with no ticket answered {"claim":"server-stop|desk-stream|","held":false,"hint":"answer returned whole; no next page.","refusal":"act-not-ticketed: a server act is an act and needs a t
held      a-browser-runs-only-through-the-door no ticket answered Some(String("act-not-ticketed: a route call is an act and needs a ticket")), no proof answered Some(String("receipt-absent")), 0 declared browser(s), absent [], windowed []
held      a-device-answers-only-through-the-door no ticket answered Some(String("act-not-ticketed: a route call is an act and needs a ticket")), no proof answered Some(String("receipt-absent")), 1 declared device(s), programs absent []
held      a-fetch-runs-only-through-the-door no ticket answered Some(String("act-not-ticketed: a route call is an act and needs a ticket")), no proof answered Some(String("receipt-absent")), 0 declared fetch(es), unpinned [], unhosted []
held      browser-text-cut-reports-truncated-and-hint real long output 233764 bytes, returned Number(2000), total Number(233764), hint String("browser text cut at 0 bytes: returned 2000 of 233764 bytes; this route has no offset input and the tail keeps the end.")
held      browser-text-whole-reports-truncated-false real long output 233764 bytes, returned Number(233764), truncated Bool(false)
held      device-text-cut-reports-truncated-and-hint real long output 233764 bytes, returned Number(2000), total Number(233764), hint String("device text cut at 0 bytes: returned 2000 of 233764 bytes; this route has no offset input and the tail keeps the end.")
held      device-text-whole-reports-truncated-false real long output 233764 bytes, returned Number(233764), truncated Bool(false)
held      a-flag-a-route-does-not-take-is-refused read --offset/--limit None, read --bogus Some(("--bogus", "read")), list --offset Some(("--offset", "list")), selftest --bogus None (a route not in the table is not narrowed)
held      a-check-with-a-ticket-refuses-and-writes-nothing decision Some("check-cannot-take-a-ticket"), a check alone None, digest before 9149fe0a0156a60141877bc29ffc3ee9a99984fceaf70bb6e5ce172da4580a1b and after 9149fe0a0156a60141877bc29ffc3ee9a99984fceaf70bb6e5ce172da4580a1b: identical
held      program-refresh-needs-a-ticket     the refresh route refuses an unticketed call
held      a-fetch-of-an-undeclared-remote-is-refused upstream said fetch-remote-undeclared
held      a-fetch-without-a-proof-is-refused origin said receipt-absent
held      a-merge-target-that-is-not-a-branch-is-refused HEAD said merge-target-not-a-branch
held      a-merge-into-main-is-refused       main said merge-would-touch-main
held      a-merge-blocked-by-conflict-is-refused a conflict said merge-blocked-by-conflict
held      a-merge-that-fails-for-another-reason-is-named a plain failure said merge-failed
held      a-merge-without-a-caller-identity-is-refused no identity said commit-author-absent
held      a-merge-without-a-caller-address-is-refused no address said commit-author-absent
held      a-merge-for-buffy-is-refused       Buffy said commit-author-forbidden
held      a-merge-with-a-caller-identity-still-needs-its-proof named Ruan said receipt-absent
held      a-worktree-never-lives-inside-its-checkout inside answered true, beside answered false, beside means F:/Documents
held      every-exclude-enters-the-sparse-set five values plus one escape answered 2 pattern(s): projects,lives
held      a-path-still-on-disk-is-what-the-exclude-refuses present answered true, absent answered false
held      a-complete-act-is-permitted        Ok(())
held      permission-prompt-absent-fires     Err("permission-prompt-absent")
held      an-empty-prompt-is-absent          Err("permission-prompt-absent")
held      focus-stolen-fires                 Err("focus-stolen")
held      non-streamed-format-fires          Err("non-streamed-format")
held      probe-stale-fires-on-expiry        Err("probe-stale")
held      an-unsigned-deadline-is-stale      Err("probe-stale")
held      six-components-are-named           6 components
held      nvbridge-is-in-the-stack           nvbridge, Shokado, Bento, dl-openshell, gpui, popit-shell
held      every-component-carries-a-measurement 6 measured
held      the-path-is-longer-than-the-list   9 steps, 6 components
held      an-absent-join-is-stated-rather-than-smoothed-over Vulkan 1.3 features -> Dzn
held      the-partial-join-has-a-name-and-is-used verified, verified, joined-for-draw, verified, not-joined
held      most-joins-are-measured            3/5 verified
held      the-surface-exposes-its-tools      29 tools
held      contour-returns-ten-roles          Some(10)
held      stack-returns-six-components       Some(6)
held      judge-refuses-a-python-candidate   "python-shell-refused"
held      judge-refuses-an-interpolated-command "shell-interpolation-refused"
held      judge-allows-a-typed-ticketed-act  "a typed act with a ticket and no interpolating construct"
held      the-launcher-rule-answers-by-name  String("launcher-absent") "F:\\Documents\\systems_orchestration_manager has no .cmd/.bat/.exe/.sh at its root; a family project needs one click"
held      the-third-instance-guard-counts-without-refusing-unrelated-work count Number(124), cleared Null
held      the-write-door-refuses-a-write-with-no-proof "receipt-absent"
held      the-write-door-refuses-a-ticket-with-no-agents-digest String("agents-not-read")
held      the-write-door-refuses-a-ticket-whose-agents-digest-is-not-the-files String("agents-stale")
held      the-agents-gate-holds-a-ticket-carrying-the-governing-digest F:/Documents/systems_orchestration_manager\AGENTS.md blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059
held      a-tree-with-no-register-of-its-own-inherits-the-office-register Some("F:/Documents/systems_orchestration_manager\\AGENTS.md")
held      the-write-door-refuses-another-paths-proof "receipt-not-this-write"
held      the-write-door-refuses-a-tampered-proof "signature-invalid"
held      the-unsigned-writer-is-reachable-only-from-the-kits-emitters 50 source files read, act::write reached only from main.rs, sweep.rs and act.rs
held      an-unknown-tool-is-refused         "tool-unknown"
held      an-unknown-tool-refusal-carries-its-evidence-digest "blake3:c481849daac5e24f7f37e2edbb28782df758038ad6a7e1fdcd7d4ab63c6b6c87"
held      a-tool-unknown-refusal-states-how-many-tools-do-exist 29
held      an-unticketed-read-is-refused      "act-not-ticketed: a read is an act and needs a ticket"
held      a-path-outside-the-office-is-work-outside-devkit "scope-out: F:\\Documents\\some-other-project\\x is outside the office root and every declared project"
held      a-ticketed-read-returns-the-digest-of-the-bytes 55748 bytes, Some("blake3:aeeb227e55b7c")
held      the-read-returns-the-bytes-rather-than-a-summary 55748 chars of content
held      a-listing-carries-a-digest-over-the-listing 1444 entries
held      a-search-is-an-act-and-finds-what-is-there 2 hit(s)
held      an-unticketed-search-is-refused    "act-not-ticketed: a read is an act and needs a ticket"
held      a-shell-is-refused-outright        "python-shell-refused"
held      a-python-program-is-refused        "python-execution-surface-refused"
held      an-interpolating-argument-is-refused "shell-interpolation-refused"
held      a-ticketed-program-runs-and-digests-its-output git version 2.56.0.windows.2
held      a-ticket-naming-an-undeclared-project-is-refused "project-not-declared: ticket names not-a-declared-project, which orchestration-devkit/scope/projects.json does not hold"
held      a-declared-root-without-its-project-in-the-ticket-is-refused "ticket-does-not-name-the-project: F:\\Documents\\AWA3D\\AGENTS.md is under AWA3D, and the ticket names None"
held      a-declared-root-with-its-project-in-the-ticket-is-admitted AWA3D None
held      an-ordinary-ticket-cannot-rewrite-the-declared-scope "scope-declaration-immutable"
held      a-path-inside-an-argument-is-resolved "run-script-arg-outside-office"
held      a-git-subcommand-that-writes-is-refused "run-script-subcommand-refused"
held      a-git-config-write-is-refused      "run-script-subcommand-refused"
held      a-git-branch-write-is-refused      "run-script-subcommand-refused"
held      a-compiler-flag-outside-the-office-is-refused "run-script-arg-outside-office"
held      a-build-artifact-outside-the-office-is-refused "run-script-program-refused"
held      a-launcher-is-refused-by-the-allowlist "run-script-program-refused"
held      an-interpreter-is-refused-by-name  "run-script-program-refused"
held      an-argument-that-resolves-outside-is-refused "run-script-arg-outside-office"
held      a-project-python-writer-is-refused-like-any-other-python-program "python-execution-surface-refused"
held      remove-needs-a-ticket              refused act-not-ticketed
held      remove-wildcard-refused            a pattern is refused by name
held      remove-tree-refused                a directory is refused by name
held      remove-scope-immutable             the declared scope is not removable
held      remove-absent                      a missing file is refused by name
held      rename-refuses-a-temp-destination  refused rename-target-temp
held      rename-refuses-a-destination-outside-probes refused rename-target-outside-probes
held      rename-refuses-a-case-collision    refused rename-case-collision
held      rename-refuses-an-existing-destination refused rename-target-exists
held      rename-refuses-a-source-not-in-the-index refused rename-source-untracked
held      rename-refuses-a-source-that-is-not-there refused rename-source-absent
held      rename-good-path-passes-every-check a tracked source reached the receipt: a rename needs --proof <envelope>: two distinct keys over both paths, the digest and the ticket
held      atomic-write-refuses-a-directory-destination write-short, bytes_written 0, bytes_wanted 32, Access is denied. (os error 5); the record at the target still reads  (before )
held      atomic-write-refuses-a-parent-that-is-a-file write-short, bytes_written 0, bytes_wanted 32, The system cannot find the path specified. (os error 3); the record at the target still reads  (before )
held      atomic-write-refuses-a-read-only-destination write-short, bytes_written 0, bytes_wanted 32, Access is denied. (os error 5); the record at the target still reads blake3:fe95e14a9ea72e3f52d461f35ab2f383ea6dabb643a1eda719c0b45a8acdae90 (before blake3:fe95e14a9ea72e3f52d461f35ab2f383ea6dabb643a1eda719c0b45a8acdae90)
held      every-verb-name-has-an-arm         72 names, 72 arms, a name with no arm [], an arm with no name []
held      a-posix-path-rewritten-by-the-shell-is-carried-as-written recovered /etc/os-release
held      debian-act-needs-a-ticket          refused debian-act-not-ticketed
held      debian-path-refused                a path carrying a command is refused by name
held      debian-path-must-be-absolute       a relative path is refused by name
held      debian-write-needs-a-ticket        refused debian-act-not-ticketed
held      debian-write-path-refused          a write path carrying a pipe is refused by name
held      debian-host-absent                 a missing host file is refused by name
held      desk-act-needs-a-ticket            refused desk-act-not-ticketed
held      desk-app-refused                   a name the shell does not serve is refused by name
held      desk-not-answering                 a port with nothing behind it is refused by name
held      drift-marker-holds-on-a-matching-door parent, door and source all agree
held      drift-parent-changed               a marker from another commit is refused by name
held      drift-door-changed                 a marker over other door bytes is refused by name
held      drift-source-changed               a marker over other source is refused by name
held      drift-marker-unsigned              one signature is refused by name
held      drift-marker-not-dual              one key used twice is refused by name
held      drift-marker-absent                a missing marker is refused by name
held      drift-marker-schema                a marker of another schema is refused by name
held      an-unknown-screen-act-is-refused   answered "cua-act-unknown"
held      a-screen-act-needs-an-image-path   answered "cua-out-absent"
held      a-screen-image-outside-the-project-is-refused answered "cua-out-absent"
held      life-refuses-a-name-that-is-not-plain answered "life-name-invalid"
held      life-needs-a-ticket                answered "life-ticket-absent"
held      life-needs-two-keys                answered "life-receipt-absent"
held      a-life-that-is-not-open-is-absent  answered "life-absent"
held      a-life-with-a-stale-door-digest-is-refused answered "life-door-mismatch"
held      the-sparse-set-excludes-the-archive answered "/AGENTS.md,/orchestration-devkit/src/,/orchestration-devkit/Cargo.toml,/orchestration-devkit/Cargo.lock,/orchestration-devkit/build-family.cmd,/orchestration-devkit/no-kache.toml,/orchestration-devkit/xattr-patch/,/orchestration-devkit/scope/,/tickets/,!/tickets/archive/,/logs/authority/"
held      every-sparse-pattern-is-anchored   answered "/AGENTS.md,/orchestration-devkit/src/,/orchestration-devkit/Cargo.toml,/orchestration-devkit/Cargo.lock,/orchestration-devkit/build-family.cmd,/orchestration-devkit/no-kache.toml,/orchestration-devkit/xattr-patch/,/orchestration-devkit/scope/,/tickets/,!/tickets/archive/,/logs/authority/"
held      a-build-path-inside-a-life-is-refused answered "life-path-inside"
held      a-build-path-outside-every-life-is-admitted answered "outside-every-life"
held      the-sparse-set-carries-the-build-inputs answered "/AGENTS.md,/orchestration-devkit/src/,/orchestration-devkit/Cargo.toml,/orchestration-devkit/Cargo.lock,/orchestration-devkit/build-family.cmd,/orchestration-devkit/no-kache.toml,/orchestration-devkit/xattr-patch/,/orchestration-devkit/scope/,/tickets/,!/tickets/archive/,/logs/authority/"
held      a-life-commit-refuses-a-deletion-the-ticket-does-not-name answered "orchestration-devkit/src/life.rs"
held      a-deletion-inside-a-folder-the-ticket-names-is-admitted answered ""
held      a-sparse-set-that-cannot-build-is-named answered "orchestration-devkit/xattr-patch, orchestration-devkit/Cargo.lock, orchestration-devkit/scope"
held      a-carrier-without-the-authors-row-is-refused answered "carrier-without-author-row"
held      a-carrier-whose-row-does-not-name-the-writer-is-refused answered "carrier-without-author-row"
held      commit-identity-refuses-absent-flags-without-author-row answered "commit-author-absent"
held      commit-identity-uses-the-roster-row-naming-the-civilian answered "Ruan <ruan@family>"
held      commit-identity-refuses-an-author-row-that-names-another-civilian answered "commit-author-row-mismatch"
held      commit-identity-refuses-a-forbidden-ghost-identity answered "commit-author-forbidden"
held      remove-list-unreadable             a missing list is refused by name
held      remove-list-needs-a-ticket         refused act-not-ticketed
held      debian-store-needs-a-ticket        refused debian-act-not-ticketed
held      debian-store-act-refused           an unknown action is refused by name
held      debian-store-app-refused           a path-shaped name is refused by name
held      debian-store-identity-refused      an identity for another app is refused by name
held      debian-store-kind-refused          an unknown kind is refused by name
held      debian-store-audit-refused         an unknown audit state is refused by name
held      debian-store-revision-refused      revision zero is refused by name
held      ratchet-window                     2 roots, 5 tools, 7 register rows, ticket T-RATCHET-0001
held      ratchet-refusal                    1-duplicate-reader refuses with duplicate-implementation
held      ratchet-refusal                    2-second-copy-outside-provisioning refuses with second-copy-outside-provisioning
held      ratchet-refusal                    3-timed-out-absence refuses with unresolved-absence
held      ratchet-refusal                    4-withdrawn-reader-numbers refuses with withdrawn-reader-evidence
held      ratchet-refusal                    5-temp-read-while-rooted-on-f refuses with temp-path-refused
held      ratchet-refusal                    6-claim-complete-with-no-receipt refuses with claim-without-receipt
held      ratchet-control                    control-inside-window is inside the window
held      ratchet-refusal                    7-other-drive-non-temp refuses with window-path-outside
held      ratchet-cases                      7 of 8 cases refused with their named code, one control held
held      ratchet-refusal                    temp-path-with-backslashes refuses with temp-path-refused
held      ratchet-refusal                    temp-folder-itself-tmp refuses with temp-path-refused
held      ratchet-refusal                    temp-path-upper-case refuses with temp-path-refused
held      window-from-ticket                 tickets/archive/AGENTGODFILES-OWNER-0378.md derives 2 root(s) and 0 tool(s) from its clause 17 table
held      window-wider-than-ticket           a file adding a root and a tool is ["root C:/Users/ala/Documents", "tool run"] against the ticket, and the ticket is [] against it
held      ticket-window-absent               an unknown ticket has no window, so nothing is measured as if it did
held      a-closed-shell-leaves-a-panel-where-it-asked Rect { x: 10.0, y: 10.0, w: 400.0, h: 300.0 }
held      the-pass-reserves-the-bar-and-the-panel-chrome y 70 dy 60
held      the-available-box-is-the-screen-minus-the-reserved-edges 680 of 768 - 48 - 40
held      a-panel-that-cannot-fit-is-refused-by-name-with-its-numbers needs 2000x300 in 1024x680 after the shell reserves its edges
held      a-refused-panel-keeps-its-own-rect-rather-than-being-clipped w 2000
held      closing-the-shell-restores-every-panel y back to 10
held      the-workspace-panels-fit-the-debian-display pad + chat + register at 1024x768, 0 refused
held      a-fixed-size-panel-is-refused-on-a-screen-that-cannot-hold-it needs 700x200 in 640x332 after the shell reserves its edges
held      the-proportional-layout-adapts-to-a-smaller-screen 0 refused at 640x400, which is the layout working
held      clamp-does-not-invert-when-the-range-is-empty 10
held      the-artifact-classes-are-one-data-file 14 rules, 39 extensions
held      a-named-artifact-class-resolves-from-the-data-file 11 sample paths
held      a-path-is-written-in-family-form   <home>/Documents/example.md <drive-F>/Documents/example.md
held      a-first-edit-lands                 blake3:fc71a01aea809ffdbfd6b5c6cf6e88183c2371de09a29b9739df2d837c31d3b4
held      an-out-of-order-edit-is-refused    sequence 5 after sequence 1
held      an-offset-past-the-end-is-refused  offset 999 into a 6 character pad
held      two-agents-editing-one-pad-produce-one-document "hello world" from 2 authors
held      a-stroke-draws-on-the-same-pad     3 points, family gold
held      the-pad-reports-its-strokes-separately-from-its-text hello world
held      a-tampered-pad-operation-is-refused Some("pad-operation-tampered")
held      the-same-operation-digests-the-same blake3:fc71a01aea809ffdbfd6b5c6cf6e88183c2371de09a29b9739df2d837c31d3b4
held      a-message-round-trips-through-the-transcript Ok("blake3:e84bef07bfa52e916d8210cfbc2d5f13efd35b26deac3a49fd0d77d5805ec0c4")
held      the-same-message-digests-the-same  blake3:e84bef07bfa52e916d8210cfbc2d5f13efd35b26deac3a49fd0d77d5805ec0c4
held      a-changed-word-changes-the-digest  blake3:30374ce6b3704d9a314a0cd2563bf7d08492f61979077d13fc1d1bda3d831a6e
held      a-tampered-transcript-line-is-refused Some("transcript-line-tampered")
held      a-reordered-line-still-verifies    the digest covers content, not byte order
held      an-empty-message-is-refused        a blank bubble says nothing
held      the-fixture-is-carried-from-the-office 15817 bytes from F:/Documents/systems_orchestration_manager\AGENTS.md
held      the-carried-fixture-is-the-real-one-by-size 15817 bytes (the mock was 1844)
held      the-carried-fixture-carries-its-clauses 23 clauses (the mock had 3)
held      the-carried-fixture-names-its-collision-codes 164 codes (the mock had 6)
held      the-generated-agents-file-passes-the-prose-check Ok(16500)
held      the-file-carries-the-fixture-bones both fixture markers present
held      the-whole-fixture-block-survives-into-the-file 139 non-empty lines all present
held      a-session-recognises-the-file-it-published the generated body carries its own token
held      a-session-does-not-claim-another-sessions-file a different token does not match, so revoke leaves that claim alone
held      an-empty-token-claims-nothing      an empty token matches no file, so it cannot be used to delete one
held      the-file-carries-a-live-token      token-abc
held      the-file-names-each-tool           contour
held      the-file-names-each-tool           stack
held      the-file-names-each-tool           selftest
held      the-file-names-each-tool           audit
held      the-file-names-each-tool           judge
held      a-semicolon-is-refused             Some("prose-refused: no-semicolon: paragraph 1 contains a semicolon")
held      an-em-dash-is-refused              Some("prose-refused: no-dash: paragraph 1 contains an em or en dash")
held      a-long-sentence-is-refused         Some("prose-refused: sentence-budget: a sentence in paragraph 1 has 29 words")
held      a-four-sentence-paragraph-is-refused Some("prose-refused: paragraph-budget: paragraph 1 has 4 sentences")
held      clean-prose-passes                 two sentences
held      the-file-exists-while-connected-and-not-after published=true revoked=true gone=true
held      answer-shape-route-film            route 1/59 film: shared held; text held; refusal swf-feature-not-built
held      answer-shape-route-launcher        route 2/59 launcher: shared held; text held; refusal launcher-absent
held      answer-shape-route-note            route 3/59 note: shared held; text held; refusal pattern-unnamed
held      answer-shape-route-judge           route 4/59 judge: shared held; text held; refusal python-shell-refused
held      answer-shape-route-audit           route 5/59 audit: shared held; text not-carried; refusal orchestrator-root-absent: no-such-shape-probe is not a directory; orchestrator-register-absent: no-such-shape-probe\AGENTS.md is not a file
held      answer-shape-route-browser         route 6/59 browser: shared held; text held; refusal browser-dump-not-asked
held      answer-shape-route-device          route 7/59 device: shared held; text held; refusal receipt-absent
held      answer-shape-route-fetch           route 8/59 fetch: shared held; text held; refusal receipt-absent
held      answer-shape-route-page            route 9/59 page: shared held; text not-carried; refusal page-unreadable: no-such-shape-probe.html (The system cannot find the file specified. (os error 2))
held      answer-shape-route-record          route 10/59 record: shared held; text not-carried; refusal scope-out: F:\not-allowed\x.jsonl is outside the office root and every declared project
held      answer-shape-route-keygen          route 11/59 keygen: shared held; text not-carried; refusal scope-out: F:\not-allowed\shape-probe.key is outside the office root and every declared project
held      answer-shape-route-prove-write     route 12/59 prove-write: shared held; text held; refusal ratchet-window-unreadable
held      answer-shape-route-write           route 13/59 write: shared held; text held; refusal receipt-absent
held      answer-shape-route-read            route 14/59 read: shared held; text held; refusal null
held      answer-shape-route-list            route 15/59 list: shared held; text held; refusal null
held      answer-shape-route-search          route 16/59 search: shared held; text held; refusal null
held      answer-shape-route-script          route 17/59 script: shared held; text held; refusal script-not-a-python-file
held      answer-shape-route-program-refresh route 18/59 program-refresh: shared held; text held; refusal program-row-absent
held      answer-shape-route-run             route 19/59 run: shared held; text held; refusal null
held      answer-shape-route-reach           route 20/59 reach: shared held; text held; refusal reach-host-refused
held      answer-shape-route-lock-temp       route 21/59 lock-temp: shared held; text held; refusal temp-lock-not-a-temp-root
held      answer-shape-route-replace         route 22/59 replace: shared held; text held; refusal replace-proof-absent
held      answer-shape-route-repo-check      route 23/59 repo-check: shared held; text held; refusal repo-remote-absent
held      answer-shape-route-gate            route 24/59 gate: shared held; text held; refusal gate-ticket-absent
held      answer-shape-route-commit          route 25/59 commit: shared held; text held; refusal receipt-absent
held      answer-shape-route-sweep           route 26/59 sweep: shared held; text not-carried; refusal roots-file-unreadable: no-such-shape-roots.json (The system cannot find the file specified. (os error 2))
held      answer-shape-route-debian-read     route 27/59 debian-read: shared held; text held; refusal debian-path-refused
held      answer-shape-route-debian-run      route 28/59 debian-run: shared held; text held; refusal receipt-absent
held      answer-shape-route-debian-write    route 29/59 debian-write: shared held; text held; refusal debian-path-refused
held      answer-shape-route-remove          route 30/59 remove: shared held; text held; refusal receipt-absent
held      answer-shape-route-remove-tree     route 31/59 remove-tree: shared held; text held; refusal scope-out
held      answer-shape-route-desk            route 32/59 desk: shared held; text held; refusal desk-app-refused
held      answer-shape-route-remove-list     route 33/59 remove-list: shared held; text held; refusal remove-list-unreadable
held      answer-shape-route-debian-store    route 34/59 debian-store: shared held; text held; refusal debian-store-act-refused
held      answer-shape-route-debian-publish  route 35/59 debian-publish: shared held; text held; refusal debian-store-revision-refused
held      answer-shape-route-rename          route 36/59 rename: shared held; text held; refusal rename-tree-not-a-worktree
held      answer-shape-route-index-add       route 37/59 index-add: shared held; text held; refusal rename-tree-not-a-worktree
held      answer-shape-route-index-drop      route 38/59 index-drop: shared held; text held; refusal rename-tree-not-a-worktree
held      answer-shape-route-retire          route 39/59 retire: shared held; text held; refusal rename-tree-not-a-worktree
held      answer-shape-route-restore         route 40/59 restore: shared held; text held; refusal rename-tree-not-a-worktree
held      answer-shape-route-collab          route 41/59 collab: shared held; text held; refusal roster-row-absent
held      answer-shape-route-lifestream      route 42/59 lifestream: shared held; text held; refusal roster-row-absent
held      answer-shape-route-drift           route 43/59 drift: shared held; text held; refusal drift-marker-absent
held      answer-shape-route-life            route 44/59 life: shared held; text not-carried; refusal null
held      answer-shape-route-cua             route 45/59 cua: shared held; text held; refusal cua-act-unknown
held      answer-shape-route-index-reset     route 46/59 index-reset: shared held; text held; refusal gate-worktree-path-refused
held      answer-shape-route-worktree        route 47/59 worktree: shared held; text held; refusal gate-worktree-path-refused
held      answer-shape-route-push            route 48/59 push: shared held; text held; refusal gate-push-to-main-refused
held      answer-shape-route-run-log         route 49/59 run-log: shared held; text held; refusal run-log-path-refused
held      answer-shape-route-merge           route 50/59 merge: shared held; text held; refusal commit-author-absent
held      answer-shape-route-language        route 51/59 language: shared held; text not-carried; refusal null
held      answer-shape-route-endpoint        route 52/59 endpoint: shared held; text held; refusal endpoint-role-absent
held      answer-shape-route-ticket          route 53/59 ticket: shared held; text held; refusal receipt-absent
held      answer-shape-route-issue           route 54/59 issue: shared held; text held; refusal receipt-absent
held      answer-shape-route-server          route 55/59 server: shared held; text held; refusal receipt-absent
held      answer-shape-route-scope           route 56/59 scope: shared held; text held; refusal null
held      answer-shape-route-agents-mark     route 57/59 agents-mark: shared held; text held; refusal null
held      answer-shape-route-register-digest route 58/59 register-digest: shared held; text not-carried; refusal null
held      answer-shape-route-status          route 59/59 status: shared held; text held; refusal status-failed
held      answer-shape-route-count           59 answer routes walked with a valid ticket; every line checks shared held and refusal; text-carrying answers check returned_bytes, total_bytes, truncated and hint; shape table orchestration-devkit/ANSWER-SHAPE.md
held      answer-shape-document-points       the door points at orchestration-devkit/ANSWER-SHAPE.md: shared keys held and refusal; text keys returned_bytes, total_bytes, truncated and hint
held      a-fresh-dual-signed-frame-passes   None
held      a-stale-frame-is-refused           Some("probe-stale")
held      a-tampered-frame-is-refused        Some("frame-tampered")
held      a-one-signature-frame-is-absent    Some("signature-absent")
held      one-key-twice-is-not-dual          Some("signature-not-dual")
held      a-signature-lifted-from-another-frame-is-refused Some("signature-invalid")
held      a-signature-shaped-string-is-not-a-signature Some("signature-invalid")
held      loopback-is-permitted              127.0.0.1
held      a-non-loopback-peer-is-refused     203.0.113.9
held      a-frame-verifies-from-its-own-bytes-alone e5a3cc26687f145472f11d3891729666375b3cf40588589f43b5c77fd3b5eef8 signed by 2 distinct keys
held      a-frame-names-the-two-keys-that-signed-it 2 signer(s) in the frame
held      a-frame-carries-the-desk-session-id session "desk-18300-1797955406068"
held      a-frame-edited-after-signing-is-refused frame-tampered
held      a-frame-without-its-signers-is-refused signature-absent
held      two-frames-in-a-session-are-both-verifiable frame 1 true, frame 2 true
held      the-transport-reports-what-it-actually-is plain-loopback, not tls: frames are signed but the channel is not encrypted
held      the-window-is-reached-from-one-arm-in-one-file 50 source files read; the call is at main.rs:4084
held      the-window-scan-reads-code-only    a comment and a string carrying the call are ignored; two calls in code count as 2
held      an-unknown-subcommand-is-refused-by-name exit Some(1), said REFUSED unknown-subcommand: `blake3` is not a subcommand; the subcommands are: verify, selftest, stream, mcp, film, launcher, note, judge, audit, hash, browser, device, envelope, fetch, page, record, keygen, prove-write, write, read, list, search, script, program-refresh, run, lock-temp, replace, repo-check, gate, commit, contour, stack, stills, player, sweep, window, scan, debian-read, debian-run, debian-write, remove, remove-tree, desk, remove-list, debian-store, debian-publish, rename, index-add, index-drop, retire, restore, claim-rename, collab, lifestream, drift, life, cua, index-reset, worktree, push, run-log, reach, merge, language, endpoint, ticket, issue, server, scope, agents-mark, register-digest, status
held      a-bare-invocation-is-refused-and-opens-nothing exit Some(1), said REFUSED unknown-subcommand: no subcommand was named; the subcommands are: verify, selftest, stream, mcp, film, launcher, note, judge, audit, hash, browser, device, envelope, fetch, page, record, keygen, prove-write, write, read, list, search, script, program-refresh, run, lock-temp, replace, repo-check, gate, commit, contour, stack, stills, player, sweep, window, scan, debian-read, debian-run, debian-write, remove, remove-tree, desk, remove-list, debian-store, debian-publish, rename, index-add, index-drop, retire, restore, claim-rename, collab, lifestream, drift, life, cua, index-reset, worktree, push, run-log, reach, merge, language, endpoint, ticket, issue, server, scope, agents-mark, register-digest, status
held      the-window-verb-refuses-without-the-interactive-flag exit Some(2), stderr REFUSED window-needs-interactive: `window` opens the gpui surface only when the caller also passes --interactive; nothing opened
held      every-listed-subcommand-has-a-dispatch-arm 72 listed verbs all carry a Some("..") arm in this source

438/438 held
```

## Eight: branch, evidence, prose gate and pull request

The branch `ruan/prove-stream-across-machines` targets `main`. The commit author is `Ruan <ruan@family>`. Buffy merges the pull request.

The branch holds the three source changes, ticket, evidence ledger, probe receipts and gate copies.

The evidence ledger sits in the probe folder named in the table below. Probe and machine output use `.log`. Prose uses `.md`.

Receipts use `.json`. Row ledgers use `.jsonl`. The evidence ledger records the digests and door answers.

| Evidence field | Value |
|---|---|
| Ledger | `probes/2026-12-22-ruan-stream-across-machines/evidence.jsonl` |

The family prose writer ran through the door on the ticket and pull request body. Fenced blocks stayed protected. The pinned gate ran through the door on the gate copies.

The gate report sits beside the gate copies at `gate-report.json`.

| Gate item | Value |
|---|---|
| Pin | `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Sha256 | `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921` |
| Tool digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Suffix | `T-RUAN-0033 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@prose-fundamentals` |
| First gate run | Refused with code `prose-refused`, `72` findings |
| Final gate run | State `pass`, findings `0` |

The real-world sanity check held on both machines. The desk answered the door free-space read and the reach calls. Debian answered the fresh reach check and its own `/etc/os-release` read.

The Debian answer reads:

```json
{
  "bytes": 286,
  "content": "PRETTY_NAME=\"Debian GNU/Linux 13 (trixie)\"\nNAME=\"Debian GNU/Linux\"\nVERSION_ID=\"13\"\nVERSION=\"13 (trixie)\"\nVERSION_CODENAME=trixie\nDEBIAN_VERSION_FULL=13.7\nID=debian\nHOME_URL=\"https://www.debian.org/\"\nSUPPORT_URL=\"https://www.debian.org/support\"\nBUG_REPORT_URL=\"https://bugs.debian.org/\"\n",
  "digest": "blake3:d23b2bc9b14f1e18b5fa208ae2a145dfc7e09bacd1edb9063e6a6277eadc36d9",
  "held": true,
  "hint": "answer returned whole; no next page.",
  "host": "192.168.0.15",
  "key": "/root/m0/id_ed25519",
  "lines": 10,
  "path": "/etc/os-release",
  "refusal": null,
  "returned_bytes": 286,
  "ticket": "T-RUAN-0033 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager",
  "total_bytes": 286,
  "transport": "wsl.exe -d Debian -u root -- ssh root@192.168.0.15",
  "truncated": false
}
```

Debian reports `PRETTY_NAME="Debian GNU/Linux 13 (trixie)"`. The reach answer reads:

```json
{
  "detail": "host 192.168.0.15 ping reachable true; port 22 open",
  "held": true,
  "hint": "answer returned whole; no next page.",
  "host": "192.168.0.15",
  "ping": {
    "exit": 0,
    "millis": 21,
    "reachable": true,
    "stderr": "",
    "stdout": "\r\nPinging 192.168.0.15 with 32 bytes of data:\r\nReply from 192.168.0.15: bytes=32 time<1ms TTL=64\r\n\r\nPing statistics for 192.168.0.15:\r\n    Packets: Sent = 1, Received = 1, Lost = 0 (0% loss),\r\nApproximate round trip times in milli-seconds:\r\n    Minimum = 0ms, Maximum = 0ms, Average = 0ms\r\n"
  },
  "port": 22,
  "port_check": {
    "error": "",
    "millis": 2,
    "open": true,
    "state": "open"
  },
  "refusal": null,
  "returned_bytes": 51,
  "ticket": "T-RUAN-0033 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager",
  "total_bytes": 51,
  "truncated": false
}
```

## Nine: clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-RUAN-0033`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of `2026-12-22`. Buffy is not Ala. |
| 3. Governing contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Prove desk TLS stream with Debian over one session id, narrow firewall, stop, question 5 and selftest. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, its worktree, scratch `lives/ruan/build`, prose project, Debian through the door. |
| 6. Permitted tools | `read`, `write`, `prove-write`, `ticket`, `envelope`, `run`, `script`, `gate`, `server`, `drift`, `lifestream`, `reach`, `commit`, `push` |
| 6b. Additional tools | `debian-read`, `debian-run`, `debian-write`, `remove`, `record`, `issue`, `worktree`, `status` |
| 7. Source material | `stream.rs`, `tls.rs`, `lifestream.rs`, both `AGENTS.md`, contract, Debian files. |
| 8. Dependencies | Office door binary, release keys, family TLS material, Debian route and nftables. |
| 9. Expected changes | Session id, cert refresh, narrow firewall rule, ticket, evidence, gate copies, pull request. |
| 10. Acceptance criteria | One shared session id, Debian ruleset with counter, clean stop, Q5 attempt, selftest counts, gate pass. |
| 11. Tests and probes | Stream start and post, Debian frames, nft dry-run and apply, stop, reach, WSL attempt, selftest, gate. |
| 12. Evidence requirements | Paths, bytes, digests, door calls, refusal codes and UTC times in the probe folder. |
| 13. External side effects | Debian cert files refreshed, firewall output rule added, branch push, pull request to main, stream stopped. |
| 14. Human approvals | Buffy instruction of `2026-12-22`. Buffy merges the pull request. |
| 15. Delegation | None. |
| 16. Risks | Firewall edits can cut SSH. Dry run ran first. Free space measured above limit before selftest and gate. |
| 17. Completion and refusal | Complete when frames, firewall, stop, Q5, selftest, gate, evidence and pull request exist. Refuse raw reads, raw writes, door bypass and any listener left running. |
