# Relay: one route from Buffy's devkit container to this machine

Schema `family.relay.endpoint/1`. Ticket `RELAY-0001`. Governing law: Colorado.

## What is exposed

- `/f` -> `F:/`, and `/c` -> `C:/`, served by `rclone serve sftp` on loopback only.
- The server listens on `127.0.0.1:2299` and `127.0.0.1:2300`. Nothing listens on a LAN address.
- A pinggy raw-TCP forward publishes each loopback listener. Only the public relay is reachable from outside.

## The one key admitted

`ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOHidhWAuSetgP9cgainfAptvgZRlZ60+TgmbAyxH417 buffy-devkit-route-2026-12-12`

Fingerprint `SHA256:YQckHn9Hl8aXmtZnHFXA2cLxP9xrUTgZ6bACykmDHQM`. No other key, no password, no root.

## Mount on the container side

```
mkdir -p /mnt/f /mnt/c
sshfs -p 40201 -o IdentityFile=/root/.ssh/buffy_route,StrictHostKeyChecking=no buffy@zknck-75-166-220-98.run.pinggy-free.link:/ /mnt/f
sshfs -p 43073 -o IdentityFile=/root/.ssh/buffy_route,StrictHostKeyChecking=no buffy@pmuwq-75-166-220-98.run.pinggy-free.link:/ /mnt/c
```

## Read through the door with a ticket

```
DEVKIT_ROOT=/mnt/f/Documents/systems_orchestration_manager \
  /mnt/f/Documents/systems_orchestration_manager/orchestration-devkit/target/release/devkit-example read \
  --path /mnt/f/Documents/systems_orchestration_manager/AGENTS.md \
  --ticket "READ-0001 agents=blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a@systems_orchestration_manager"
```

## Honest limits

- A pinggy free session lasts 60 minutes. `start-relay.ps1` renews the two forwards and logs the new endpoint; `endpoint.json` is rewritten through the door.
- The Windows build of `bore.exe` is refused by this machine ("Permission denied"), so the relay is the ssh client and pinggy, not bore.
- The host key is `bin/ssh_host_ed25519_key`; its fingerprint is in `endpoint.json` next to the port it serves.
