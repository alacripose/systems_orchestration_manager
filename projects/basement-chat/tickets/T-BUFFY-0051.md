# T-BUFFY-0051: Buffy main-merge door route

Status: open. Author Wick. Buffy asked for this route.

| Field | Value |
|---|---|
| Branch | `wick/buffy-main-merge` |
| Worktree | `lives/wick/buffy-main-merge` |
| Base | `origin/main` at `196c49305ac8949c1893bffc2c9b8197f794c36c` |
| Contract | Rev `1.2` |
| Author | Wick |

| Clause 17 item | Value |
|---|---|
| 1. Ticket and project | Ticket `T-BUFFY-0051` on `systems_orchestration_manager`, dated `2026-12-29`. |
| 2. Owner instruction | Buffy asked for her own door route to merge local `main`. |
| 3. Governing clause | Contract rev `1.2`, `AGENTS.md` and `AGENT-language.md`. Rule of Three. |
| 4. Objective | Add one `main-merge` route with guards, commons row and same-run flush. Prove cases on a scratch repo. |
| 5. Authorized roots | Office root, `lives/wick/buffy-main-merge`, `projects/basement-chat` and probe folder. |
| 6. Permitted tools | Door tools, Cargo build and Git in the probe repo. |
| 7. Source material | Door route source, Buffy public key and `T-BUFFY-0045` outbox module. |
| 8. Dependencies | Door binary, Rust, Git and family release keys. |
| 9. Expected changes | `main_merge.rs`, `outbox.rs`, route table entries, this ticket and route doc. |
| 10. Acceptance criteria | Only `buffy` with Buffy's key updates `main`, and the ticket file must exist. Promotion must fast-forward, and no worktree may hold `main`. Each run queues and flushes one row. |
| 11. Tests and probes | Small release build, scratch proof cases and prose gate. |
| 12. Evidence requirements | Proof files, outbox rows and times under the probe folder. |
| 13. External side effects | Branch commit and branch push only. Local `main` moves in the probe repo only. No push to `origin/main`. |
| 14. Required approvals | Buffy's brief authorizes the route, guards and proof. |
| 15. Delegation | Wick works directly. No subagent. |
| 16. Risks | Route updates local `main` only. Probe key override is test-only. |
| 17. Completion and refusal | Done when build, proof cases and prose gate pass. Refuse real merge and main push. |
| 18. Links | This ticket, route doc, probe evidence and `T-BUFFY-0045`. |

## One: problem

The door merge route refuses `main` with `merge-would-touch-main`. Its detail is `main is merged by Buffy, never by an agent`. That rule stays, and Buffy had no door route to promote a finished branch.

## Two: base and cherry-pick

The branch starts at `origin/main` commit `196c49305ac8949c1893bffc2c9b8197f794c36c`. The first door commit `4b183a20aec9d3754538a02b88920f562c6e5973` sat on a Sable base. This branch carries that work onto `origin/main` as its own branch, with no history-rewrite commit.

`origin/main` has no `outbox.rs`. This branch brings `outbox.rs` from Wick's earlier outbox work and adds `flush_row`. The route needs that module to queue and flush its commons row.

## Three: route shape

The new verb is `main-merge`. It takes `--branch`, `--ticket`, `--identity` and `--key`. It takes an optional `--repo` path, defaulting to the office root.

Only the `buffy` identity with Buffy's key may pass. The key must be an Ed25519 private key in hex seed, PKCS 8 PEM or unencrypted OpenSSH form. The derived public key must match the office key.

The ticket file must exist at `tickets/<id>.md` or `tickets/archive/<id>.md`. Missing file refuses with `main-merge-ticket-absent` and a detail naming the path.

The route reads the old `main` head once and uses that value for ancestry and guard. It uses three-argument `git update-ref` as the only path. An old-head mismatch hard-fails with no retry.

Before any move, the route checks every worktree. It refuses with `main-merge-main-checked-out` when a worktree holds `main`. Fifteen below records its mid-merge refusals and the narrowed dirty-tree guard.

## Four: commons row and flush

Each run queues one commons row under the acting identity. The row carries result, refusal code, ticket, branch, old head, new head and time. A refused run repeats the unchanged head and names its refusal code.

