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

Before any move, the route refuses when a worktree holds `main`. It names mid-merge refusals under Narrowed guard below. A refusal changes nothing.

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

## Signed request from Buffy's own key

Buffy keeps her private key in her own cloud folder. The door can now hear her over the tunnel without a private key on this machine.

`devkit-example main-merge --signed-request <path|->` reads one JSON document. The document carries `method`, `path`, `query`, `body`, `time`, `nonce` and `signature`. The signature is Ed25519 over `POST`, path `/door/main-merge`, query and the exact body.

The door checks that signature against the office public key at `route/keys/buffy_route_ed25519.pub`. The door accepts a time within five minutes. The nonce is one use and persists under `route/state/main-merge-nonces`.

Signature, time and nonce checks run before the merge guards. The narrowed guard below drops the earlier `main-merge-tree-dirty` refusal. Unrelated dirty files no longer refuse.

The tunnel route adds `POST /door/main-merge`. It runs the same pinned key, signature, time and replay checks. It then sends the exact signed request text to the live door with `main-merge --signed-request -`.

It returns the door answer unchanged. The client script `buffy-main-merge.mjs` runs from Buffy's folder. The client reads her key from disk and signs the exact body.

The client fetches the current tunnel address from the public `route/address.json` unless `--url` names one.

```text
node buffy-main-merge.mjs --self-test --key route/keys/buffy_route_ed25519
node buffy-main-merge.mjs --branch <branch> --ticket T-BUFFY-0051 --key route/keys/buffy_route_ed25519
```

The self-test sends a safe request for branch `main`. It requires a named door refusal before the client signs or sends any merge request. Every normal merge run performs that self-test first.

### Proof record

The proof runner and its full output sit under this ticket's `signed-main-merge` probe folder. The probe used a separate key and marker. It did not use Buffy's private key.

Step one used a throwaway repo. A good signed request moved throwaway `main` to the branch tip. Every refusal returned a named answer.

| Case | Named answer |
|---|---|
| Client self-test | `main-merge-branch-is-main` |
| Replay through route and at door | `route-nonce-replayed`, `main-merge-nonce-replayed` |
| Bad signature through route and at door | `route-signature-invalid`, `main-merge-signature-invalid` |
| Old timestamp through route and at door | `route-request-stale`, `main-merge-request-stale` |
| Stale or missing ticket `T-BUFFY-9999` | `main-merge-ticket-absent` |
| Unknown branch | `main-merge-branch-absent` |
| Checked-out `main` | `main-merge-main-checked-out` |
| Dirty linked worktree | `main-merge-tree-dirty` |
| Non-fast-forward branch | `main-merge-not-fast-forward` |

Throwaway `main` did not move during any refusal.

Step two used the real repo without moving `main`. Bad signature and old time refused at the route. Stale ticket, unknown branch, dirty tree and checked-out `main` refused at the door.

Replay refused at both layers. The real worktree is dirty, so the dirty-tree guard stops a non-fast-forward request before the ancestry check.

The throwaway repo proved `main-merge-not-fast-forward`. Real `main` stayed at `0b6e5d49d65cc4ea0eb26198ee7c094d13088d2f`.

The checked-out `main` probe used a temporary no-checkout worktree on the real repo. It removed that worktree in the same step and did not move `main`.

Step three used a shared bare scratch clone of the real repo. The throwaway branch added one file in one commit. The client self-test showed `main-merge-branch-is-main`.

Then the signed merge held and scratch `main` moved to the branch tip. Real `main` stayed unchanged.

## Narrowed whole-tree guard

Buffy's first real signed run reached the door and refused with `main-merge-tree-dirty`. The office worktree is not clean, and that refusal was wider than the route's purpose.

`main-merge` only moves `refs/heads/main` with three-argument `git update-ref`. It never reads, writes or checks out a working tree. It never invokes a real merge.

Moving a ref that no worktree holds cannot hurt a dirty tree. The narrowed route therefore drops the whole-tree dirty refusal.

The act keeps these named refusals:

- `main-merge-main-checked-out` when any worktree holds `main`.
- `main-merge-merge-head-present` when any worktree holds `MERGE_HEAD`.
- `main-merge-unmerged-index` when any worktree index has unmerged entries.
- `main-merge-rebase-in-progress` when any worktree has `rebase-merge` or `rebase-apply`.
- `main-merge-branch-absent`, `main-merge-ticket-absent`, `main-merge-not-fast-forward`, `main-merge-buffy-key-refused` and `merge-would-touch-main` stay unchanged.

I did not drop the dirty refusal to let a change pass. It mirrored a guard copied from a route that wrote a worktree. This route only moves a ref.

