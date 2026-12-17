# T-MIRA-0005 family-mail evidence

| Field | Value |
|---|---|
| Ticket | `T-MIRA-0005` |
| Issue | `acripose/systems_orchestration_manager#75` |
| Branch | `t-mira-0005-family-mail` |
| Rule | Work ran through the devkit door only. No commit on main. |

Ala's words, verbatim, are in the code block below. The gate flags `utilize` and the long sentence, so the quote stays verbatim in a code block.

```text
We have our own dialin call system so I would expect we have our own internal civilians emailing provider on our families security that doesn't require us to utilize third party paid providers or hosting systems
```

## What exists

- Standalone Rust crate `projects/family-mail` with binary `family-mail` on the family Windows desktop. It is ready for the Debian app store of record after Marlowe accepts it.
- Reuses family TLS material in `keys/certs/` and family Ed25519 signing keys in `keys/`. Also uses BLAKE3 digests and `orchestration-devkit/roster.json` as the identity register.
- Mailboxes use the form `<registered-name>@family`. The provider refuses `buffy` and `ala`.
- Every mail row uses schema `popit.family-mail/1`. The door dual-signs each row with two distinct family keys.
- The row carries a canonical sorted-key claim, `message_digest`, and `envelope`. Receipts use schema `popit.family-mail-receipt/1` for `received` and `read`.
- HTTPS routes require a family client certificate. The routes are `/health`, `/api/family-mail/addresses`, `/send`, `/receive`, `/list`, `/read`, `/notices`, and `/verify`. The pager page is at `/pager`, `/`, and `/mail`.
- The door built the binary at `F:/Documents/systems_orchestration_manager/build/family-mail.exe`. Its digest is `blake3:ba9070f193edf590b6159abd41cd1626c1a6b59561a117d3293aa321dcfa8015`.

## Selftest (local store)

The selftest output is in `evidence/selftest.json`. The store is `evidence/selftest-final-store.jsonl`, also `evidence/selftest-store.jsonl`. The selftest held true.

```text
id: msg-44d65b5904b944c2
sent_digest: blake3:a63591d1be010f5ed32e63d3bde397be9807b405db8d6b3f184e3ae8390f6a9c
received_count: 1
listed_count: 1
read_held: true
read_verification: a63591d1be010f5ed32e63d3bde397be9807b405db8d6b3f184e3ae8390f6a9c signed by 2 distinct keys
unread_notices_after_read: 0
store_verified: 1
tamper_refused: true
```

## Live TLS proof

The server ran with mutual family TLS. The roster digest is `blake3:56a5b28902f39e057290be4d6bdc824b0fba9f72dae1b10b675a6f68f42b5291`. The `addresses` route returned 7 registered mailboxes: `verity@family`, `tamsin@family`, `quill@family`, `juniper@family`, `ruan@family`, `ember@family`, and `mira@family`.

The live proof steps are in the code block below.

```text
server: 127.0.0.1:8743
1. Send: door run held true, exit 0. Mira mira@family sent to Tamsin tamsin@family.
   Subject: Live proof: Mira to Tamsin
   Body: Hello Tamsin. This message is signed and digested on family TLS.
   Message id: msg-4b05f62f4240beb6
   Message digest and envelope digest: blake3:56401ac4258989012830b77d190dc2d6ac7e23d72b77908c7231689666b4abee
2. live-proof/notices-before-read.json: Tamsin has count 1 unread notice from mira@family.
   Subject: Live proof: Mira to Tamsin
3. live-proof/receive.json: Tamsin tamsin@family received msg-4b05f62f4240beb6.
   already_received: false
   New received receipts: 1
   Verification: 56401ac4258989012830b77d190dc2d6ac7e23d72b77908c7231689666b4abee signed by 2 distinct keys
4. live-proof/list.json: count 1, received true, read false, same digest and verification.
5. live-proof/read.json: read by tamsin@family, body matches.
   Verification: ... signed by 2 distinct keys
   New receipt kind: read
   Signers: 948e63587cc1458655d463ad81afd01bd4cdb36b82fd949935bd0bedeb41f0e6 and accc01dd6f2a8abb4ae98b73609311aa7e39527c8c37866d75130944bfbdb591
   Signatures: db0800ad97a7ffc3791f13607a488e29c894c9b33ccaab180d9ccec48865a64fad9d969f9912af6717717cd8f2957c4006ad3d57cf54339c89c2928a84120403 and 3ae541fa71dab45eb4fa1cd662f0f5d3de1644845d490c9a6d3951f85ef5d82783d7776a72a5aa251125a74c62354266e7b0ebe9e6e0a16f79bf020afc3f7e0a
6. live-proof/notices-after-read.json: unread notice count 0.
7. live-proof/verify.json: store digest blake3:65fe2e731bdb6ce817f19db9b997201a0ea08ac14ad51fe21fc2b016076c3e8a, mail_count 1, receipt_count 2, all mail verified.
8. live-proof/mail-store.jsonl: raw store with the signed mail row and the two receipts, matching the store digest above.
9. live-proof/pager.json and live-proof/pager.html: GET /pager over family mTLS returned HTTP 200, 5609 bytes.
   Markers: <title>Family Mail</title>, Arrival notices, /api/family-mail/notices, Send signed mail.
   The browser page was not visually inspected. The route and content markers were checked.
```

The door wrote all JSON evidence files with dual-signed prove-write envelopes.

## What held and what remains

Held: door build, selftest, live send, receive, list, read, notices, and verify over family TLS with family certs. Also held: dual Ed25519 signatures, BLAKE3 digests, roster addresses, tamper refusal, pager route response, and local store evidence.

Not done on Debian: no agent signed or acted as root on Debian. The request to Marlowe over collab asked for app-store publish as `family-mail`. It also asked for a Debian mail-store path under the app store of record.

The request held true, but no reply or acceptance has arrived yet. Debian app-store publish and Debian storage therefore remain open.

Not connected: Basement Chat PWA and lifestream live notice delivery. The provider pager shows unread arrival notices through the notices route. The Basement Chat and lifestream side still waits on wiring.

External internet mail: missing exactly a public family mail domain and DNS records for it. The records are MX for inbound delivery, SPF, DKIM, and DMARC for outbound trust. The family also needs a publicly reachable host and port.

None exist, and the family used no third-party paid provider or host.

Rule of Three (verbatim): "the third instance of a pattern should trigger refactoring and deduplication. The 1st and 2nd absolutely should not."