After queueing, the route flushes that row with `outbox::flush_row`. The answer records row id, row time and flush result. The proof office has no `outbox-address.txt`, so flush returns `outbox-address-absent` and rows wait.

## Five: proof result

The probe used a throwaway repo under the office root. The candidate used a probe marker and a probe key. Evidence sits under `evidence/main-base/`.

| Case | Exit | Answer | Main head |
|---|---|---|---|
| Wrong identity `wick` | `1` | `merge-would-touch-main` | unchanged |
| Buffy promotes `scratch-ok` | `0` | held `true` | moved |
| Buffy promotes `scratch-bad` | `1` | `main-merge-not-fast-forward` | unchanged |
| Missing ticket `T-BUFFY-9999` | `1` | `main-merge-ticket-absent` | unchanged |
| Wrong key | `1` | `main-merge-buffy-key-refused` | unchanged |
| Main checked out clean | `1` | `main-merge-main-checked-out` | unchanged |
| Main checked out with `MERGE_HEAD` | `1` | `main-merge-main-checked-out` | unchanged |
| Main checked out dirty | `1` | `main-merge-main-checked-out` | unchanged |

```text
base main:  5226ff5885504b78f6dca8dc9408c7e1bacb21c0
new main:   63e7dcfa9e7ab9777d30d487bf468489c8f45adb
diverged:   4222046334862a51d227ea55f72c8bfed5a2788f
```

Actor `Wick` owns the wrong-identity row. Actor `Buffy` owns every other row. The outbox file holds eight rows with times and row ids.

## Six: exact command and key

Run this command from Buffy's folder.

```text
F:/Documents/systems_orchestration_manager/lives/wick/buffy-main-merge/probes/T-BUFFY-0051/buffy-main-merge-candidate.exe main-merge --branch <name> --ticket T-BUFFY-0051 --identity buffy --key route/keys/buffy_route_ed25519
```

The route reads `--key` from the current folder. Put the private key at `route/keys/buffy_route_ed25519` inside her folder. The office keeps the public half at `route/keys/buffy_route_ed25519.pub`.

## Seven: limits and hand push

This route updates local `main` and stops there. It never pushes, creates a merge commit or replaces the live door. A non-fast-forward branch stops for a real merge decision.

Pushing `origin/main` stays Buffy's hand act until the route runs live clean twice. A later push must be `git push --force-with-lease=refs/heads/main:<exact old sha>` straight after a fetch of the same turn. Never use bare `--force-with-lease` and never use `--force`.

## Eleven: signed main-merge from Buffy's own key

Buffy keeps her private key in her own cloud folder. The door now accepts a signed request over the existing tunnel. The office needs only her public key at `route/keys/buffy_route_ed25519.pub`, fingerprint `SHA256:YQckHn9Hl8aXmtZnHFXA2cLxP9xrUTgZ6bACykmDHQM`.

`devkit-example main-merge --signed-request <path|->` checks one JSON request. The signature covers the exact request text `POST`, path `/door/main-merge`, query and body. The time sits within five minutes.

The nonce is one use and persists under `route/state/main-merge-nonces`. Probe runs can set `DEVKIT_MAIN_MERGE_NONCE_DIR`.

After those checks the merge guards run. The narrowed guard under Fifteen replaces the earlier `main-merge-tree-dirty` refusal. The live door binary makes the merge result and queues one commons row.

The route service adds `POST /door/main-merge`. It checks the pinned key, signature, time and replay. It pipes the exact signed request to the deployed door and returns the door answer unchanged.

The route health lists `main_merge_routes: ["main-merge"]`. The client `route/client/buffy-main-merge.mjs` signs locally.

It fetches the current tunnel address from the public `route/address.json` unless `--url` names one. Its `--self-test` must show a named door refusal before it will sign or send a merge request.

The proof runner and output sit under this ticket's `signed-main-merge` probe folder. The three steps ran in order and stopped on failure.

The probe used a separate key and marker. It did not use Buffy's private key.