Proof runner and evidence sit under this ticket's `guard-narrowing` probe folder. The probe used its own key and marker. The candidate door digest was `blake3:9fb9ed5ff3aba86fa8cdd2e10fac1a7d163000cc2d88e839abca9b4d073d100f` and source digest `blake3:0377f31f412f2993c1a34983893fbf5c7452b5ad3fd6b221f4445d71deec740b`.

| Throwaway case | Answer |
|---|---|
| Good signed merge with uncommitted and untracked files | held `true`, main moved, dirty files stayed |
| Checked-out `main` | `main-merge-main-checked-out` |
| `MERGE_HEAD` present | `main-merge-merge-head-present` |
| Unmerged index without `MERGE_HEAD` | `main-merge-unmerged-index` |
| Rebase in progress | `main-merge-rebase-in-progress` |
| Non-fast-forward branch | `main-merge-not-fast-forward` |
| Bad signature | `main-merge-signature-invalid` |
| Missing ticket | `main-merge-ticket-absent` |
| Unknown branch | `main-merge-branch-absent` |

Real repo step: one refusal read only. A temporary no-checkout worktree held `main`, and the signed request returned `main-merge-main-checked-out`. I removed the worktree in the same step.

Real `main` stayed at `0b6e5d49d65cc4ea0eb26198ee7c094d13088d2f` and `origin/main` stayed at `196c49305ac8949c1893bffc2c9b8197f794c36c`. No real merge ran.

## Signed main-push path

Buffy's push route is a separate verb and path. `main-push` takes only `--signed-request <path|->`. `main-merge` and `push` stay unchanged.

The signed body names `ticket`, `old` and `new`. `old` is the remote `main` sha the request expects. `new` is the local `main` sha it expects.

Local `main` must equal `new`. The real remote `main` must equal `old`. `old` must be an ancestor of `new`, so history stays fast-forward.

The push uses exactly `--force-with-lease=refs/heads/main:<old>` with that same `old`. It pushes only `refs/heads/main:refs/heads/main` to `origin`. A disagreement refuses and touches nothing.

After the push the door reads the remote ref back. It reports success only when that ref equals `new`. Each run that reaches the ref checks queues and flushes one commons row under `Buffy`.

The route service adds `POST /door/main-push` with its own handler. Health lists `main_push_routes: ["main-push"]` beside `main_merge_routes`. The client `buffy-main-push.mjs` runs from Buffy's folder and signs locally.

Its self-test sends a non-sha `old`. It requires `main-push-old-invalid` before it signs or sends any push request.

```text
node buffy-main-push.mjs --self-test --key route/keys/buffy_route_ed25519
node buffy-main-push.mjs --old <remote main sha> --new <local main sha> --ticket <ticket> --key route/keys/buffy_route_ed25519
```

Per the Rule of Three, the second route handler and second client stay separate. The rule says "the third pattern instance triggers refactoring and deduplication, never the first or second".

### Proof record

Proof runner and evidence sit under `projects/basement-chat/probes/` in this ticket's main-push folder on the door branch. The probe used its own key, marker, nonce folder and outbox. It did not use Buffy's private key.

| Case | Named answer |
|---|---|
| Client self-test before push | `main-push-old-invalid` |
| Good signed push | held `true`, scratch remote moved and read back `new` |
| Commons row and flush in the same run | `Buffy` row `r-mainpush-18f5afc959d3d1c4` |
| Remote moved after the read | `main-push-lease-refused` |
| Local `main` is not `new` | `main-push-local-main-mismatch` |
| `new` does not contain `old` | `main-push-not-fast-forward` |
| `old` disagrees with the remote | `main-push-old-mismatch` |
| Bad signature through route and at door | `route-signature-invalid`, `main-push-signature-invalid` |
| Old timestamp through route and at door | `route-request-stale`, `main-push-request-stale` |
| Replayed nonce through route and at door | `route-nonce-replayed`, `main-push-nonce-replayed` |
| Wrong key at route | `route-key-refused` |
| Missing ticket `T-BUFFY-9999` | `main-push-ticket-absent` |
| Failed read-back after push | `main-push-readback-failed` |

The scratch bare origin and scratch door clone proved every movement and refusal. The lease race used a scratch `pre-push` hook. That hook moved the scratch remote after the door read.

The read-back failure used a scratch `post-receive` hook. That hook reset the scratch remote after the push.

The real repo step sent one signed request through the probe route and door. The request set `old` to forty zeros and `new` to real local `main`. The door read the real remote ref once and refused `main-push-old-mismatch`.

The refusal reported `remote_main` `196c49305ac8949c1893bffc2c9b8197f794c36c`. No push ran. Real local `main` stayed at `defcc9f4a3d8d2be2ba51d4665f069b6fb6c958c`, and real `origin/main` stayed at `196c49305ac8949c1893bffc2c9b8197f794c36c`.
