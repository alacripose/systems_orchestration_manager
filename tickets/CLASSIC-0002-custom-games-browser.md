# CLASSIC-0002: a custom games browser that verifies what it lists

Status: open. Owner work, named 2026-12-07. Not started through an authorised door.

Project: `deadlock-classic`. Stack: Rust and gpui, with the popit-shell contour. Shokado is the
shader path and is not on this host, so it is named rather than claimed.

## The secure-app lesson, stated once

An app that believes the server it is talking to is a client, not a browser. The family rule is
verify at the edge. The record carries its identity, and two distinct signers sign the same bytes.
The client recomputes the identity, then checks both signatures against a trust file it already
holds. A 200 response and a server-supplied `verified: true` are not evidence.

## The gap this browser would expose, measured

`classic/matchstream.py` builds a dual-signed registration and verifies it on intake. Then it
serves the registry. Those are two different objects.

- `build()` puts the signed fields and a `signatures` list in the record.
- `verify()` requires both signers, distinct keys, a fresh `issued_at` and a future `expires_at`.
  The identity must match the bytes.
- `public()` returns a view with `identity` and `signers`, and **no `signatures`**.
- `Registry.register()` emits `public(record, ...)`, and `_emit()` stores that view in
  `self.records`.
- `Registry.server()` returns the stored view. `/servers.json` sorts those views.

So neither `/servers.json` nor `/server/<id>.json` carries what `verify()` needs. A client can read
who signed, but cannot check the signature. The page's `verified: true` is the matchmaker's word.

That is the defect to fix first, because a browser built on top of it would reproduce it.

## The fix in the matchmaker

1. `Registry` keeps the signed record beside its view.
2. `_emit()` persists that record, not only the view. `_load()` rebuilds `self.records` from
   `events.jsonl`. That file carries views only today, so a restart would leave nothing to serve.
   A map named `signed_records`, keyed by `server_id`, holds the signed record. Only an event that
   carries a record writes to it. `sweep()` and an expiry event update the view and leave the record intact. The
   event row, or a `records/` store beside it, is the durable copy.
3. `/server/<id>.json` answers `{"schema": ..., "server": view, "record": record}`.
4. `/servers.json` keeps its shape, so the existing page does not break. A `records` variant may be
   added, but the view list stays.
5. A test proves the served record verifies against the trust file. It also proves that a record
   edited after signing is refused `server-identity`.
6. A restart test proves the record still verifies after `_load()` reads the event log. A second
   test expires the server after the restart. It proves the record is still served and still
   verifies.

## The browser contract

Crate at `browser/`, binaries `classic-browser` and `classic-browser-selftest`.

Refusals, each reached by a selftest row that must fire:

| refusal | when |
|---|---|
| `record-schema` | the record is not `deadlock-classic.server/1` |
| `record-field-absent` | a signed field is missing |
| `record-identity` | the canonical bytes do not hash to the stated identity |
| `signature-absent` | fewer than two signers |
| `signature-not-dual` | both signers used one key |
| `signature-unknown-signer` | a signer is not in the trust file |
| `signature-key-mismatch` | the presented fingerprint is not the trusted one |
| `signature-invalid` | the signature does not verify over the canonical bytes |
| `record-expired` | `expires_at` is past |
| `record-not-yet` | `issued_at` is more than the skew allowance ahead |
| `record-stale` | `issued_at` is older than the age allowance |
| `origin-not-https` | the origin is `http://` and not loopback |
| `snapshot-schema` | the snapshot is not `deadlock-classic.matchmaker-snapshot/1` |
| `shokado-absent` | a shader check is asked for and `bto-c` is not on PATH |

The canonicalisation must match `classic/signing.py` exactly. The settings are `sort_keys=True`,
`separators=(",", ":")` and `ensure_ascii=False`, over the `SIGNED` tuple. The result is hashed
with BLAKE3 and written as `blake3:<hex>`. A second canonical form would verify nothing.

The surface lists name, region, map, format, players and state, filtered to open servers. The
connect address of the selected row is shown as text. Refresh re-reads the snapshot and re-verifies
every record. A record that fails verification is listed as refused with its code, never hidden.
A browser that silently drops a bad server cannot be told from one with fewer servers.

Joining is not in this ticket. It needs a named mechanism and a receipt. Inventing one here would
be the mock the office keeps recording.

## Shokado, honestly

`bto-c` and `skd-val` are not on PATH on this host. No Shokado checkout is present at the expected
path. So this ticket cannot claim a verified shader compile. The crate carries the `--shader`
check and refuses `shokado-absent` by name. When Shokado is built, the panel material is specified
in Bento and compiled to SPIR-V. That receipt joins this ticket. gpui still draws the window,
because no Shokado-to-gpui bridge exists and the browser must run on Windows.

## Acceptance

- `classic-browser-selftest` proves every refusal above and exits non-zero on any miss.
- A record minted by `classic.match build` and signed by both signers verifies in Rust.
- One byte changed after signing is refused `record-identity`.
- The same key twice is refused `signature-not-dual`.
- An `http://` origin is refused `origin-not-https`.
- The window opens and lists the verified servers from a real snapshot.
- The matchmaker test for the served record is in `tests/test_matchstream.py`. It fails when the
  record is dropped from the response.

## What this ticket does not decide

No matchmaking change beyond serving the signed record. No join. No server hosting. No game load.
