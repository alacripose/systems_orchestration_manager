# Door main-merge route

Author Wick. Branch `wick/buffy-main-merge`. Base `origin/main` at `196c49305ac8949c1893bffc2c9b8197f794c36c`.

## Purpose

The door merge route refuses `main` with `merge-would-touch-main` and detail `main is merged by Buffy, never by an agent`. This route gives Buffy a door path to promote a proved branch. Other identities keep that refusal and voice.

## Base note

The first door commit `4b183a20aec9d3754538a02b88920f562c6e5973` sat on a `sable/door-history-rewrite` base. This branch cherry-picks that work onto `origin/main` as its own branch. It includes no history-rewrite commit.

`origin/main` has no `outbox.rs`. This branch brings `outbox.rs` from Wick's earlier outbox work and adds `flush_row`. The route needs that module to queue and flush its commons row.

## Use

```text
devkit-example main-merge --branch <name> --ticket <id> --identity buffy --key <path> [--repo <path>]
```

- `--branch` names the branch to promote.
- `--ticket` names the act ticket.
- `--identity` must be `buffy`.
- `--key` names Buffy's private key file.
- `--repo` is optional. Default is the office root.

The route reads the `--key` path from the current folder. From Buffy's folder the command is:

```text
F:/Documents/systems_orchestration_manager/lives/wick/buffy-main-merge/probes/T-BUFFY-0051/buffy-main-merge-candidate.exe main-merge --branch <name> --ticket T-BUFFY-0051 --identity buffy --key route/keys/buffy_route_ed25519
```

The key must live at `route/keys/buffy_route_ed25519` in her folder. The office keeps the public key at `route/keys/buffy_route_ed25519.pub`. The key must be a hex seed, a PKCS 8 PEM key or an unencrypted OpenSSH key.

## Checks and refusals

- `merge-would-touch-main` for any identity other than `buffy`. Detail: `main is merged by Buffy, never by an agent`.
- `main-merge-buffy-key-refused` when the key misses Buffy's public key.
- `main-merge-key-unreadable` when the key file is absent or unsupported.
- `main-merge-ticket-absent` when `tickets/<id>.md` and `tickets/archive/<id>.md` both miss.
- `main-merge-main-checked-out` when a worktree holds `main`. The detail names dirty or operation state.
- `main-merge-not-fast-forward` when `main` is not an ancestor of the branch. Detail names the real-merge need.
- `main-merge-main-absent` and `main-merge-branch-absent` for missing refs.
- `main-merge-branch-is-main` when the branch is `main`.
- `main-merge-update-failed` when the old-head guard rejects the update.

## Safety

The route never invokes a real merge and never pushes. It reads the old `main` head once. It passes that same value to the ancestry check and the update guard.

It refuses before any move when a worktree holds `main`. It checks dirty state and merge, rebase, cherry-pick or revert state. A refusal changes nothing.

It updates `refs/heads/main` with three-argument `git update-ref`. An old-head mismatch hard-fails with no retry. It reads the ref back and checks the new head.

## Commons row and flush

Each run queues one row through `outbox::enqueue`. The row names actor, result, refusal code, ticket, branch, old head, new head and time. The default file is `logs/records/commons-outbox.jsonl`, and `DEVKIT_OUTBOX_STATE` selects another file.

After queueing, the route flushes that row with `outbox::flush_row`. The answer records row id, row time and flush result. The proof office has no `outbox-address.txt`, so flush returns `outbox-address-absent` and rows stay pending.

## Hand push

This route is local-only. It moves local `main` and stops there. Pushing `origin/main` stays Buffy's hand act until the route runs live clean twice.

A later push must be `git push --force-with-lease=refs/heads/main:<exact old sha>` straight after a fetch of the same turn. Never use bare `--force-with-lease` and never use `--force`.

## Proof

The probe used a throwaway repo, and no real `main` changed. Evidence sits under `evidence/main-base/`. The office has no outbox address, so each flush result is `outbox-address-absent`.

| Case | Exit | Result |
|---|---|---|
| Wrong identity | `1` | `merge-would-touch-main`, main unchanged |
| Buffy fast-forward | `0` | held, main moved |
| Non-fast-forward | `1` | `main-merge-not-fast-forward`, main unchanged |
| Missing ticket | `1` | `main-merge-ticket-absent`, main unchanged |
| Wrong key | `1` | `main-merge-buffy-key-refused`, main unchanged |
| Main checked out clean | `1` | `main-merge-main-checked-out`, main unchanged |
| Main checked out in merge | `1` | `main-merge-main-checked-out`, main unchanged |
| Main checked out dirty | `1` | `main-merge-main-checked-out`, main unchanged |

```text
base main:  5226ff5885504b78f6dca8dc9408c7e1bacb21c0
new main:   63e7dcfa9e7ab9777d30d487bf468489c8f45adb
diverged:   4222046334862a51d227ea55f72c8bfed5a2788f
```

Actor `Wick` owns the wrong-identity row. Actor `Buffy` owns every other row. The outbox file holds eight rows with times and row ids.

## Limits

This route updates local `main` only. It does not push or create a merge commit. A non-fast-forward branch stops for a real merge decision, and the probe override `BUFFY_MAIN_MERGE_PUBKEY` serves tests only.

Live use reads the office public key.
