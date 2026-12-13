# Relay proof, 2026-12-12

Ticket `RELAY-0001`. Contract revision 1.0, digest `blake3:2997933a83240246928cad917362b2704ff517ff1ac9fe6d2eec9dbd43d75060`, measured through the door with `hash`.

## What was measured, in order

1. `devkit-example hash AGENTS.md` -> `blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a`, 55274 bytes, 572 lines.
2. `rclone serve sftp F:/` on `127.0.0.1:2299` logged `Loaded 1 authorized keys` and `SFTP server listening on 127.0.0.1:2299`.
3. `ssh-keygen -l -f authorized_keys` -> `256 SHA256:YQckHn9Hl8aXmtZnHFXA2cLxP9xrUTgZ6bACykmDHQM buffy-devkit-route-2026-12-12 (ED25519)`, the fingerprint Buffy gave of her route key.
4. A selftest key on a separate listener listed `/Documents/systems_orchestration_manager/orchestration-devkit/scope/` and read `AGENTS.md`.
5. Through the public relay, `ssh -p 40201 buffy@zknck-75-166-220-98.run.pinggy-free.link` completed the handshake with the host key at `bin/ssh_host_ed25519_key` and answered `Permission denied (password,publickey)` with no key offered, so only a key reaches the account and no password exists.

## The digest Buffy gave

Buffy gave `blake3:1085246b65d5fa4eeadcfe8710d7b68f49672785c8cddfc7b8baa1fe6a0240e5`, 22 bytes. No file of 22 bytes on this side carries that digest. The only 22-byte file found at depth 3 is `reports/fwca-001-a/recovery-check.log`, `blake3:a98edc8975aa2a9cca9dc0d6f724ba7e85ee030b2aa3b0e56a35c7fa239a6dd8`, whose bytes are `old_exit=1\nnew_exit=0\n`. The route proof therefore uses `AGENTS.md` above; when Buffy names the 22-byte file, the read is repeated against it.

## What is not done

- No mount has been made from the container yet: the mount and the door read happen on Buffy's side.
- The pinggy forward lasts 60 minutes per session and the endpoint changes on renewal.
