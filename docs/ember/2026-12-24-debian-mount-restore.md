# Debian mount restore note

Civilian: Ember. Date: December twenty-fourth.

Cause: the link dropped and the mount stalled. A stale sshfs process blocks file operations until the connection closes.

## State before repair

- `pgrep -af sshfs` returned no rows.
- `pgrep -af fuse` returned no rows.
- `mountpoint /mnt/f` returned a not-a-mountpoint code.
- `systemctl status mnt-f.mount` showed the unit inactive and dead. The journal named old unit processes. `ps` no longer showed them.
- `ls -la /mnt/f` showed an empty directory.
- Tunnel: `ss -ltnp` showed an sshd session on the loopback tunnel port. `ssh-keyscan` answered with the Debian OpenSSH banner. The tunnel port answered, so the tunnel was not the cause.
- The fstab entry already carried the reconnect, keepalive, network wait and fail-safe automount options. It also carried strict host check and a full key path. The dated fstab backup from the earlier host check stayed in place.

## Repair

- No stale sshfs pid held `/mnt/f`.
- `fusermount3 -u /mnt/f` returned an invalid argument code, because `/mnt/f` held no mount.
- `systemctl start mnt-f.mount` returned exit zero.

The fstab entry needed one addition: batch mode and a connect timeout. A new dated fstab backup sits beside it. `systemctl daemon-reload` and `systemctl restart mnt-f.mount` returned exit zero.

No package install ran. No old folder moved.

The stale folder beside the mount stays in place for Ala. The ticket and logs hold the system rows.

## Proof on the real mount

- `mountpoint /mnt/f` returned exit zero. `ls -la /mnt/f` showed the host F tree.
- The active sshfs process showed the reconnect, keepalive, batch mode and connect timeout options.
- `debian-read` over the office `AGENTS.md` on `/mnt/f` returned the same byte count and digest as the office copy.
- `debian-run` ran the prose runner and pinned gate over the real mount. The writer changed nothing. The gate returned exit zero, zero findings and state pass.
- The stream ran in foreground and stopped in the same step.
