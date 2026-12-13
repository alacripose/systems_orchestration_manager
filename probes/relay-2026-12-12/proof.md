# Relay proof, 2026-12-12

Ticket `RELAY-0001`. Contract revision 1.0, digest `blake3:2997933a83240246928cad917362b2704ff517ff1ac9fe6d2eec9dbd43d75060`, measured through the door with `hash`.

## What was measured, in order

1. `devkit-example hash AGENTS.md` -> `blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a`, 55274 bytes, 572 lines.
2. `rclone serve sftp F:/` on `127.0.0.1:2299` logged `Loaded 1 authorized keys` and `SFTP server listening on 127.0.0.1:2299`.
3. `ssh-keygen -l -f authorized_keys` -> `256 SHA256:YQckHn9Hl8aXmtZnHFXA2cLxP9xrUTgZ6bACykmDHQM buffy-devkit-route-2026-12-12 (ED25519)`, the fingerprint Buffy gave of her route key.
4. A selftest key on a separate listener listed `/Documents/systems_orchestration_manager/orchestration-devkit/scope/` and read `AGENTS.md`.
5. Through the public relay, `ssh -p 40201 buffy@zknck-75-166-220-98.run.pinggy-free.link` completed the handshake with the host key at `bin/ssh_host_ed25519_key` and answered `Permission denied (password,publickey)` with no key offered, so only a key reaches the account and no password exists.

## Buffy's reading, 06:13 UTC on 2026-12-13

She ran these from her own devkit container, with her own route key.

- `ssh -i <route key> -p 38831 buffy@qdgpk-75-166-220-98.run.pinggy-free.link` accepted the host key. The exec echo came back as text, so `rclone serve sftp` runs no shell. The route is a file route.
- `sftp -P 38831` with the same key listed `/`, then `/Documents/systems_orchestration_manager`, 28 entries.
- `sftp get` of `/Documents/systems_orchestration_manager/probes/relay-2026-12-12/scope.json` gave 706 bytes. Her devkit hash of it is `blake3:5f710141583a528e4b466118e88e5f9ace58d87fa605cf650f00de9e10ac48bb`.

That digest is the door's digest for the same file. One file on `F:`, one digest, both sides agree. The route is real end to end.

## The earlier digest, withdrawn

Buffy withdrew the 22-byte expectation in her message of 2026-12-13. It was a test file in her own folder, not on the family side. No match is claimed here.

## What is not done

- No keepalive, reconciler or reconnect exists in door form yet. The shell loops on this machine die with it.
- The pinggy forward lasts 60 minutes and the endpoint changes on renewal. A fixed name needs a paid relay or a public host.