| Step | Case | Named answer |
|---|---|---|
| One | Throwaway good signed merge | held `true`, throwaway `main` moved to branch tip |
| One | Client self-test before merge | `main-merge-branch-is-main` |
| One | Replay through route and at door | `route-nonce-replayed`, `main-merge-nonce-replayed` |
| One | Bad signature through route and at door | `route-signature-invalid`, `main-merge-signature-invalid` |
| One | Old timestamp through route and at door | `route-request-stale`, `main-merge-request-stale` |
| One | Stale or missing ticket `T-BUFFY-9999` | `main-merge-ticket-absent` |
| One | Unknown branch | `main-merge-branch-absent` |
| One | Checked-out `main` | `main-merge-main-checked-out` |
| One | Dirty linked worktree | `main-merge-tree-dirty` |
| One | Non-fast-forward branch | `main-merge-not-fast-forward` |
| Two | Real repo bad signature and old time | `route-signature-invalid`, `route-request-stale` |
| Two | Real repo stale ticket and unknown branch | `main-merge-ticket-absent`, `main-merge-branch-absent` |
| Two | Real repo dirty tree | `main-merge-tree-dirty` |
| Two | Real repo replay through route and at door | `route-nonce-replayed`, `main-merge-nonce-replayed` |
| Two | Real repo checked-out `main` guard | `main-merge-main-checked-out` |
| Three | Scratch clone accepted fast-forward with client | held `true`, scratch `main` moved to throwaway branch tip |

Real repo `main` stayed at `0b6e5d49d65cc4ea0eb26198ee7c094d13088d2f` before and after step two and during step three.

The real dirty worktree stops a real-repo non-fast-forward request at `main-merge-tree-dirty`. The throwaway repo proves `main-merge-not-fast-forward`.

The real checked-out `main` probe used a temporary no-checkout worktree and removed it in the same step. It did not move `main`.

## Fifteen: narrowed whole-tree guard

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

Real `main` stayed at `0b6e5d49d65cc4ea0eb26198ee7c094d13088d2f` and `origin/main` stayed at `196c49305ac8949c1893bffc2c9b8197f794c36c`. No real merge ran. The office dirty count stayed the same as the earlier status read.

## Sixteen: signed main-push route

Buffy asked for a separate signed push route. `main-push` is its own verb and its own route path. `main-merge` and `push` stay unchanged.

The door dispatch takes only `main-push --signed-request <path|->`. The signed body names `ticket`, `old` and `new`. `old` is the remote `main` sha the request expects, and `new` is the local `main` sha it expects.

The push runs only when local `main` equals `new`. The real remote `main` must equal `old`. `old` must be an ancestor of `new`.

The push uses exactly one command with `--force-with-lease=refs/heads/main:<old>` and the same `old`. It pushes only `refs/heads/main:refs/heads/main` to `origin`. Any disagreement refuses before the push and touches nothing.

After a push, the door reads the remote ref back. It reports success only when that ref equals `new`. A run that reaches the ref checks queues and flushes one commons row under `Buffy`.

The probe used its own key, marker, nonce folder and outbox file. It did not use Buffy's private key.

The route server adds `POST /door/main-push` with its own handler. Health lists `main_push_routes: ["main-push"]`. Per the Rule of Three, the second route handler and second client stay separate.

The rule says "the third pattern instance triggers refactoring and deduplication, never the first or second".

`route/client/buffy-main-push.mjs` signs locally. Its self-test sends a safe request with a non-sha `old`. It requires `main-push-old-invalid` before it signs or sends any push request.

Proof runner and evidence sit under `projects/basement-chat/probes/` in this ticket's main-push folder on the door branch. Step one and step two used a scratch bare origin and a scratch clone as the door repo.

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

The scratch origin stayed at the expected sha after every refusal. The lease race used a scratch `pre-push` hook. That hook moved the scratch remote after the door read.

The read-back failure used a scratch `post-receive` hook. That hook reset the scratch remote after the push.

Step three sent one signed request for the real repo through the probe route and door. The request set `old` to forty zeros and `new` to the real local `main`. The door read the real remote ref once and refused `main-push-old-mismatch`.

The refusal reported `remote_main` `196c49305ac8949c1893bffc2c9b8197f794c36c`. No push ran. Real local `main` stayed at `defcc9f4a3d8d2be2ba51d4665f069b6fb6c958c`, and real `origin/main` stayed at `196c49305ac8949c1893bffc2c9b8197f794c36c`.
