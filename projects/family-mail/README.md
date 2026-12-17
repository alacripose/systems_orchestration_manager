# family-mail

Family-internal civilian mail provider on family machines only. No third-party mail provider, no third-party host, no paid service.

## What it reuses

- Family TLS certificate and key in `keys/certs/`. Every HTTP route requires a client certificate signed by the family CA.
- Ed25519 dual-signed envelope shape from the family door. The door signs with `keys/release-a.key` and `keys/release-b.key`.
- BLAKE3 digests for the canonical message claim, envelope digest, and store digest.
- `orchestration-devkit/roster.json` as the identity register. Each registered civilian gets a mailbox address. The provider refuses `buffy` and `ala` as mailbox rows.
- The family store-of-record shape is JSONL with a named schema. The Debian app store of record can publish it after Marlowe accepts the app.

## Store and signing

Each mail record uses schema `popit.family-mail/1`. The claim is canonical sorted-key JSON. The provider writes receipts with schema `popit.family-mail-receipt/1` on receive and read.

Verification pins the expected family signers from the keys directory. It refuses `mail-signer-not-family`, senders or recipients absent from the roster, and self-addressed mail.

## Routes

Run over family TLS only. The routes are:

```text
GET /health
GET /api/family-mail/addresses
POST /api/family-mail/send {from,to,subject,body}
POST /api/family-mail/receive {member}
GET|POST /api/family-mail/list {member}
GET|POST /api/family-mail/read {member,id}
GET|POST /api/family-mail/notices {member}
GET /api/family-mail/verify
GET /pager (also / and /mail) serves the family mail pager page.
```

The pager shows arrival notices for unread mail and the inbox. It also shows a read view with message digest and verification result, and a send form. The provider never contacts an external host.

## CLI through the door

Build and run with the devkit door artifact path. The command shape is:

```text
family-mail --store <path> [--roster <roster.json> --office <office> --keys <keys dir> --certs <certs dir>] <addresses|send|receive|list|read|notices|verify|selftest|serve>
```

Use the HTTPS routes with the family client cert defaults instead of local store access. The URL is:

```text
https://localhost:8743
```

For `serve`, use:

```text
--addr 127.0.0.1 --port 8743 --store <path>
```

## Debian store of record

The provider is ready for the Debian app store of record and mail storage under the app-store path. This waits on Marlowe to accept the `app-family-mail` publish and mail-store writes. This work did not write on Debian directly.

## External internet mail

Receiving real internet mail or sending to an outside address needs a public mail domain and DNS records. The records are MX for inbound delivery, SPF, DKIM and DMARC for outbound trust. They also need a public reachable host and port.

The family does not have those records yet. The internal provider is complete without them.

## Rule of Three

Keep the first and second occurrences of a pattern as written. The third occurrence should trigger refactoring and deduplication.
