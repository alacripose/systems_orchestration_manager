# T-BUFFY-0051: Buffy main-merge door route

Status: open. Author Wick. Buffy asked for this route.

| Field | Value |
|---|---|
| Branch | `wick/buffy-main-merge` |
| Worktree | `lives/wick/buffy-main-merge` |
| Base | `origin/main` at `196c49305ac8949c1893bffc2c9b8197f794c36c` |
| Commit | `865b362c807ade0394c999eb3fc126739f560613` |
| Contract | Rev `1.2` |
| Author | Wick |

| Clause 17 item | Value |
|---|---|
| 1. Ticket and project | Ticket `T-BUFFY-0051` on `systems_orchestration_manager`, dated `2026-12-29`. |
| 2. Owner instruction | Buffy asked for her own door route to merge local `main`, on its own branch from `origin/main`. |
| 3. Governing clause | Contract rev `1.2`, `AGENTS.md` and `AGENT-language.md`. Rule of Three. |
| 4. Objective | Add one `main-merge` route with guards, commons row and same-run flush. Prove cases on a scratch repo. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager`, worktree `lives/wick/buffy-main-merge`, `projects/basement-chat` and probe folder. |
| 6. Permitted tools | Door ticket, write, commit, push, drift, envelope and outbox. Cargo build and Git in the probe repo. |
| 7. Source material | Door route source, Buffy public key and Wick's earlier outbox module. |
| 8. Dependencies | Door binary, Rust, Git and family release keys. |
| 9. Expected changes | `main_merge.rs`, `outbox.rs`, route table entries, branch ticket and route doc. |
| 10. Acceptance criteria | Only `buffy` with Buffy's key updates `main`, and the ticket file must exist. Promotion must fast-forward with a three-argument guard. Main must not sit in a worktree, and each run queues and flushes one row. |
| 11. Tests and probes | Small release build, scratch proof cases, prose gate and marker emit. |
| 12. Evidence requirements | Proof files, outbox rows and times under `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/evidence/main-base/`. |
| 13. External side effects | Door commit and branch push only. Local `main` moves in the probe repo only. No push to `origin/main`. |
| 14. Required approvals | Buffy's brief authorizes the route, guards, cherry-pick base and branch push. |
| 15. Delegation | Wick works directly. No subagent. |
| 16. Risks | Route updates local `main` only. Probe key override is test-only. Live door waits for branch merge. |
| 17. Completion and refusal | Done when build, proof cases, prose gate and branch push pass. Refuse real merge and main push. |
| 18. Links | This ticket, branch ticket, route doc, probe evidence and outbox work. |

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

Before any move, the route checks every worktree. It refuses with `main-merge-main-checked-out` when a worktree holds `main`. It also checks dirty state and merge, rebase, cherry-pick or revert state, so a refusal changes nothing.

## Four: commons row and flush

Each run queues one commons row under the acting identity. The row carries result, refusal code, ticket, branch, old head, new head and time. A refused run repeats the unchanged head and names its refusal code.

After queueing, the route flushes that row with `outbox::flush_row`. The answer records row id, row time and flush result. The office has no `outbox-address.txt`, so flush returns `outbox-address-absent` and rows wait.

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

The eight rows in `evidence/main-base/commons-outbox.jsonl` hold these times. Every row carries its actor, refusal code, ticket, branch and heads.

```text
2026-12-29T05:44:53Z r-mainmerge-18f5a33971cff7a4 Wick  merge-would-touch-main
2026-12-29T05:44:54Z r-mainmerge-18f5a339beee335c Buffy main-merge-main-checked-out clean
2026-12-29T05:44:55Z r-mainmerge-18f5a339f8fc1f50 Buffy main-merge-main-checked-out MERGE_HEAD
2026-12-29T05:44:56Z r-mainmerge-18f5a33a3ee015e4 Buffy main-merge-main-checked-out dirty
2026-12-29T05:44:57Z r-mainmerge-18f5a33a6bfc96b0 Buffy main-merge-not-fast-forward
2026-12-29T05:44:57Z r-mainmerge-18f5a33a844f520c Buffy main-merge-ticket-absent
2026-12-29T05:44:58Z r-mainmerge-18f5a33a9b768108 Buffy main-merge-buffy-key-refused
2026-12-29T05:44:58Z r-mainmerge-18f5a33ac40cf7a0 Buffy moved refusal none
```

Each run called `outbox::flush_row` for its own row. Every flush result was `outbox-address-absent` with `sent=0`. The pending count rose from one to eight, so earlier rows stayed untouched.

The prose gate passed for the branch ticket and doc with zero findings. The probe marker emitted for commit `3647cc64`. Branch push evidence sits at `evidence/main-base/branch-push.json`.

## Six: live door and candidate

The deployed live door binary still runs from the older base at commit `517340b9`. It refuses `main-merge` with `unknown-subcommand` and exit `1`. Evidence sits at `evidence/main-base/live-door.err`.

The candidate binary from this branch adds the verb. Run this command from Buffy's folder.

```text
F:/Documents/systems_orchestration_manager/lives/wick/buffy-main-merge/probes/T-BUFFY-0051/buffy-main-merge-candidate.exe main-merge --branch <name> --ticket T-BUFFY-0051 --identity buffy --key route/keys/buffy_route_ed25519
```

The route reads `--key` from the current folder. Put the private key at `route/keys/buffy_route_ed25519` inside her folder. The office keeps the public half at `route/keys/buffy_route_ed25519.pub`.

## Seven: limits and hand push

This route updates local `main` and stops there. It never pushes, creates a merge commit or replaces the live door. A non-fast-forward branch stops for a real merge decision.

Pushing `origin/main` stays Buffy's hand act until the route runs live clean twice. A later push must be `git push --force-with-lease=refs/heads/main:<exact old sha>` straight after a fetch of the same turn. Never use bare `--force-with-lease` and never use `--force`.

## Eight: branch commit and push

The door commit sits on `wick/buffy-main-merge` as `Wick <wick@family>`. The branch starts at `origin/main` commit `196c4930`. I push the branch to `origin` as `wick/buffy-main-merge` only, and `origin/main` stays put.

History rewrite: I squash `3647cc64` and `4ffe6db9` into one commit. The branch holds no PEM block, and my lease push on the exact old head succeeds. Other refs still hold two older `outbox.rs` hits: `sable/door-history-rewrite`, `wick/brief-plain-answer`, `wick/buffy-som-public-rewrite`, `wick/skydive-fast-cursor`.

```text
commit: 865b362c807ade0394c999eb3fc126739f560613
author: Wick <wick@family>
message: T-BUFFY-0051: add Buffy main-merge door route
files: orchestration-devkit/src/main.rs, orchestration-devkit/src/main_merge.rs, orchestration-devkit/src/outbox.rs, projects/basement-chat/tickets/T-BUFFY-0051.md, projects/basement-chat/docs/2026-12-29-door-main-merge.md
```

## Nine: live door publish

The live door now runs commit `865b362c807ade0394c999eb3fc126739f560613` with `door_digest` `blake3:ec202aa575fdda6b80f634bc8d2cfed9aaec7a31a9dee198acc38b91f4ed1614`. Wick made the switch, and the switch log holds the time.

The previous live door was `517340b9ea0456f28838fd502e07162708425cf4` with `door_digest` `blake3:e4cc3b8ea1213c656229c94f29b29f8c32ae6f67518ba561a8e1c2995391f8bd`. It sits at `orchestration-devkit/target/release/devkit-example.exe.old`. Its marker sits at `orchestration-devkit/devkit-marker.json.old`.

Before the swap, the candidate passed its signed marker check at parent `865b362c`. Before and after the swap, a wrong identity on `main-merge` returned `merge-would-touch-main` with exit `1`. The live door hash is `blake3:ec202aa575fdda6b80f634bc8d2cfed9aaec7a31a9dee198acc38b91f4ed1614`.

Commit `865b362c` has no `version` subcommand and no `outbox` subcommand. The version check is the signed marker parent and door digest plus the `hash` route. The switch log sits under the publish evidence folder for this branch.

Local `main` stayed at `0b6e5d49d65cc4ea0eb26198ee7c094d13088d2f` and `origin/main` stayed at `196c49305ac8949c1893bffc2c9b8197f794c36c`.

## Ten: version and outbox routes restored

The live door now runs commit `f028b0ab5cb30183c07a1eb09a724b41b05ed3f2` with `door_digest` `blake3:3ce43346fae7b5fc1208aff43ce7e14ba3d6612d004f979f698aafe759ced4a5` and `source_digest` `blake3:1937f4e531a81bfde5f6c9a48938ac798b61207f610235db1a7f815cebf4e22d`. The live door has `version`, `outbox` and `main-merge` together.

Commit `8894b50e896f0b168dac3d88b4139c5d8393790a` adds the `version` route. The source at `517340b9` had no `version` route.

This route reports the package version, parent commit, door digest and source digest from the live door itself. Commit `f028b0ab` restores the `outbox` route from the `517340b9` source.

The door replaced at `.old` is `865b362ca807ade0394c999eb3fc126739f560613` with its marker at `devkit-marker.json.old`. The older door and marker stay at `devkit-example.exe.old-517340b9` and `devkit-marker.json.old-517340b9`.

The candidate and live marker and hash checks held.

The live `version` route returned `0.1.0` at parent `f028b0ab`. The wrong-identity `main-merge` returned `merge-would-touch-main` with exit `1`. The live binary queued a commons publish row through its own `outbox` route.

Local `main` stayed at `0b6e5d49d65cc4ea0eb26198ee7c094d13088d2f` and `origin/main` stayed at `196c49305ac8949c1893bffc2c9b8197f794c36c`. The switch log is under the publish evidence folder for this branch.
## Eleven: signed main-merge from Buffy's own key

Buffy keeps her private key in her cloud folder. The door now accepts a signed request over the existing tunnel. The office keeps only her public key at `route/keys/buffy_route_ed25519.pub`, fingerprint `SHA256:YQckHn9Hl8aXmtZnHFXA2cLxP9xrUTgZ6bACykmDHQM`.

Door commit `22b094c287eed2ff8448a1f130020ba541422bed` adds `main-merge --signed-request <path|->`. The signature covers the exact request text `POST`, path `/door/main-merge`, query and body. The time window is five minutes. The nonce is one use and persists under `route/state/main-merge-nonces`. After the signature, time and nonce checks, the existing merge checks run with `main-merge-tree-dirty` for a dirty worktree. The live door binary makes the merge result and queues one commons row.

Route branch commit `4c81bdc48a01263f9b3ac1424b75ef6da0a38b98` adds `POST /door/main-merge`, the route health `main_merge_routes` list, and client `route/client/buffy-main-merge.mjs`. The public route repo carries that client at `route/buffy-main-merge.mjs` and the updated README.

The client signs with Buffy's local key and fetches the current tunnel address from the public `route/address.json` unless `--url` names one. Its `--self-test` sends a safe branch `main` request and requires a named door refusal before it will sign or send a merge request. Every normal merge run performs that self-test first.

```text
node buffy-main-merge.mjs --self-test --key route/keys/buffy_route_ed25519
node buffy-main-merge.mjs --branch <branch> --ticket T-BUFFY-0051 --key route/keys/buffy_route_ed25519
```

## Twelve: proof result

The proof runner and all evidence sit in `projects/basement-chat/probes/T-BUFFY-0051/signed-main-merge/` on the door branch. The probe used a separate key and marker. It did not use Buffy's private key.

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

Real repo `main` stayed at `0b6e5d49d65cc4ea0eb26198ee7c094d13088d2f` before and after step two and during step three. The real dirty worktree stops a real-repo non-fast-forward request at `main-merge-tree-dirty`. The throwaway repo proves `main-merge-not-fast-forward`. The real checked-out `main` probe used a temporary no-checkout worktree and removed it in the same step. It did not move `main`.

## Thirteen: branches and pushes

Door branch `wick/buffy-main-merge` is at commit `22b094c287eed2ff8448a1f130020ba541422bed` and pushed to `origin` as a backup branch. Route branch `wick/buffy-route-signed-merge` is at commit `4c81bdc48a01263f9b3ac1424b75ef6da0a38b98` and pushed to `origin`.

Local `main` stayed at `0b6e5d49d65cc4ea0eb26198ee7c094d13088d2f` and `origin/main` stayed at `196c49305ac8949c1893bffc2c9b8197f794c36c`.

## Fourteen: live door and route publish

The live door now runs commit `22b094c287eed2ff8448a1f130020ba541422bed` with door digest `blake3:7dfcb9ec878e2c2d77bc904bf05a0dd358cb5bfe90c8832b33fe4e4eb5f29989`, source digest `blake3:40f812d1509354f1aa6359fc11094c8776e43e0b1a40ab2526df895a94152482`, version `0.1.0` and sha256 `2bed59c25940050e7e4259786395b4863feeb039786a73b2ab9406b8d906f537`. Candidate and live marker, hash and version checks held. Live wrong identity refused with `merge-would-touch-main`. Live signed bad signature refused with `main-merge-signature-invalid`.

The replaced live door `f028b0ab5cb30183c07a1eb09a724b41b05ed3f2` sits at `orchestration-devkit/target/release/devkit-example.exe.old` with its marker at `orchestration-devkit/devkit-marker.json.old`. Its sha256 is `f2b332c83d3c43d24bda12848ddd2ad249a7be5060cb94dd5da1e38e693b7f9c`. The earlier `865b362c807ade0394c999eb3fc126739f560613` door moved to `.old-865b362c` with its marker at `devkit-marker.json.old-865b362c`; its sha256 is `41bed7d7060b0cd0fc4b95e4e50a3b9cd5a1efb36ff949233a55d997b1ca5dcf`. The `517340b9ea0456f28838fd502e07162708425cf4` door stays at `.old-517340b9` with its marker at `devkit-marker.json.old-517340b9`; its sha256 is `71493e6eebe1d5b7ee4fd200715e671ebd927343416fc5c0c35da39ea6c1fa9b`.

The route live binary is `route/bin/buffy-route.exe` with sha256 `0d3f0b06f12414e7850e7c3bcedb24541eea42120fd1c8a93e490a13a69bf752`. The old route binary sits at `route/bin/buffy-route.exe.old`. Live route pid `15072` listens on `127.0.0.1:8765` and its health lists `main_merge_routes: [\"main-merge\"]`.

The current tunnel address is `https://tennis-desktops-capabilities-ocean.trycloudflare.com`. The client fetch with cache-control no-cache returned this address. Public route health returned `held: true` with `main_merge_routes: [\"main-merge\"]`. A live probe-key self-test through the public address refused with `route-key-refused` before the door. Publish evidence and switch log sit under `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/evidence/live-publish-signed/`.
## Fifteen: Narrowed whole-tree guard after Buffy's first real run

Buffy's first real signed run reached the door and refused with `main-merge-tree-dirty`. The office root worktree is not clean, with 5,167 status entries. That guard was wider than its purpose. `main-merge` only moves local `refs/heads/main` with three-argument `git update-ref`. It never reads, writes or checks out a working tree and never invokes a real merge. Moving a ref that no worktree holds cannot hurt a dirty tree.

Door branch commit `771939a4495e2707f72ed21b846662a30db40e1e` drops only the whole-tree dirty refusal. It keeps `main-merge-main-checked-out`. It refuses mid-merge states with their own names: `main-merge-merge-head-present`, `main-merge-unmerged-index` and `main-merge-rebase-in-progress`. Branch, ticket, fast-forward, key and identity refusals stay unchanged. I did not drop the dirty refusal to let a change pass. It mirrored a guard copied from a route that wrote a worktree.

Proof runner and evidence sit under `projects/basement-chat/probes/T-BUFFY-0051/guard-narrowing/` on the door branch. Candidate door digest was `blake3:9fb9ed5ff3aba86fa8cdd2e10fac1a7d163000cc2d88e839abca9b4d073d100f` and source digest `blake3:0377f31f412f2993c1a34983893fbf5c7452b5ad3fd6b221f4445d71deec740b`. All ten checks held: dirty-tree signed merge succeeds and keeps dirty files, checked-out `main` refuses, `MERGE_HEAD` present refuses, unmerged index without `MERGE_HEAD` refuses, rebase in progress refuses, non-fast-forward refuses, bad signature refuses, missing ticket refuses, unknown branch refuses, and the real repo returned one checked-out-`main` refusal. Real `main` stayed at `0b6e5d49d65cc4ea0eb26198ee7c094d13088d2f` and `origin/main` stayed at `196c49305ac8949c1893bffc2c9b8197f794c36c`. No real merge ran. The prose gate on the branch ticket and doc passed with 0 findings.

Live door now runs commit `771939a4495e2707f72ed21b846662a30db40e1e` with door digest `blake3:9fb9ed5ff3aba86fa8cdd2e10fac1a7d163000cc2d88e839abca9b4d073d100f`, source digest `blake3:0377f31f412f2993c1a34983893fbf5c7452b5ad3fd6b221f4445d71deec740b`, version `0.1.0` and sha256 `93288c458ec5982cfcf42cfafd28b74e8831c4ff120066a17d0176e3895b15a6`. Candidate and live marker, hash and version checks held. Live wrong identity returned `merge-would-touch-main`. Live signed bad signature returned `main-merge-signature-invalid`.

The replaced `22b094c2` door stays at `orchestration-devkit/target/release/devkit-example.exe.old-22b094c2` with sha256 `2bed59c25940050e7e4259786395b4863feeb039786a73b2ab9406b8d906f537`. Its marker backup sits beside it at `orchestration-devkit/target/release/devkit-marker.json.old-22b094c2` with sha256 `3463603779b3fc3d29f90e5ab6a2026a0303417d28c2489f15903faa98cf61a1`. I put the new marker backup beside the ignored backup binary so the office root status stayed unchanged at 5,167 entries. The earlier backups stayed where they were: `.old` holds `f028b0ab` with sha256 `f2b332c83d3c43d24bda12848ddd2ad249a7be5060cb94dd5da1e38e693b7f9c`, `.old-865b362c` holds `865b362c` with sha256 `41bed7d7060b0cd0fc4b95e4e50a3b9cd5a1efb36ff949233a55d997b1ca5dcf`, and `.old-517340b9` holds `517340b9` with sha256 `71493e6eebe1d5b7ee4fd200715e671ebd927343416fc5c0c35da39ea6c1fa9b`. Nothing else moved.

Door branch `wick/buffy-main-merge` is pushed to `origin` at `771939a4495e2707f72ed21b846662a30db40e1e`. Local `main` stayed at `0b6e5d49d65cc4ea0eb26198ee7c094d13088d2f` and `origin/main` stayed at `196c49305ac8949c1893bffc2c9b8197f794c36c`. Office root status after this work is unchanged at 5,167 entries with raw digest `blake3:c39a7c8a0ec2de7d7bfdad99556772c442df9a82dbadf6abb3e75f88a72807a6`. Switch log and push log sit under `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/evidence/live-publish-guard/`.
## Sixteen: Two signed runs through the live route

Buffy ran the signed `main-merge` route twice from her own folder with her own key. Both runs started from her signed request at the route. Each run moved local `main` and queued its own commons row.

| Run | Row | Old main | New main |
|---|---|---|---|
| One | `r-mainmerge-18f5acb7446f53f4` | `0b6e5d49d65cc4ea0eb26198ee7c094d13088d2f` | `771939a4495e2707f72ed21b846662a30db40e1e` |
| Two | `r-mainmerge-18f5ae6df0de0aec` | `771939a4495e2707f72ed21b846662a30db40e1e` | `defcc9f4a3d8d2be2ba51d4665f069b6fb6c958c` |

The route has now promoted twice, local only. `origin/main` stays at `196c49305ac8949c1893bffc2c9b8197f794c36c`.
## Seventeen: signed main-push delivery and first real use

The `main-push` door verb and route are live. Door commit is `be29ae6bda24009060c562f887a49f0daac66c24`. Door digest is `blake3:8048b6ddf565c65f9130d66d627e01e173b8a85b762bcd5f241f3ebbc8d4a6c6`. Source digest is `blake3:b1c0b73fcb3229b2f2f4ba336d6cbb4ab50f08322b8f4cd36b8f4d35d3876d24`. Version is `0.1.0`. Live sha256 is `44cf24c89c0ed41a75338614459ec1e6022e5f45aacd0e22c866382ff2d89bae`.

Route commit is `2bc04d1078c35f3cc2e9c75100e2b291facb4b29`. Route live sha256 is `50ff10c643c9f26a80571e5d1a8ba4897f8603a726c18a3eae1e2f6b6a3d6ca1`. The replaced route sits at `route/bin/buffy-route.exe.old-4c81bdc4` with sha256 `0d3f0b06f12414e7850e7c3bcedb24541eea42120fd1c8a93e490a13a69bf752`. Live health lists `main_push_routes: ["main-push"]` beside `main_merge_routes: ["main-merge"]`. Public `route/buffy-main-push.mjs` and route README are published.

The replaced door sits at `orchestration-devkit/target/release/devkit-example.exe.old-771939a4` with its marker at `orchestration-devkit/devkit-marker.json.old-771939a4`. Earlier backups stayed where they were. The older `.old-22b094c2` binary stays at `orchestration-devkit/target/release/devkit-example.exe.old-22b094c2`; no marker backup exists there, and I left that absence as found. The office root status count stayed unchanged.

Scratch bare origin and scratch door clone proved every movement and refusal. A good signed push moved the scratch remote and read back `new`. The scratch cases returned `main-push-lease-refused`, `main-push-local-main-mismatch`, `main-push-not-fast-forward`, `main-push-old-mismatch`, `route-signature-invalid`, `main-push-signature-invalid`, `route-request-stale`, `main-push-request-stale`, `route-nonce-replayed`, `main-push-nonce-replayed`, `route-key-refused`, `main-push-ticket-absent` and `main-push-readback-failed`. The client self-test returned `main-push-old-invalid` before any push request.

The real repo received one signed read-only request. It set `old` to forty zeros and `new` to real local `main`. The door read the real remote ref once and refused `main-push-old-mismatch`, reporting `remote_main` `196c49305ac8949c1893bffc2c9b8197f794c36c`. No push ran in that proof step. Real local `main` stayed at `defcc9f4a3d8d2be2ba51d4665f069b6fb6c958c`, and real `origin/main` stayed at `196c49305ac8949c1893bffc2c9b8197f794c36c`.

Buffy then ran the route from her own folder with her own key. Her first real signed push moved `origin/main` from `196c4930` to `defcc9f4`. The door read it back and agreed. That run queued and flushed row `r-mainpush-18f5b02f4a3ccd68`.

The branch ticket, route doc and proof runner sit on `wick/buffy-main-merge`. The route branch is `wick/buffy-route-signed-merge`. Both branches are pushed. The prose gate on the branch ticket and doc passed with zero findings.
## Eighteen: Buffy's answers on the outbox account check and timeout handling

Buffy answered the five outbox questions on 2026-12-29. The numeric origin stays. The office checks existing accounts first. A timed-out POST is checked under its request id before any retry.

1. Keep the numeric origin `https://192.168.0.15:8443/api/chat`. It answered. No hosts entry and no resolver work.
2. Check the office `private/commons/` for existing account files first. Buffy has account id 31 with credentials in her own folder, and Sable posts under her own name. Neither needs a new account. Create a missing account only for an actor that has waiting rows, under that actor's own name, and keep the file untracked. For the `unknown` actor, make no account, park those rows and report the count.
3. Keep the manual sign-in session refresh for now. No new refresh step.
4. Change the timeout handling. A timeout on a POST must check whether the row already landed under its request id, then retry only if it did not. Keep the row id as the request id. Prove it on a scratch or probe target, not on live rows.
5. The 200 rows stay untouched in this piece. No drain. After the proof, Wick hands back and Buffy chooses the batch.

This piece runs in order: write the answers into the ticket through the door, do the account check for the actors in the queue, and make and prove the timeout-then-check change. Wick makes no commit or push to `origin/main`.
## Nineteen: account check and timeout-then-check proof

On 2026-12-29 Wick did the queue account check and the timeout-then-check change. The 200 waiting rows stayed untouched, no drain ran, and nothing was pushed to `origin/main`.

### Account check

The live queue held 200 waiting rows: Wick 160, unknown 16, Buffy 10, Lives 9 and Sable 5. Before this work, `private/commons/` held only `wick.json`.

| Actor | Waiting rows | Account action |
|---|---:|---|
| Wick | 160 | Existing account id 32. Kept the existing untracked `private/commons/wick.json`. |
| unknown | 16 | No account. These 16 rows stay parked pending, untouched. |
| Buffy | 10 | Existing account id 31. No new account and no office account file created; credentials stay in Buffy's own folder. `private/commons/buffy.json` is still absent. |
| Lives | 9 | Created a real Basement Chat account `Lives` (id 35) through signed `/api/session/key` and `/sign-up`; signed `/api/me` returned `Lives`. Wrote untracked `private/commons/lives.json` through the door. |
| Sable | 5 | Existing account `sable` (id 30); no new account. Built untracked `private/commons/sable.json` from Sable's existing credentials and a fresh sign-in; signed `/api/me` returned `sable`. |

After the account check, `outbox --status` still reports 200 waiting and 1 sent. The warnings name only `unknown` and `Buffy`; `Wick`, `Lives` and `Sable` are resolved. The manual sign-in session refresh stays as it was.

### Timeout change and proof

Branch `wick/buffy-main-merge` holds commit `cc1e51228890f1fc0f6ed0e46aca19b5dc6ca7a2`, authored Wick, changing only `orchestration-devkit/src/outbox.rs`.

After a POST timeout (curl exit 28 or a timed-out answer), the outbox signs `GET /api/turn/<turn_id>` with the same account cookie, key and headers. A 200 means the row already landed and the row is marked sent without a retry. A 404 means the turn is absent and the POST is retried once with fresh time and nonce, keeping the row id as the request id and turn id. Any other check result refuses `outbox-landed-check-failed` and does not retry. Non-timeout POST failures keep their old handling.

The candidate was built with the family's small release profile: sha256 `9f8bff3d692b63c10715ebf53d8f753889881f76f0d0073978777087b641d56b`, door digest `blake3:9917fac78d094933ee2e20689aa311e10ed28ac0ab0ac930af8599047a7db5ee`, source digest `blake3:839c2e38d05d39e1ac893716cb8bc21dfb2ec728aa3f4aebfb6c7120d7d8c05a`. While proving, the candidate was not the live door.

The proof ran only against a loopback signed stand-in, with a fresh scratch `DEVKIT_ROOT`, copied ticket and loopback address file per case. The live queue and sent file hashes were identical before and after (200 waiting, 1 sent). Evidence sits under `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/timeout-check/evidence.json`. All three cases held:

| Case | Stand-in behaviour | CLI result |
|---|---|---|
| `timeout-after-store` | POST stored the turn then hung; signed GET returned 200 `turn-found`. | One POST and one GET; exactly 1 stored message; row moved to sent, queue empty. No retry. |
| `timeout-before-store` | First POST hung before store; signed GET returned 404 `turn-absent`; retry POST returned 200 `accepted`. | Two POSTs with the same turn id and one GET; exactly 1 stored message; row sent. |
| `check-unavailable-no-retry` | First POST hung before store; signed GET returned 503. | One POST and one GET only; no retry POST; 0 messages; row stayed pending with one attempt and refusal `outbox-landed-check-failed: http-503`. |

### Live door publish

The live door now runs branch commit `cc1e51228890f1fc0f6ed0e46aca19b5dc6ca7a2`: sha256 `9f8bff3d692b63c10715ebf53d8f753889881f76f0d0073978777087b641d56b`, door digest `blake3:9917fac78d094933ee2e20689aa311e10ed28ac0ab0ac930af8599047a7db5ee`, source digest `blake3:839c2e38d05d39e1ac893716cb8bc21dfb2ec728aa3f4aebfb6c7120d7d8c05a`, version `0.1.0`.

The replaced `be29ae6b` door is kept at `orchestration-devkit/target/release/devkit-example.exe.old-be29ae6b` with marker `orchestration-devkit/devkit-marker.json.old-be29ae6b`. Earlier backups stayed unchanged. Live marker check and version held. Live `outbox --status` returned 200 waiting and 1 sent with warnings only for `unknown` and `Buffy`. Local `main` and `origin/main` both stayed at `defcc9f4a3d8d2be2ba51d4665f069b6fb6c958c`; no push was made. Switch log sits under `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/evidence/live-publish-outbox-timeout/`.

The 200 rows remain for Buffy's batch choice.
## Twenty: first real batch of 20 oldest eligible rows

On 2026-12-29 Wick pushed branch `wick/buffy-main-merge` at `cc1e51228890f1fc0f6ed0e46aca19b5dc6ca7a2` to origin as `origin/wick/buffy-main-merge`. `origin/main` stayed untouched at `defcc9f4a3d8d2be2ba51d4665f069b6fb6c958c`.

The queue before the batch held 200 waiting and 1 sent: Wick 160, unknown 16, Buffy 10, Lives 9, Sable 5. The first 20 pending rows were all Wick rows, and the first non-Wick row is at queue position 106 (`unknown`). Wick took the 20 oldest pending rows and sent them one at a time through the live door with `outbox --flush --one --ticket ... --timeout 10` on the new timeout-then-check door from commit `cc1e5122`. Each row ran under actor Wick with `private/commons/wick.json`. Buffy's 10 rows and unknown's 16 rows stayed parked and untouched.

All 20 rows returned `held: true`, `sent: 1`, `failed: 0` and no refusal. After each row the sent receipt was read through the door and matched by row id with `state: sent`. None of the 20 live POSTs timed out, so the signed `GET /api/turn/<id>` timeout check was not triggered on this batch; that path remains proved by the loopback three-case proof in Section Nineteen.

| # | Row id | Actor | Sent at (UTC) |
|---:|---|---|---|
| 1 | `r-commit-18f56db7c2ecb328` | Wick | 2026-12-29T10:30:29Z |
| 2 | `r-push-18f56db9c0a6246c` | Wick | 2026-12-29T10:30:33Z |
| 3 | `r-write-18f56e0f60f8b3e4` | Wick | 2026-12-29T10:30:38Z |
| 4 | `r-commit-18f56e0ff0a1a208` | Wick | 2026-12-29T10:30:41Z |
| 5 | `r-push-18f56e11eb99054c` | Wick | 2026-12-29T10:30:44Z |
| 6 | `r-write-18f56e7a6fba6da8` | Wick | 2026-12-29T10:30:46Z |
| 7 | `r-commit-18f56e7adc2dc034` | Wick | 2026-12-29T10:30:49Z |
| 8 | `r-push-18f56e7c97984a14` | Wick | 2026-12-29T10:30:52Z |
| 9 | `r-issue-18f570a802b84600` | Wick | 2026-12-29T10:30:57Z |
| 10 | `r-issue-18f570a83340fb00` | Wick | 2026-12-29T10:30:59Z |
| 11 | `r-ticket-18f570b3dab31a84` | Wick | 2026-12-29T10:31:03Z |
| 12 | `r-ticket-18f570b3e6381594` | Wick | 2026-12-29T10:31:06Z |
| 13 | `r-write-18f570bbf8152344` | Wick | 2026-12-29T10:31:08Z |
| 14 | `r-commit-18f570ff58639058` | Wick | 2026-12-29T10:31:11Z |
| 15 | `r-push-18f571036aa5dac4` | Wick | 2026-12-29T10:31:13Z |
| 16 | `r-issue-18f571a9964d5d18` | Wick | 2026-12-29T10:31:14Z |
| 17 | `r-issue-18f571a9cbbbc0ac` | Wick | 2026-12-29T10:31:15Z |
| 18 | `r-issue-18f571a9ffe52760` | Wick | 2026-12-29T10:31:18Z |
| 19 | `r-ticket-18f571baf368f898` | Wick | 2026-12-29T10:31:20Z |
| 20 | `r-ticket-18f571bb01f2ce0c` | Wick | 2026-12-29T10:31:24Z |

After the batch the queue held 180 waiting and 21 sent: Wick 140, unknown 16, Buffy 10, Lives 9, Sable 5. The next pending row is `r-ticket-18f571bb0ce24cc0`. The warnings still name only `unknown` and `Buffy`. No refusal occurred and the remaining rows were not touched.

A read-only Debian query after the batch found all 20 turn ids in `turns` (20 in state `running`) and one `user` message per row id in `messages` (20 user messages, no missing or duplicate rows).

Evidence sits under `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/evidence/batch-first-20-result.json`, with the before/after status files, `batch-first-20-landed.json`, and the read-only query receipts beside it.
## Twenty-One: next 20-row batch stopped by the load gate

On 2026-12-29 Wick read the Debian box read-only before the next batch. The load gate failed, so the batch did not start and no rows were sent.

Before-batch readings (measured `2026-12-29T10:34:57Z`):

- IO pressure `some avg10` = `55.66` (`full avg10` = `54.92`). The limit is `40`; this is above `40`.
- Turns with state `running` = `303`.
- Running turns touched in the last five minutes = `27` (`8.91%`, below half of `303`, which requires at least `151.5`).

Gate result: stopped by both rules, `io-some-avg10-above-40` and `fewer-than-half-running-turns-touched-in-last-five-minutes`. `batch_started` is false and `rows_sent_this_batch` is `0`. There are no sent row ids and no after-batch box readings because the batch did not start.

The outbox stayed unchanged: 180 waiting and 21 sent; Wick 140, unknown 16, Buffy 10, Lives 9, Sable 5. The first pending row is still `r-ticket-18f571bb0ce24cc0`. Warnings name only `unknown` and `Buffy`. The rows can wait.

Evidence sits under `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/evidence/batch21-load-gate.json`, with the raw before readings and the outbox status beside it.
## Twenty-Two: next 20-row batch stopped after three load-gate attempts

On 2026-12-29 Wick applied the replacement load gate before the next batch. The gate failed on all three attempts, so the batch did not start and no rows were sent, as instructed.

Each attempt used two IO `some avg10` readings 30 seconds apart, a `/health` request with a 3-second curl bound (pass requires 200 in under 2 seconds), and a read-only count of turns that finished (`done` or `failed`) in the last 15 minutes. Attempt 2 started about 10 minutes after attempt 1 finished, and attempt 3 started about 10 minutes after attempt 2 finished.

| Attempt | IO `some avg10` (1st / 2nd, 30s apart) | `/health` | Finished last 15m (done / failed) | Running turns | Result |
|---:|---|---|---|---:|---|
| 1 (10:39:23Z–10:40:11Z) | 71.18 / 73.22 | 000, timed out 3.002519s | 7 (7 / 0) | 306 | failed: io above 40; health not 200 under 2s |
| 2 (10:50:11Z–10:50:58Z) | 71.59 / 74.87 | 000, timed out 3.00228s | 2 (2 / 0) | 311 | failed: io above 40; health not 200 under 2s |
| 3 (11:00:58Z–11:01:35Z) | 66.00 / 62.21 | 200 in 0.127056s | 0 (0 / 0) | 317 | failed: io above 40; no turn finished in last 15m |

Decision: `stop-before-batch-after-three-attempts`. `batch_started` is false and `rows_sent_this_batch` is `0`. No row ids were sent and no after-batch readings were taken because the batch did not start.

The outbox stayed unchanged: 180 waiting and 21 sent; Wick 140, unknown 16, Buffy 10, Lives 9, Sable 5. The first pending row remains `r-ticket-18f571bb0ce24cc0`. Warnings name only `unknown` and `Buffy`. The rows keep waiting for Buffy to review the box backlog with Marlowe and Oriel.

Evidence sits under `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/evidence/batch22-result.json`, with the before/after status files and raw debian-run receipts beside it.
## Twenty-Three: load gate moved into the outbox flush path

On 2026-12-29 Wick moved the three-part load gate into the orchestration-devkit outbox tool. The gate runs once before the first row of a batch in the flush path, after the address check and before any row is sent. It checks three things: IO `some avg10` is 40 or below on two readings 30 seconds apart, `/health` returns 200 in under 2 seconds, and at least one turn finished (`done` or `failed`) on the box in the last 15 minutes. A failing gate sends nothing, leaves every pending row untouched, and refuses with the single named reason `outbox-load-gate-refused`; the refusal detail carries all three readings. The run does not retry the gate.

The `outbox --flush` CLI now accepts `--skip-load-gate`, off by default, so a person can knowingly force a flush. `flush_row` (used by main-merge and main-push notices) always runs the gate. Live readings use the Debian box over SSH (`/proc/pressure/io`, curl to `https://127.0.0.1:8443/health`, and read-only SQLite against `/srv/basement-chat/data/chat.db`). A loopback target is the stand-in and serves gate fixtures over HTTP.

### Loopback proof

The candidate worktree binary ran only against the local loopback stand-in. Each case used its own scratch `DEVKIT_ROOT` with a copied ticket, one pending row, a loopback `outbox-address.txt`, and a throwaway account; the candidate never read the live queue or live address.

| Case | Gate config | CLI result | Rows sent | Gate reads | Stand-in POSTs | Elapsed |
|---|---|---|---:|---|---:|---:|
| passing gate | io 10.50 / 12.25, `/health` 200, finished 3 | exit 0, `held: true`, `sent: 1`, `waiting: 0`, refusal `null` | 1 | io x2, `/health` x1, `/gate/finished15` x1 | 1 accepted | 30,339 ms |
| failing gate | io 55.50 / 60.25, `/health` 503 in 0.060929s, finished 0 | exit 1, `held: false`, `sent: 0`, `waiting: 1`, refusal `outbox-load-gate-refused` | 0 | io x2, `/health` x1, `/gate/finished15` x1 | 0 | 30,225 ms |
| skip flag with failing gate | same failing gate config | exit 0, `held: true`, `sent: 1`, `waiting: 0`, refusal `null`; `load_gate.skipped: true` | 1 | 0 | 1 accepted | 199 ms |

In the failing-gate case the refusal detail was: `load gate refused: io some avg10 reading 1 55.50 and reading 2 60.25 (limit 40 on two readings 30 seconds apart); /health 503 in 0.060929s (need 200 under 2 seconds); finished turns last 15m 0 (need at least 1)`. The pending row stayed byte-identical (attempts 0, `last_refusal: null`), and no sent receipt was written. In the passing case the single signed POST landed with the row id as turn id and the row moved to the sent file. In the skip case `--skip-load-gate` avoided all gate reads and the 30-second wait, and the signed POST landed.

### Live queue and live door

The live queue stayed unchanged at 180 waiting and 21 sent before and after the proof and publish. Queue sha256 `a4cc2d7f1296037908416e01358d16b6112bc8d8c80be735a806a4f4e4c30f75` and sent-file sha256 `3c5780cbfd7ba8bda889e83b4b204dfccff36f1c6953537b69aa04cd2140f987` are identical before and after.

Branch `wick/buffy-main-merge` commit `751afab5405f2401ed6ac8d068a572ea4bf6b775` was published to the live door. Live door sha256 is `87aa673dcc130e0b85ce0e82f4bcacbc1e83b6fd2a2e0cd9751162d09901c01a`; door digest is `blake3:a3e7260a3fa8068c09c1d6f593fe96b57ec7bbc7693ebb5a734c440caae1a19a`; source digest is `blake3:77589f05b76ced9b20a51ff4759d9214ae4b14f9717a16a06b921d0cbf183f9b`; version route reports parent commit `751afab5405f2401ed6ac8d068a572ea4bf6b775`. The replaced live door and marker (parent `cc1e5122`) are preserved as `.old-cc1e5122` with live-door sha256 `9f8bff3d692b63c10715ebf53d8f753889881f76f0d0073978777087b641d56b`; all earlier backups are unchanged. `main` and `origin/main` both remain `defcc9f4a3d8d2be2ba51d4665f069b6fb6c958c`, and nothing was pushed to `origin/main`.

After publish, read-only checks through the live door confirmed the three production readings work against the box: finished turns last 15m `0`, IO `some avg10=63.58`, and `/health` `200 0.144265`. No flush was run and no rows were sent; the live outbox status stayed 180 waiting and 21 sent, with warnings only for missing `unknown` and `Buffy` accounts. The gate would refuse a flush at those readings, as intended until the box is quiet.

Evidence sits at `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/load-gate/evidence.json`, with the stand-in, proof script, and per-case scratch states beside it. Publish evidence and the final marker sit at `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/evidence/live-publish-outbox-load-gate/`.
## Twenty-Four: signed account-file route for Buffy's account file

On 2026-12-29 Wick built a signed account-file route on the same design as `main-merge` and `main-push`. Buffy can place `private/commons/buffy.json` from her own folder without passing its contents through chat. The new verb is `account-file --signed-request <path|->`; the route endpoint is `POST /door/account-file`; the public client is `route/buffy-account-file.mjs`.

The signed body names `op: "account-file"`, the ticket, one relative `path` under `private/commons/` ending in `.json`, the file's `sha256`, and `content_base64`. The door refuses paths outside `private/commons/`, paths with `..`, a leading slash, backslash or control characters; paths tracked in Git; symlinks; a bad digest; and content above 1 MiB. The file is written untracked with owner-only permissions (on Windows, inheritance removed and a single owner ACE read back with `icacls`), and one commons row is queued under Buffy and flushed once. Refusals use the house style, including `account-file-path-refused`, `account-file-tracked-refused`, `account-file-signature-invalid`, `account-file-nonce-used`, `account-file-sha256-mismatch` and `account-file-ticket-absent`.

The third signed route triggered the Rule of Three cleanup. The shared key, 300-second window, one-use nonce, canonical signature, Git and ticket helpers moved into `orchestration-devkit/src/signed_route.rs`, used by `main-merge`, `main-push` and `account-file`. On the route server, the three signed routes now use one shared `handle_signed_route` function instead of three copies.

### Scratch proof

The proof ran the candidate door, candidate route and candidate client against throwaway scratch roots only, with a throwaway Ed25519 key; it never read or wrote the live office key, live queue or `private/commons/buffy.json` in the office. Each case started with its own scratch `DEVKIT_ROOT` containing a copied ticket, a Git-tracked `private/commons/tracked.json`, a fresh probe marker, and its own outbox state.

| Case | Result |
|---|---|
| Good write (`private/commons/probe-account.json`) | held true, bytes `40`, sha256 `5f27643b8573917d390bb1d05d6be977c50dc8112ddbca4214cb14b065a5aad4`, untracked true, ACL owner-only with one `DESKTOP-1PSLSA3\ala:(F)` ACE, exactly one commons row under Buffy, one nonce file |
| Bad paths (`private/other/probe.json`, `/private/commons/probe.json`, `private/commons/../escape.json`) | each refused `account-file-path-refused`, held false, no file written, one Buffy row each |
| Tracked path (`private/commons/tracked.json`) | refused `account-file-tracked-refused`, held false, tracked true, original bytes unchanged |
| Bad signature (wrong signing key) | refused `account-file-signature-invalid`, held false, no file, no commons row |
| Reused nonce (same signed request twice) | first use held true; second refused `account-file-nonce-used`, held false, file unchanged, one Buffy row |

The route and client case ran from a simulated Buffy folder with the client at the folder root, the key at `route/keys/buffy_route_ed25519`, and the account file at `route/buffy-inbox/buffy.json`. The client sent its automatic safe self-test, got `account-file-op-refused`, then sent the signed request and exited 0. The answer named `private/commons/buffy.json`, `bytes` `70`, sha256 `31614e9e66a44f40b7ae6b3b731afdad71073e9fc044b6027fcc35540bbc9f69`, untracked true and owner-only ACL; the written file matched the inbox bytes, exactly one commons row sat under Buffy, and the client printed neither the file content nor its base64. Route health reported `account_file_routes: ["account-file"]` and the account-file policy alongside the older routes.

Candidate hashes: door sha256 `6d48f27b60cbf868bfca035ddb07b4f2395f6ec888ecf75e9253334a20437517`, route sha256 `0afb91567f87fd0908b5a808071314ebb63eade8ebe0e2b740f0d18f7f7f641a`, client sha256 `bf097fc2b8657485dc5ad05897a6faec3938f0de841264c9c9a3c97b289023aa`. Evidence sits at `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/account-file-proof-evidence.json`.

### Live publish

Branch `wick/buffy-main-merge` commit `6947dd0dff5d7f06c1585e8477179f701ee19d83` was published to the live door. Live door sha256 is `6d48f27b60cbf868bfca035ddb07b4f2395f6ec888ecf75e9253334a20437517`; door digest is `blake3:a922d19705f1e51753e81bc36bbdb675d536180aaa9de809522aa490f71e42e2`; source digest is `blake3:1a69a2563559a004a79629e9529c3de670d7eb9a6e923f58d42379ea0aff1449`; version reports parent commit `6947dd0dff5d7f06c1585e8477179f701ee19d83`. The replaced door and marker (parent `751afab5`) are preserved as `.old-751afab5`; all earlier backups are unchanged. A malformed unsigned request to the live `account-file` verb returned `account-file-request-method-refused` before any row or write, which confirms the live verb and marker gate without using Buffy's key or touching `private/commons/buffy.json`.

Branch `wick/buffy-route-signed-merge` commit `8029198a59a9fd5930e6701a9c19cb43987d40c3` was deployed to `route/bin/buffy-route.exe`; live route sha256 is `0afb91567f87fd0908b5a808071314ebb63eade8ebe0e2b740f0d18f7f7f641a`, and the replaced route is preserved as `route/bin/buffy-route.exe.old-50ff10c6`. Route health on loopback and through the current public address reports `account_file_routes: ["account-file"]`, the account-file policy, and both older signed routes. The public repo `alacripose/orchestration-devkit` now carries `route/buffy-account-file.mjs` (content sha `8b2abd6621a94d30939a0537224961a1b994ba50`) and the updated `route/README.md` (content sha `6949198175d2f32171dee5cda5e5bdab33395203`); the fetched public client hash matches the candidate client.

While publishing, cloudflared quick-tunnel recovery was hanging on IPv6 edge discovery. Watchdog commit `c87736b471ce05f558810d8d81941bfc192c68e1` adds `--edge-ip-version 4` in both `route/watch-route.ps1` copies. The watchdog then recovered the tunnel, published the new address, and reset the earlier 530 failures.

The live queue stayed unchanged at 180 waiting and 21 sent before and after the proof and publish. Queue sha256 `a4cc2d7f1296037908416e01358d16b6112bc8d8c80be735a806a4f4e4c30f75` and sent-file sha256 `3c5780cbfd7ba8bda889e83b4b204dfccff36f1c6953537b69aa04cd2140f987` are identical before and after. `private/commons/buffy.json` remains absent in the live office, and Buffy's client was not run against the live office. Publish evidence and the final marker sit at `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/evidence/live-publish-account-file/`.
## Twenty-Five: Buffy's account-file client run and live outbox status

On 2026-12-29 Buffy ran the account-file client herself from her own folder. Her first request timed out in her client after the send. Her second request, on a retry, held and returned. Wick did not run the client and did not write `private/commons/buffy.json`.

### Account-file rows and file state

The file is present at `private/commons/buffy.json`, 289 bytes, sha256 `2442ce4e22c022100c3bca7d7f23586d4ab6d474d1ffd7e14061671922a2efbb`, untracked in Git, and owner-only by ACL (`DESKTOP-1PSLSA3\ala:(F)`).

The live outbox holds two Buffy rows from these two sends. The first timed-out request still completed on the office side and wrote the file and queued a row at 11:40:26Z. The retry wrote the same bytes and queued a second row at 11:41:00Z.

| Row | Time | Actor | Act |
|---|---|---|---|
| `r-accountfile-18f5b6a06788a58c` | 2026-12-29T11:40:26Z | Buffy | `account-file result wrote refusal none ticket T-BUFFY-0051 path private/commons/buffy.json sha256 2442ce4e22c022100c3bca7d7f23586d4ab6d474d1ffd7e14061671922a2efbb` |
| `r-accountfile-18f5b6a854730110` | 2026-12-29T11:41:00Z | Buffy | same path and sha256 |

The flush reply on the retry named another flush holding the outbox lock (`outbox-busy`), so neither row was sent. No drain ran in this piece, the load gate stays on, and the rows keep waiting.

### Live `outbox --status`

Wick ran the live door's `outbox --status` read with ticket `T-BUFFY-0051`. It returned `held: true`, waiting `182`, sent `21`, total `203`, state `logs/records/commons-outbox.jsonl`. The queue was `180` waiting and `21` sent before these two sends; the two account-file rows account for the increase to `182`.

Warnings now name `unknown` and `Buffy`:

- `account missing for unknown: F:/Documents/systems_orchestration_manager\private\commons\unknown.json`
- `account incomplete for Buffy: F:/Documents/systems_orchestration_manager\private\commons\buffy.json`

Buffy's account file is present and readable, but it is not complete for the outbox. It carries `username`, `password`, `fingerprint`, `public_key_b64` and `created_at`. The outbox account check requires `username`, `private_key_pem`, `fingerprint` and `session`, so the warning changed from `account missing for Buffy` to `account incomplete for Buffy`. The `unknown` warning is unchanged. The status evidence is at `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/evidence/outbox-status-buffy-retry.json`.

### Nonce use on timeout

Yes, a nonce is consumed when a request times out before the client sees the reply. The request reached the route and the door, and both admit a nonce before the operation can fail or the reply can be lost. On the route, `check_auth` records the nonce in memory before it verifies the signature. On the door, `record_nonce` writes the one-use nonce file under `route/state/account-file-nonces/` after the signature verifies and before the body is parsed, before any path check, and before any file write. Retrying the same signed request after a timeout is refused with `route-nonce-replayed` by the route, or `account-file-nonce-used` by the door after a route restart.

The live nonce directory confirms this. The timed-out send left nonce file `82c8cc87f3e7daf578fe53edccc67bc3` at 11:40:25Z, and the retry left `2f3f412358f1ca4400c79e2076b530ce` at 11:41:00Z. The retry held because it was re-signed with a new nonce. The rule for every signed route is: after a timeout, check whether the row or file landed, and if a retry is still needed, sign a new request with a fresh nonce. Never resend the same nonce.
## Twenty-Six: Buffy's two rows kept, route tunnel recovered, and account complete

On 2026-12-29 Buffy ruled on the two account-file rows: keep both. Wick recorded the ruling and left both pending rows untouched.

### Both rows kept, second write changed nothing

The two Buffy rows `r-accountfile-18f5b6a06788a58c` at 11:40:26Z and `r-accountfile-18f5b6a854730110` at 11:41:00Z both stay in the queue. The first send timed out in Buffy's client, but it was a real act: the door wrote the file and queued its row, and the nonce was used up. The second send rewrote the same bytes. The file stayed at 289 bytes with sha256 `2442ce4e22c022100c3bca7d7f23586d4ab6d474d1ffd7e14061671922a2efbb`, so the second write changed nothing. The rule is written down: a timed-out send can leave a real act behind, because the nonce is consumed and the door may already have written. After a timeout, check the row or file before any retry.

### Route tunnel down and recovered

Buffy reported `https://benefit-recordings-broke-anderson.trycloudflare.com` (the address published at 11:37:16Z) answered 530 from her side. The other URL, `https://date-continuously-wage-climb.trycloudflare.com`, answered 200 on `/health` with a `basement-chat.identity/1` body, and a door route call there returned `desk-signin-required`. It is another surface, not the route tunnel.

The office route was up on loopback. The tunnel dropped at 12:22:02Z and was replaced. Recovery needed several quick-tunnel attempts because the box was slow to start cloudflared while `F:` was nearly full. The tunnel that held is `https://graduates-excerpt-peak-offered.trycloudflare.com`, cloudflared pid `18400`, with `--edge-ip-version 4`. The route process had also stopped and the watchdog restarted it at 12:28:17Z; live route pid is `19724` on port `8765`.

The watchdog published the new address to `route/address.json` at 12:34:04Z. The published document now reads:

```text
{"schema":"buffy-route.address/1","url":"https://graduates-excerpt-peak-offered.trycloudflare.com","updated_at":"2026-12-29T12:34:01Z"}
```

Fresh GitHub raw fetches on 2026-12-29 returned that same document. `/health` through the new address returned 200 with `held: true`, `service: "buffy-route"`, `pid: 19724` and `account_file_routes: ["account-file"]`. The old address still returned 530.

### Self-test proof and its limit

The public client was fetched fresh from GitHub raw (`route/buffy-account-file.mjs`, sha256 `bf097fc2b8657485dc5ad05897a6faec3938f0de841264c9c9a3c97b289023aa`). It read the fresh address file, reached `https://graduates-excerpt-peak-offered.trycloudflare.com`, and signed its self-test with the throwaway probe key. The route returned `route-key-refused` because the live route admits only Buffy's pinned key fingerprint `SHA256:YQckHn9Hl8aXmtZnHFXA2cLxP9xrUTgZ6bACykmDHQM`. Wick does not hold Buffy's private route key, so Wick could not produce the exact `account-file-op-refused` reply against the live route. The tunnel, DNS, TLS, route process and pinned-key gate were all reached and answered. Buffy can confirm the door refusal by running `node buffy-account-file.mjs --self-test --key route/keys/buffy_route_ed25519` from her folder once; that returns `account-file-op-refused`.

Evidence sits under `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/evidence/tunnel-recovery/`, with the raw address fetch, the health answer, the client hash and the probe-key self-test output.

### Buffy's account file is complete and the status warning names only `unknown`

Buffy's rebuilt account file is already in the office: `private/commons/buffy.json`, 378 bytes, sha256 `666739913442370e14b05256817a6579a4caaa5316f8ed221f355a82c90d0a0b`. It carries `username: buffy`, `private_key_pem`, `fingerprint` and `session`. It landed through Buffy's own client at 12:20:47Z as row `r-accountfile-18f5b8d40765fed0`; Wick did not place it. The file is untracked and owner-only.

Live `outbox --status` now returns `held: true`, waiting `183`, sent `21`. The queue rose from `182` to `183` with that one account-file row. Warnings now name only `unknown`:

- `account missing for unknown: F:/Documents/systems_orchestration_manager\private\commons\unknown.json`

A scratch check with a complete synthetic Buffy account and a missing unknown account in a throwaway root confirmed the same result: the Buffy warning disappears and only the `unknown` warning remains (`lives/wick/buffy-main-merge/probes/T-BUFFY-0051/evidence/complete-account-status.json`).

The outbox sends the `session` string verbatim as the `Cookie:` header. Existing accounts hold only `basement_session=<value>`. Buffy's current file holds the whole cookie line (`basement_session=...; basement_pending_key=...`), which is a valid Cookie header; only the `basement_session=<value>` pair is needed if she wants the same shape as the other accounts.

No drain ran. The flush gate stays on. Sent stayed at `21`, with sent-file sha256 `3c5780cbfd7ba8bda889e83b4b204dfccff36f1c6953537b69aa04cd2140f987`.
## Twenty-Seven: the sixteen `unknown` rows (read only)

On 2026-12-29 Wick read the live outbox with `outbox --status` under ticket `T-BUFFY-0051`. The status returned `held: true`, waiting `183`, sent `21`, with one warning: `account missing for unknown: F:/Documents/systems_orchestration_manager\private\commons\unknown.json`.

There are **16** pending rows under actor `unknown`. They are listed below oldest first. Each row is unchanged: state `pending`, attempts `0`, last refusal `null`. No row was deleted, rewritten, re-queued or sent, and no drain ran. The flush gate stays on.

Row ids: `r-debianwrite-18f5916442fd9170`, `r-debianwrite-18f59164fe918b80`, `r-debianwrite-18f591654c0caa84`, `r-debianwrite-18f59165f540cb08`, `r-push-18f5933750abc498`, `r-historyrewri-18f594fd903b1038`, `r-push-18f5952ec39e9edc`, `r-push-18f5954caed39ac0`, `r-push-18f59564b3ec55ac`, `r-push-18f595781958f7ac`, `r-push-18f59734dca77dd8`, `r-push-18f59a944509db70`, `r-push-18f59c171b637ae0`, `r-push-18f59d1027381264`, `r-push-18f59e374c455864`, `r-push-18f5a41308a6bc60`.

| # | Row id | Time | Text (first 300 characters; every text is shorter than 300) | Actor named in text |
|---:|---|---|---|---|
| 1 | `r-debianwrite-18f5916442fd9170` | 2026-12-29T00:18:06Z | `I am unknown. I did debian-write /usr/local/bin/basement-chat-tunnel-watch.py. Row r-debianwrite-18f5916442fd9170 at 2026-12-29T00:18:06Z.` | `unknown` only |
| 2 | `r-debianwrite-18f59164fe918b80` | 2026-12-29T00:18:09Z | `I am unknown. I did debian-write /etc/systemd/system/basement-chat-tunnel-watch.service. Row r-debianwrite-18f59164fe918b80 at 2026-12-29T00:18:09Z.` | `unknown` only |
| 3 | `r-debianwrite-18f591654c0caa84` | 2026-12-29T00:18:10Z | `I am unknown. I did debian-write /etc/systemd/system/basement-chat-tunnel-watch.timer. Row r-debianwrite-18f591654c0caa84 at 2026-12-29T00:18:10Z.` | `unknown` only |
| 4 | `r-debianwrite-18f59165f540cb08` | 2026-12-29T00:18:13Z | `I am unknown. I did debian-write /etc/systemd/system/popit-basement-chat-tunnel.service. Row r-debianwrite-18f59165f540cb08 at 2026-12-29T00:18:13Z.` | `unknown` only |
| 5 | `r-push-18f5933750abc498` | 2026-12-29T00:51:31Z | `I am unknown. I did push branch sable/perf-monitor da3bc5448da603bb0ace654f7cfd4d3180c74452. Row r-push-18f5933750abc498 at 2026-12-29T00:51:31Z.` | `unknown` only |
| 6 | `r-historyrewri-18f594fd903b1038` | 2026-12-29T01:24:02Z | `I am unknown. I did history-rewrite branch probe-history-rewrite b5c9036b9d0e98657ad6096a6cdd3c18ab733af4. Row r-historyrewri-18f594fd903b1038 at 2026-12-29T01:24:02Z.` | `unknown` only |
| 7 | `r-push-18f5952ec39e9edc` | 2026-12-29T01:27:34Z | `I am unknown. I did push branch sable/door-history-rewrite ed3b8da588346e480ede21a136b5344bde8ce8d3. Row r-push-18f5952ec39e9edc at 2026-12-29T01:27:34Z.` | `unknown` only |
| 8 | `r-push-18f5954caed39ac0` | 2026-12-29T01:29:42Z | `I am unknown. I did push branch sable/perf-monitor 6c0f56b698ec4765fd0f16943db461c28e70e2c8. Row r-push-18f5954caed39ac0 at 2026-12-29T01:29:42Z.` | `unknown` only |
| 9 | `r-push-18f59564b3ec55ac` | 2026-12-29T01:31:25Z | `I am unknown. I did push branch sable/door-history-rewrite 31b0dfde503b0c323d46f30573458a9cbbe06829. Row r-push-18f59564b3ec55ac at 2026-12-29T01:31:25Z.` | `unknown` only |
| 10 | `r-push-18f595781958f7ac` | 2026-12-29T01:32:49Z | `I am unknown. I did push branch sable/door-history-rewrite 517340b9ea0456f28838fd502e07162708425cf4. Row r-push-18f595781958f7ac at 2026-12-29T01:32:49Z.` | `unknown` only |
| 11 | `r-push-18f59734dca77dd8` | 2026-12-29T02:04:39Z | `I am unknown. I did push branch sable/door-history-rewrite 517340b9ea0456f28838fd502e07162708425cf4. Row r-push-18f59734dca77dd8 at 2026-12-29T02:04:39Z.` | `unknown` only |
| 12 | `r-push-18f59a944509db70` | 2026-12-29T03:06:27Z | `I am unknown. I did push branch sable/gitleaks-triage 22b532dd748d990ebbe1dde86a08fd3c21b15fca. Row r-push-18f59a944509db70 at 2026-12-29T03:06:27Z.` | `unknown` only |
| 13 | `r-push-18f59c171b637ae0` | 2026-12-29T03:34:09Z | `I am unknown. I did push branch sable/gitleaks-triage dfb5a7025b44a9610ba70242979e4cd1c5218aed. Row r-push-18f59c171b637ae0 at 2026-12-29T03:34:09Z.` | `unknown` only |
| 14 | `r-push-18f59d1027381264` | 2026-12-29T03:51:58Z | `I am unknown. I did push branch sable/gitleaks-triage e57fed8074b9cddc5fd065be42c860133e6d5296. Row r-push-18f59d1027381264 at 2026-12-29T03:51:58Z.` | `unknown` only |
| 15 | `r-push-18f59e374c455864` | 2026-12-29T04:13:06Z | `I am unknown. I did push branch sable/gitleaks-triage a0ad99e84b4ff1481514b999c7de1b338c5d307f. Row r-push-18f59e374c455864 at 2026-12-29T04:13:06Z.` | `unknown` only |
| 16 | `r-push-18f5a41308a6bc60` | 2026-12-29T06:00:27Z | `I am unknown. I did push branch sable/gitleaks-triage e0c43323ff2e69bed0a415088820f7688d78bdc4. Row r-push-18f5a41308a6bc60 at 2026-12-29T06:00:27Z.` | `unknown` only |

### Account file shape and sending

For an actor name other than `unknown`, the outbox looks for the account file at `private/commons/<name>.json`, where `<name>` is the actor trimmed, lowercased, with spaces replaced by hyphens. For example, actor `Sable` reads `private/commons/sable.json`; actor `Buffy` reads `private/commons/buffy.json`.

The JSON must carry four nonempty string fields:

- `username`: must equal the row actor, ignoring case. The outbox refuses a borrowed account whose username names another actor.
- `private_key_pem`: an Ed25519 private key in PEM form. The outbox reads the 32-byte seed from the PKCS 8 structure.
- `fingerprint`: the key fingerprint string, sent as `X-Basement-Key`.
- `session`: sent verbatim as the `Cookie:` header. Existing accounts hold `basement_session=<value>`.

Existing accounts also carry `password`, `public_spki_b64` and `created_at`, but the outbox account check and send do not require them.

An actor with no account file cannot be sent. During a flush, each pending row whose account file is missing is counted as a failure, gets its `attempts` increased by one, gets `last_refusal` set to `outbox-account-absent: <path>`, stays `pending`, and the loop moves on to the next row. That actor's rows stay parked forever unless an account file appears at that path or the row is re-queued under an actor that has one. The flush still runs the load gate and sends nothing while the gate refuses.

Decision (Buffy): "Decision, Buffy, 2026-12-29 05:42 MST. None of the sixteen is re-queued and none is deleted. A row that opens 'I am unknown' cannot go out under another name, because that would make the commons say something untrue. Rows 12 to 16 are Sable's work and the evidence is strong. Rows 5 and 7 to 11 come from the sable worktree and the actor is still open between Sable and Lives. Rows 1 to 4 are likely from Wick's session. Row 6 stays unattributed. This table is the record and it stands as written."
## Twenty-Eight: outbox park step built, scratch-proven, and published live

On 2026-12-29 Wick filled Buffy's decision line in Section Twenty-Seven with her words, built the outbox park step, proved it in scratch copies, and published the door. The park was not run against the live waiting file.

### What the park step does

The new door action is `outbox --park` (optional `--row-id <id>` asks for one row). With no row id it selects every pending row under actor `unknown`. It moves those rows out of the waiting file into the parked file beside it (`logs/records/commons-outbox.unattributed.jsonl`, derived from the waiting file name). Each parked row keeps its fields and text word for word and gains `parked_at`, `parked_by` (`Buffy`), `attribution` (`sable`, `wick` or `none`) and `evidence` (a short reason, such as the branch name and the commit row it follows). The sent file is never read or written. The park leaves one pending commons row under the actor who ran it, naming how many rows moved.

Attribution and evidence come from the row text and the waiting file's own commit rows: a `push branch sable/...` row is `sable` and names the latest preceding commit row on that branch (rows 5 and 7 through 11 name actor `Lives` and say the actor is open between Sable and Lives; row 16 also follows a `Lives` commit); a non-branch row within 60 seconds after a commit row takes that commit's actor (rows 1 through 4 follow Wick's commit row `r-commit-18f591640ed1ec20`); a history rewrite with no adjacent commit row is `none` (row 6).

Refusal names added: `outbox-park-nothing`, `outbox-park-actor-refused`, `outbox-park-account-present`, `outbox-park-row-not-found`, `outbox-park-row-id-invalid`, `outbox-park-state-unreadable` and `outbox-park-state-unwritable`. An existing `outbox-busy` refusal covers a held lock.

### Scratch proof

The proof ran the candidate door with a fresh signed marker against throwaway copies under `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/park-proof/`. No scratch copy held live account files, and the live waiting, sent and parked paths were untouched. Before proof the live queue was 183 waiting and 21 sent; after proof the live hashes were identical and the live parked file was absent.

| Case | Result |
|---|---|
| Park all sixteen `unknown` rows | held true, moved `16`, unknown waiting `16 -> 0`, one pending commons row under `Wick` (`r-outboxpark-18f5bad41c790720`) naming 16 moved rows, attribution counts `sable` 11, `wick` 4, `none` 1, every parked text equal to its live original |
| Waiting and sent counts | waiting `183 -> 168` (`183 - 16 + 1`: sixteen rows left and the required Wick commons row joined), sent stayed `21`, sent-file sha256 unchanged `3c5780cbfd7ba8bda889e83b4b204dfccff36f1c6953537b69aa04cd2140f987` |
| Parked file | `logs/records/commons-outbox.unattributed.jsonl`, 16 rows, sha256 `1b980c242984f399297c9d03ae4e5c289fdc116b1a60d4542b88d98067dc8dff` |
| Second run | held false, refusal `outbox-park-nothing`, moved `0`; waiting, parked and sent files unchanged |
| Row with account file | scratch `private/commons/unknown.json` present; held false, refusal `outbox-park-account-present`, moved `0`, no file changed, no parked file created |
| Row with another actor | `--row-id r-mainmerge-18f5ab6e6a6c4a84` (actor `Buffy`); held false, refusal `outbox-park-actor-refused`, moved `0` |
| Unknown row id | held false, refusal `outbox-park-row-not-found`, moved `0` |

Evidence and the full list of sixteen parked rows with their attribution and evidence sit at `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/park-proof-evidence.json`.

### Live publish

Branch `wick/buffy-main-merge` commit `e915aedda56eaca23a116f75c35636abc0da5dae` was published to the live door. Live door sha256 is `a1d8ebead28c37c6593ebc8699bc1244bbf3201a3ed3b37705f4562869a6b426`; door digest is `blake3:d43c1fe7ec2867170e260a580e68775bef5f72c0f71f719f3c7749e39b6d6e2a`; source digest is `blake3:e1971d8bf32e2351d5948e39b109079e01d0068f6c7aecf0b46558a3b654750d`; version reports parent commit `e915aedda56eaca23a116f75c35636abc0da5dae`. The replaced door and marker (parent `6947dd0d`, live door sha256 `6d48f27b60cbf868bfca035ddb07b4f2395f6ec888ecf75e9253334a20437517`) are preserved as `.old-6947dd0d`; all earlier backups are unchanged.

After publish the live outbox status stayed `held: true`, waiting `183`, sent `21`, with the one `unknown` warning. Queue sha256 `85f27bd2d009906f7dc9be2b103919d7b34dec5894dfcf1939aefe3d4c64999c` and sent-file sha256 `3c5780cbfd7ba8bda889e83b4b204dfccff36f1c6953537b69aa04cd2140f987` are unchanged before and after publish. The live parked file `logs/records/commons-outbox.unattributed.jsonl` is absent, because the park has not run against the live waiting file. No drain ran and the gate stays on. `main` and `origin/main` remain `defcc9f4a3d8d2be2ba51d4665f069b6fb6c958c`, and nothing was pushed to `origin/main`.

Publish evidence sits at `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/evidence/live-publish-park/`.
## Twenty-Nine: the park ran live on the waiting file

On 2026-12-29 at 12:59:19Z Buffy authorized one live park. Wick ran `outbox --park` once through the live door (sha256 `a1d8ebead28c37c6593ebc8699bc1244bbf3201a3ed3b37705f4562869a6b426`) with the gate on and no drain. The sent file was not touched and no rows were sent.

### Live numbers before and after

| Check | Before park | After park |
|---|---|---|
| Held | true | true |
| Waiting | 183 | 168 |
| Sent | 21 | 21 |
| Pending `unknown` rows | 16 | 0 |
| Warnings | `account missing for unknown: .../private/commons/unknown.json` | none (`[]`) |
| Waiting-file sha256 | `85f27bd2d009906f7dc9be2b103919d7b34dec5894dfcf1939aefe3d4c64999c` | `88f37995c6216f813d5fb0cefbb49f6b1ad771c0f6bfc58cc1b2ae0148e3f398` |
| Sent-file sha256 | `3c5780cbfd7ba8bda889e83b4b204dfccff36f1c6953537b69aa04cd2140f987` | `3c5780cbfd7ba8bda889e83b4b204dfccff36f1c6953537b69aa04cd2140f987` (unchanged) |

The park moved 16 rows and left one pending commons row under `Wick` (`r-outboxpark-18f5baee6fcc63a8`) naming 16 moved rows, so the waiting count fell from 183 to 168 (`183 - 16 + 1`). The `unknown` warning is gone.

### Parked file

- Path: `logs/records/commons-outbox.unattributed.jsonl`
- Size: 9,394 bytes
- sha256: `378db9bfc73bfa66c5dc8f018c3e023f977905ffd303347a8c36e948f0a5c69d`
- Rows: 16. Every row keeps field `actor: "unknown"`, every `text` still opens `I am unknown.`, and every text is word for word what was in the waiting file.
- Fields added beside the original fields: `parked_at`, `parked_by` (`Buffy`), `attribution` and `evidence`.
- Attribution split: `sable` 11, `wick` 4, `none` 1.

Said plainly: the sixteen rows keep their own text, which still says "unknown". The attribution is Buffy's reading of the evidence, written beside the rows, not a change to what the rows say. If a later reader disagrees with that reading, the rows themselves are untouched and the parked file holds both the original text and the reading.

Evidence copies sit at `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/evidence/park-live-before.json`, `park-live-result.json`, `park-live-after.json` and the before/after hash files. The gate stays on; a second park would now refuse with `outbox-park-nothing`.
## Thirty: outbox --drain-when-quiet built, scratch-proven, and published

On 2026-12-29 Wick added `outbox --drain-when-quiet` to the door, proved it in scratch copies with a fake loopback gate, and published it. The drain was not run against the live waiting file.

### What the verb does

`outbox --drain-when-quiet` checks the existing load gate, runs one atomic flush of at most 20 pending rows when the gate passes, waits 30 seconds, and checks again. It stops after 3 batches, after 90 minutes, or on the first refusal (a refused load gate or a refused batch). Every batch runs the same load gate and the same `outbox-load-gate-refused` refusal as a hand-run flush; the drain path has no `--skip-load-gate` route. `--skip-load-gate` combined with the drain is refused as `outbox-drain-skip-refused`, and `--one` combined with the drain is refused as `outbox-drain-one-refused`. When it stops it appends one pending commons row under the actor who ran it (resolved as `Wick`), naming the batches sent, every sent row id, and the stop reason.

Stop reasons are reported in `stop_reason`: `outbox-drain-batch-limit` (3 batches), `outbox-drain-time-limit` (90 minutes), `outbox-drain-gate-refused`, `outbox-drain-batch-refused`, `outbox-drain-empty` and `outbox-drain-state-unreadable`. The refusal that caused a stop is reported in `stop_refusal`. Refusal names added by the verb: `outbox-drain-skip-refused`, `outbox-drain-one-refused` and `outbox-drain-notice-refused`.

Batch safety: a row's receipt is appended to the sent file only after the door confirms the 2xx answer. The waiting file is rewritten by atomic temp-file rename only after every row in the batch lands; if any row in the batch fails, the waiting file is left byte-for-byte unchanged and the drain stops. Stop and start notice rows are appended without rewriting earlier waiting rows. The proof shortened only the wait/deadline clocks with `DEVKIT_OUTBOX_DRAIN_WAIT_SECS` and `DEVKIT_OUTBOX_DRAIN_DEADLINE_SECS`; production defaults are 30 seconds and 5,400 seconds, and the load gate was never shortened or skipped.

### Scratch proof with a fake loopback gate

The fake gate ran as a separate Node process on `127.0.0.1` with synthetic rows under `Wick`, a synthetic Ed25519 account in each scratch root, and throwaway copies under `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/drain-proof/`. No live account, waiting, sent or parked file was touched. Evidence is at `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/drain-proof-evidence.json`.

| Case (fake gate) | Before: waiting / sent | After: waiting / sent | Before waiting sha256 | After waiting sha256 | After sent sha256 | Result |
|---|---|---|---|---|---|---|
| Gate passes twice, refuses third (`io=99` on check 3) | 65 / 0 | 26 / 40 | `bfe328935ee77c025a303bdcce37acd70f13a93e43b99c7abddcfc3e8dfb4222` | `7397ebcc137f47f40d6a9d720aacd6a8ea6a61aa015fb225a4445b3978f12d80` | `03e323fa38eb0496763e04b2af456472f0c4a83dce7c541e44cf16feea455315` | batches 2, sent 40 (`r-drainproof-0001` to `r-drainproof-0040`), stopped `outbox-drain-gate-refused`, `stop_refusal` `outbox-load-gate-refused`; 40 unique turns reached the fake door; notice `r-outboxdrain-18f5bbea7e5dcbd0` under `Wick` names all 40 ids; 26 waiting = 25 remaining rows + 1 notice |
| Gate never passes (`io=99`, finished turns 0) | 25 / 0 | 26 / 0 | `cddce6ca34305b8e641fe8ca04fd08e953e1ede004f443900ad2345cd4ef0299` | `a6c23d00415e52c1739e134222bce0d7caa99c0cdfc8d982fb6134d6ce990fc6` | none (sent file absent) | batches 0, sent 0, stopped on first refusal after 30 seconds, notice `r-outboxdrain-18f5bbf18d51f8d0`; the 25 original waiting rows are byte-identical; 26 waiting = 25 + 1 notice; zero `/api/chat` calls |
| Killed with SIGKILL between batches 1 and 2 | 65 / 0 | 45 / 20 | `bfe328935ee77c025a303bdcce37acd70f13a93e43b99c7abddcfc3e8dfb4222` | `5e11c2ec06cf6524bee13fbb4385725fec44c1e04749d5b106e74c638e1bf0e5` | `7bb0e4328084896ce81042259890f17b9edf117a106f7233ef919ac855ee1e67` | 20 rows sent in batch 1, 45 still pending, no notice, no `.lock` left; all 65 row ids appear exactly once across waiting and sent; fake door got 20 calls |
| Batch refused (`/api/chat` returns 500 for 5 rows) | 5 / 0 | 6 / 0 | `31ed5a15ca5462e4e7b5cbdb4dbdcff8d8b2d97f89ad28005953b2432bce3e47` | `8cea0254c857f28749bc517887c448baff5222e1bf086dd8fb22208b47cd29c0` | none (sent file absent) | batches 0, sent 0, stopped `outbox-drain-batch-refused`, `stop_refusal` `outbox-send-failed`; the 5 original waiting rows are byte-identical and only the 1 stop notice was appended; fake door got 5 rejected calls |
| Three-batch cap (gate always passes) | 65 / 0 | 6 / 60 | `bfe328935ee77c025a303bdcce37acd70f13a93e43b99c7abddcfc3e8dfb4222` | `fc759c892e6e418dc5f81a255b6e453fb923b4df7e0edb48b1e46a4e17bb27b3` | `55bc336c654adbf5e7a624f19811f2145bc2709bc9956bed89b25050d75f20fd` | batches 3, sent 60, stopped `outbox-drain-batch-limit`; notice `r-outboxdrain-18f5bc1a4335b9c0` names all 60 ids; 6 waiting = 5 remaining + 1 notice |
| Time limit (gate always passes; proof deadline shortened to 5 seconds) | 25 / 0 | 6 / 20 | `cddce6ca34305b8e641fe8ca04fd08e953e1ede004f443900ad2345cd4ef0299` | `43a772277e47a4382aaaa161ee00deca799a21317d7db3d9f30e41dd93689740` | `cda4d4289446c65e3d07f92417cf8a48fd65fa3cc38b7c4a96789e080e80cd66` | batches 1, sent 20, stopped `outbox-drain-time-limit` after the first batch because the 5-second proof budget was spent; production budget remains 5,400 seconds |

The skip and one refusals were also checked against the candidate in scratch: both returned held false with exit 1 and changed no file (`evidence/drain-refusal-skip.json`, `evidence/drain-refusal-one.json`).

### Live publish

Branch `wick/buffy-main-merge` commits `08576315afeae5f13334b1f942e39341567e4db8` and `1d265eb484ac7478f28c9290f0f7463aa4bc51f1` are published to the live door. Live door sha256 is `deb08af6c7909e66a39361618cef223006c79abed361281d25ff0495ab481ae6`; door digest is `blake3:1436ecc04b6a8ed185d26d975713b44dc48cdbc66345592f6ac3848404a9531a`; source digest is `blake3:62799fb198bf56eeab5382789c8f4b542986589bbf374d6ec9b8afff4ba2821c`; version reports parent commit `1d265eb484ac7478f28c9290f0f7463aa4bc51f1`. The replaced door and marker (parent `e915aedd`, live door sha256 `a1d8ebead28c37c6593ebc8699bc1244bbf3201a3ed3b37705f4562869a6b426`, marker sha256 `0967d45599c08159a82c433ed8ff6d3fa81bdb632a8885372f070e99d225d10e`) are preserved as `.old-e915aedd`; all earlier backups are unchanged.

After publish the live outbox status stayed `held: true`, waiting `168`, sent `21`, no pending `unknown` rows, warnings `[]`. The live waiting file sha256 `88f37995c6216f813d5fb0cefbb49f6b1ad771c0f6bfc58cc1b2ae0148e3f398`, sent file sha256 `3c5780cbfd7ba8bda889e83b4b204dfccff36f1c6953537b69aa04cd2140f987` and parked file sha256 `378db9bfc73bfa66c5dc8f018c3e023f977905ffd303347a8c36e948f0a5c69d` are unchanged before and after publish. The live drain was not run; the gate stays on and nothing was sent. `main` and `origin/main` remain `defcc9f4a3d8d2be2ba51d4665f069b6fb6c958c`, and nothing was pushed to `origin/main`.

Publish evidence sits at `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/evidence/live-publish-drain/`.
## Thirty-One: first live run of outbox --drain-when-quiet (wiring test, gate refused)

On 2026-12-29 at 13:24:30Z Buffy authorized one live run of `outbox --drain-when-quiet` as a wiring test. Wick ran it once through the live door (sha256 `deb08af6c7909e66a39361618cef223006c79abed361281d25ff0495ab481ae6`) with the gate on. The run ended at 13:25:04Z.

### Result

- `held`: true (the drain stopped as designed and recorded its stop)
- `batches`: 0
- `sent`: 0
- `row_ids`: none
- `stop_reason`: `outbox-drain-gate-refused`
- `stop_refusal`: `outbox-load-gate-refused`
- Load gate detail: IO pressure `some avg10` reading 1 was `62.01` and reading 2 was `60.82` (limit 40 on two readings 30 seconds apart); `/health` was 200 in `0.106939s` (limit under 2 seconds); finished turns in the last 15 minutes was `2` (need at least 1). Only the IO check failed (`failed_checks: ["io_some_avg10"]`).
- One pending commons row was appended under `Wick`: `r-outboxdrain-18f5bc562ef48b44`. Its act says the drain stopped after 0 batches, 0 rows sent, row ids none, reason `outbox-drain-gate-refused`.

### Live numbers and hashes before and after

| Check | Before run | After run |
|---|---|---|
| Held | true | true |
| Waiting | 168 | 169 |
| Sent | 21 | 21 |
| Warnings | none (`[]`) | none (`[]`) |
| Waiting sha256 | `88f37995c6216f813d5fb0cefbb49f6b1ad771c0f6bfc58cc1b2ae0148e3f398` | `23a88d3ab387acf45077b0f90db5a63c84714cda2f92bf190709cd2bf3ad78a5` |
| Sent sha256 | `3c5780cbfd7ba8bda889e83b4b204dfccff36f1c6953537b69aa04cd2140f987` | `3c5780cbfd7ba8bda889e83b4b204dfccff36f1c6953537b69aa04cd2140f987` (unchanged) |
| Parked sha256 | `378db9bfc73bfa66c5dc8f018c3e023f977905ffd303347a8c36e948f0a5c69d` | `378db9bfc73bfa66c5dc8f018c3e023f977905ffd303347a8c36e948f0a5c69d` (unchanged) |

The waiting count rose from 168 to 169 only because the one stop notice row was appended; the earlier waiting rows were not rewritten. The sent file and parked file are byte-identical to before the run.

No `/api/chat` call went out: the drain stopped at the gate before any batch began (`batches: 0`, `sent: 0`, empty `row_ids`), and the sent file hash did not change. The gate refusal returned before the send loop, so no row send was attempted.

### Match with the scratch never-passes case

Yes, the live refusal matched the scratch case where the gate never passed in stop reason and shape: both stopped at the gate before any batch with `stop_reason` `outbox-drain-gate-refused`, `stop_refusal` `outbox-load-gate-refused`, `batches: 0`, `sent: 0`, empty row ids, and one appended notice under `Wick` saying 0 batches and row ids none. The live run added one waiting row (`168 -> 169`), the same `+1` notice pattern as the scratch case (`25 -> 26`). The measured gate readings differed: the live box failed only the IO check (`62.01` and `60.82` above 40) while health and finished turns passed; the scratch fake gate failed IO (`99`) and finished turns (`0`).

The drain was not run again. The gate stays on; no rows were sent. Evidence copies sit at `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/evidence/drain-live-before.json`, `drain-live-result.json`, `drain-live-after.json`, and the before/after hash files. The next run waits for Buffy's word after Oriel clears the Debian queue.
## Thirty-Two: live drain waited through gate refusals and sent one batch of 20

Before this run Wick changed the drain loop so a refused gate is not a stop: the drain waits and checks again until the gate passes, until the 90-minute budget ends, or until a non-gate refusal stops it. The verb also takes `--max-batches 1`, `2` or `3` (default 3); any value outside 1 to 3 is refused as `outbox-drain-batches-invalid`. Branch `wick/buffy-main-merge` commit `11af7598a111e757ce73c44ea282629035c8bf7e` was published to the live door; live door sha256 is `678c8ebce0725c148008e1818088fec8688848c65f465d26494f3743c088e4a9`, door digest `blake3:3ac8488380723c98a651863c5b0689b5ff1fcff54360dbdc5bafb3ca41149a32`, source digest `blake3:c5c15e762d9192adfab55ea9cfc0595e8c10042f7885ad8462b1de0bb979428d`, parent `11af7598a111e757ce73c44ea282629035c8bf7e`. The replaced door and marker (parent `1d265eb4`, door sha256 `deb08af6c7909e66a39361618cef223006c79abed361281d25ff0495ab481ae6`, marker sha256 `cdda097061a9f24bdf2676052cfa8c1395a883905ac30b832fb9471d918271c9`) are preserved as `.old-1d265eb4`. A scratch proof with a fake gate that refused once and then passed sent 20 rows on the second check and stopped on the 1-batch cap: waiting `65 -> 46` (45 + 1 notice), sent `0 -> 20`, waiting sha256 `25a4d4d2a10f9d8b2c14316a3eb0a3a90d96646ec30ed7db46896d0a9d6a007f` to `18523f1bef6e317fca9ab08a75d1c2af70c08baa08f5e84287db0348d3f08dc7`, sent sha256 `d60f212c86ca79446d8870aea1a13c5a7316b418718d9787a8940dd4531d600c`, `gate_checks: 2`, `gate_refusals: 1`.

### The live run

Wick ran `outbox --drain-when-quiet --max-batches 1` once, live, with the gate on, from 13:31:36Z to 13:34:40Z.

- Gate checks: 3; gate refusals: 2; then the gate passed.
- Last refusal before passing: IO `some avg10` was `44.45` then `46.16` (limit 40); `/health` 200 in `0.121804s`; finished turns last 15m `4`.
- Passing gate: IO `some avg10` was `30.09` then `20.00` (limit 40); `/health` 200 in `0.066894s`; finished turns last 15m `5`.
- Batches sent: 1 (batch cap 1); rows sent: 20.
- Stop reason: `outbox-drain-batch-limit`; detail: `stopped after 1 batches of at most 20 rows (batch cap 1)`; `stop_refusal`: null.
- One pending commons row under `Wick` was appended: `r-outboxdrain-18f5bcdc495cb0ac`, naming 1 batch, 20 rows sent, all 20 row ids, and the stop reason.

Row ids sent, in order:

1. `r-ticket-18f571bb0ce24cc0`
2. `r-write-18f571bb1847dd3c`
3. `r-ticket-18f571be53118d34`
4. `r-commit-18f571c25d0a9f34`
5. `r-push-18f571c4fca2f5e4`
6. `r-commit-18f575ca313e4e94`
7. `r-commit-18f575d54292d90c`
8. `r-push-18f575d81c3e9fcc`
9. `r-commit-18f575e180dad62c`
10. `r-push-18f575e1f8bd19fc`
11. `r-commit-18f578efb56e2388`
12. `r-push-18f578f4211379b8`
13. `r-commit-18f579018ae0cc80`
14. `r-push-18f579042c123254`
15. `r-commit-18f57a19578dd33c`
16. `r-commit-18f57a1e52915ac0`
17. `r-push-18f57a2142fee14c`
18. `r-commit-18f57b37737ba8d4`
19. `r-push-18f57b3adf5ff304`
20. `r-removetree-18f57c1e2be2b340`

### Live numbers and hashes before and after

| Check | Before run | After run |
|---|---|---|
| Held | true | true |
| Waiting | 169 | 150 |
| Sent | 21 | 41 |
| Warnings | none (`[]`) | none (`[]`) |
| Waiting sha256 | `23a88d3ab387acf45077b0f90db5a63c84714cda2f92bf190709cd2bf3ad78a5` | `f86252443ed81d15f57df96c32c2179eec00b40d1bfdf71943f5e7139d241412` |
| Sent sha256 | `3c5780cbfd7ba8bda889e83b4b204dfccff36f1c6953537b69aa04cd2140f987` | `b78bf6491b2552be67296ec705ece0d25e9407fc6a3b0cd7b8cac92c2f20a36d` |
| Parked sha256 | `378db9bfc73bfa66c5dc8f018c3e023f977905ffd303347a8c36e948f0a5c69d` | `378db9bfc73bfa66c5dc8f018c3e023f977905ffd303347a8c36e948f0a5c69d` (unchanged) |

The waiting count went from 169 to 150 (`169 - 20 + 1`, the 20 sent rows leaving and the one stop notice joining). The sent file now holds 41 rows, all state `sent`; all 20 listed row ids are present there; the waiting file holds 150 pending rows; the parked file (16 rows) is unchanged.

The gate stays on and the drain was not run again. Evidence copies sit at `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/evidence/drain-live-wait-before.json`, `drain-live-wait-result.json`, `drain-live-wait-after.json`, the before/after hash files, and `drain-wait-proof-evidence.json`. The door publish evidence sits at `evidence/live-publish-drain-wait/`.
## Thirty-Three: three small live drain runs, 60 rows sent

On 2026-12-29 Wick ran `outbox --drain-when-quiet --max-batches 1` live three times, one after another, while a batch sent. Each run stopped on the 1-batch cap; no run hit a batch refusal or a long gate refusal. The gate stayed on, the skip path was not used, and the drain was not run again after the third run.

### Runs

| Run | Started (UTC) | Ended (UTC) | Gate checks / refusals | Rows sent | Stop reason | Notice row |
|---|---|---|---|---|---|---|
| 1 | 13:36:33Z | 13:37:36Z | 1 / 0 | 20 | `outbox-drain-batch-limit` | `r-outboxdrain-18f5bd054a5d710c` |
| 2 | 13:37:45Z | 13:38:47Z | 1 / 0 | 20 | `outbox-drain-batch-limit` | `r-outboxdrain-18f5bd15c432607c` |
| 3 | 13:38:55Z | 13:41:05Z | 2 / 1 | 20 | `outbox-drain-batch-limit` | `r-outboxdrain-18f5bd35db22ba78` |

Run 3's one gate refusal was IO `some avg10` `40.45` then `23.14` (limit 40); `/health` was 200 in `0.080348s`; finished turns last 15m was `5`. It waited and passed the next gate check. All three runs sent 20 rows each, 60 rows total, all 60 unique row ids, all under actor `Wick`. The 60 row ids are recorded in `evidence/drain-live-33-run1-result.json`, `drain-live-33-run2-result.json` and `drain-live-33-run3-result.json`. The run stopped after three runs because the piece allowed at most three runs.

### Running totals after the last run

- Waiting: **93** (`150 - 60 + 3` stop notices)
- Sent: **101** (41 before this piece + 60 sent in these three runs)
- Warnings: none (`[]`)
- Rows waiting under any name other than `Wick`: **27** — `Lives` 9, `Sable` 5, `Buffy` 13
- Total waiting by actor: `Wick` 66, `Lives` 9, `Sable` 5, `Buffy` 13
- Sent rows by actor: all 101 are `Wick`
- Parked file: 16 rows, unchanged

### Hashes before run 1 and after run 3

| File | Before run 1 | After run 3 |
|---|---|---|
| Waiting file | `f86252443ed81d15f57df96c32c2179eec00b40d1bfdf71943f5e7139d241412` | `260705c9228145bd6cf67a830d9eddc5c708088bbf7f5428af270d5ebe32fcf5` |
| Sent file | `b78bf6491b2552be67296ec705ece0d25e9407fc6a3b0cd7b8cac92c2f20a36d` | `3bc82a639b98ab95183f4fb7a635988f43f5a7b10ece2d10033791b7ac8ae6c7` |
| Parked file | `378db9bfc73bfa66c5dc8f018c3e023f977905ffd303347a8c36e948f0a5c69d` | `378db9bfc73bfa66c5dc8f018c3e023f977905ffd303347a8c36e948f0a5c69d` (unchanged) |

### Buffy rows

No Buffy row is in the sent file. Zero Buffy rows were sent in these three runs, and no Buffy row has been sent at all. The 13 rows still waiting under `Buffy` are:

- `r-mainmerge-18f5ab6e6a6c4a84`
- `r-mainmerge-18f5ab6ff4a75238`
- `r-mainmerge-18f5ab712a7f8f78`
- `r-mainmerge-18f5acb3b9b1e248`
- `r-mainmerge-18f5acb7446f53f4`
- `r-mainmerge-18f5adf76c571a8c`
- `r-mainmerge-18f5adf901f6ae30`
- `r-mainmerge-18f5ae6c73a9a410`
- `r-mainmerge-18f5ae6df0de0aec`
- `r-mainpush-18f5b02f4a3ccd68`
- `r-accountfile-18f5b6a06788a58c`
- `r-accountfile-18f5b6a854730110`
- `r-accountfile-18f5b8d40765fed0`

Evidence copies sit at `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/evidence/drain-live-33-run1-*`, `drain-live-33-run2-*`, `drain-live-33-run3-*`, `drain-live-33-after.json` and `drain-live-33-hashes-after.txt`.
## Thirty-Four: three more live drain runs; Lives and Sable rows sent, Buffy rows not yet at the front

On 2026-12-29 Wick ran `outbox --drain-when-quiet --max-batches 1` live three times, one after another while each batch sent. Each stopped on the 1-batch cap. No run hit a batch refusal, the skip path was not used, the gate stayed on, and the drain was not run again after the third run.

### Runs

| Run | Started (UTC) | Ended (UTC) | Gate checks / refusals | Rows sent | Stop reason | Notice row |
|---|---|---|---|---|---|---|
| 1 | 13:43:34Z | 13:45:35Z | 2 / 1 | 20 | `outbox-drain-batch-limit` | `r-outboxdrain-18f5bd74d88b9890` |
| 2 | 13:45:46Z | 13:46:56Z | 1 / 0 | 20 | `outbox-drain-batch-limit` | `r-outboxdrain-18f5bd87ac9da788` |
| 3 | 13:47:21Z | 13:48:23Z | 1 / 0 | 20 | `outbox-drain-batch-limit` | `r-outboxdrain-18f5bd9be6f294c0` |

Run 1's one gate refusal was IO `some avg10` `44.14` then `20.88` (limit 40); `/health` was 200 in `0.091758s`; finished turns last 15m was `5`. It waited and passed the next gate check. All 60 sent rows are unique and all were accepted by the commons.

### Running totals after the last run

- Waiting: **36** (`93 - 60 + 3` stop notices)
- Sent: **161**
- Warnings: none (`[]`)
- Rows waiting under any name other than `Wick`: **13**, all `Buffy`
- Waiting by actor: `Wick` 23 (20 original rows + 3 notices), `Buffy` 13; `Lives` 0, `Sable` 0
- Sent by actor in total: `Wick` 147, `Lives` 9, `Sable` 5, `Buffy` 0
- New rows sent in these three runs: 60 — `Wick` 46, `Lives` 9, `Sable` 5
- Parked file: 16 rows, unchanged

### Hashes before run 1 and after run 3

| File | Before run 1 | After run 3 |
|---|---|---|
| Waiting file | `260705c9228145bd6cf67a830d9eddc5c708088bbf7f5428af270d5ebe32fcf5` | `2f5919b3f8fb53ecb9b2035b84754ebbb90562ae4169ed5bdf9a59878799d947` |
| Sent file | `3bc82a639b98ab95183f4fb7a635988f43f5a7b10ece2d10033791b7ac8ae6c7` | `ef81890b8efa644c5bf557109e9675ad83bca0b97f32d847352226c767b8c894` |
| Parked file | `378db9bfc73bfa66c5dc8f018c3e023f977905ffd303347a8c36e948f0a5c69d` | `378db9bfc73bfa66c5dc8f018c3e023f977905ffd303347a8c36e948f0a5c69d` (unchanged) |

### Buffy rows

No Buffy row reached the front in the 60 rows sent, so none was sent and none refused. The earliest Buffy row is now position 9 of the pending queue (`r-mainmerge-18f5ab6e6a6c4a84`), after 8 `Wick` rows. Because no Buffy send was attempted, session expiry was not tested. The 13 Buffy rows still waiting are:

- `r-mainmerge-18f5ab6e6a6c4a84` (position 9)
- `r-mainmerge-18f5ab6ff4a75238` (position 10)
- `r-mainmerge-18f5ab712a7f8f78` (position 11)
- `r-mainmerge-18f5acb3b9b1e248` (position 15)
- `r-mainmerge-18f5acb7446f53f4` (position 16)
- `r-mainmerge-18f5adf76c571a8c` (position 17)
- `r-mainmerge-18f5adf901f6ae30` (position 18)
- `r-mainmerge-18f5ae6c73a9a410` (position 19)
- `r-mainmerge-18f5ae6df0de0aec` (position 20)
- `r-mainpush-18f5b02f4a3ccd68` (position 24)
- `r-accountfile-18f5b6a06788a58c` (position 25)
- `r-accountfile-18f5b6a854730110` (position 26)
- `r-accountfile-18f5b8d40765fed0` (position 27)

### Lives and Sable rows

All four account files exist (`wick.json`, `lives.json`, `sable.json`, `buffy.json`). No Lives or Sable row refused, no account was missing, and no row was parked. All 9 Lives rows and 5 Sable rows in the batch were sent and accepted:

- Lives sent (9): `r-commit-18f59207cf83fc6c`, `r-commit-18f592247d4aefd8`, `r-commit-18f5924ff9160d84`, `r-commit-18f5933525a69720`, `r-commit-18f5952cf85866dc`, `r-commit-18f5954c355464e0`, `r-commit-18f595643f268ddc`, `r-commit-18f59577a93f9d68`, `r-commit-18f5a40ab07a3128`
- Sable sent (5): `r-commit-18f59a91947824bc`, `r-commit-18f59c0bcc8dfa40`, `r-commit-18f59c1345c7a38c`, `r-commit-18f59d0efd046ad4`, `r-commit-18f59e3565c898c0`

Evidence copies sit at `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/evidence/drain-live-34-run1-*`, `drain-live-34-run2-*`, `drain-live-34-run3-*`, `drain-live-34-after.json` and `drain-live-34-hashes-after.txt`.
## Thirty-Five: queue cleared to stop notices only; all Buffy rows sent and accepted

On 2026-12-29 Wick ran `outbox --drain-when-quiet --max-batches 1` live until the waiting file held only stop notices. It took two runs. No round refused, the gate stayed on, and the skip path was not used. The drain was not run after run 2 because the only waiting row was the new stop notice.

### Runs

| Run | Started (UTC) | Ended (UTC) | Gate checks / refusals | Rows sent | Stop reason | Notice row |
|---|---|---|---|---|---|---|
| 1 | 13:50:00Z | 14:09:45Z | 19 / 18 | 20 | `outbox-drain-batch-limit` | `r-outboxdrain-18f5bec66056e318` |
| 2 | 14:10:29Z | 14:11:37Z | 1 / 0 | 17 | `outbox-drain-batch-limit` | `r-outboxdrain-18f5bee04fd7ed60` |

Run 1 waited out 18 gate refusals. Its last refusal was IO `some avg10` `45.68` then `30.32` (limit 40); `/health` was 200 in `0.046495s`; finished turns last 15m was `1`. It then passed the nineteenth gate check and sent 20 rows. Run 2 passed on the first gate check and sent all 17 remaining pending rows (13 original rows and 4 earlier action notices).

### Buffy rows

All 13 Buffy rows were sent and accepted by the commons; none refused. The first Buffy row at the front was `r-mainmerge-18f5ab6e6a6c4a84`; the commons accepted it and the door recorded it as `sent`. Buffy's session was valid, so no fresh account file was needed.

Buffy rows sent (13):

- `r-mainmerge-18f5ab6e6a6c4a84` (first at front, run 1)
- `r-mainmerge-18f5ab6ff4a75238` (run 1)
- `r-mainmerge-18f5ab712a7f8f78` (run 1)
- `r-mainmerge-18f5acb3b9b1e248` (run 1)
- `r-mainmerge-18f5acb7446f53f4` (run 1)
- `r-mainmerge-18f5adf76c571a8c` (run 1)
- `r-mainmerge-18f5adf901f6ae30` (run 1)
- `r-mainmerge-18f5ae6c73a9a410` (run 1)
- `r-mainmerge-18f5ae6df0de0aec` (run 1)
- `r-mainpush-18f5b02f4a3ccd68` (run 2)
- `r-accountfile-18f5b6a06788a58c` (run 2)
- `r-accountfile-18f5b6a854730110` (run 2)
- `r-accountfile-18f5b8d40765fed0` (run 2)

### Final numbers

- Waiting: **1** — only the run 2 stop notice `r-outboxdrain-18f5bee04fd7ed60` under `Wick`; zero original rows remain waiting
- Sent: **198**
- Warnings: none (`[]`)
- Sent by actor: `Wick` 171, `Lives` 9, `Sable` 5, `Buffy` 13
- Parked as unattributed: **16** rows, file unchanged
- Every row that started the day is accounted for: **yes**. The day started with 204 rows (21 sent + 183 waiting). Of those, 188 are now sent and the 16 unattributed rows are parked (`188 + 16 = 204`). The sent total of 198 also includes 10 action rows (the park notice and 9 earlier drain notices); the one remaining waiting row is the new run 2 stop notice.

### Hashes before run 1 and after run 2

| File | Before run 1 | After run 2 |
|---|---|---|
| Waiting file | `2f5919b3f8fb53ecb9b2035b84754ebbb90562ae4169ed5bdf9a59878799d947` | `a9a51b95b68666689b0fadc7f397f4a975046967c1262881ebc5ea12441b5d0f` |
| Sent file | `ef81890b8efa644c5bf557109e9675ad83bca0b97f32d847352226c767b8c894` | `3be6f49cd077dc8d20f4c7600c33bfb2c1a16bba977edeab09d200f1c7cc04a3` |
| Parked file | `378db9bfc73bfa66c5dc8f018c3e023f977905ffd303347a8c36e948f0a5c69d` | `378db9bfc73bfa66c5dc8f018c3e023f977905ffd303347a8c36e948f0a5c69d` (unchanged) |

Evidence copies sit at `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/evidence/drain-live-35-run1-*`, `drain-live-35-run2-*`, `drain-live-35-after.json` and `drain-live-35-hashes-after.txt`.
## Thirty-Six: quiet drain, six-hour notice, and the 15-minute tower task

On 2026-12-29 Wick added the quiet rule to `outbox --drain-when-quiet`, proved it in scratch, published the new door, and installed the Windows task `buffy-outbox-drain` on the tower. The last stop notice `r-outboxdrain-18f5bee04fd7ed60` stays in the waiting file. The drain now skips its own stop notices, so the timer will not send that record as work.

### Code change and live door

Commit `3caf227f885ac56c624c0671cb2a6a89cd67459c` on branch `wick/buffy-main-merge` implements the quiet rule:

- A run that sends at least one row writes one stopped notice under its own actor and sets the quiet state to that notice.
- A run that sends nothing writes no row, except when the quiet state is at least six hours old and the queue is over 20 rows. Then it writes one quiet notice and resets the six-hour clock. The next quiet run inside six hours writes nothing.
- The first quiet run with no state file writes a baseline state with no row, so the six-hour clock starts there.
- `--drain-when-quiet` skips rows whose act starts `outbox drain-when-quiet `, so drain notices stay queued as records. Hand flush is unchanged.
- Quiet state file: `logs/records/commons-outbox.drain-quiet.json` with `last_notice_at`, `last_notice_reason` and `last_notice_row_id`.
- Gate stays on; no skip path; one atomic batch of at most 20 rows; `--max-batches 1`.

| Item | Value |
|---|---|
| Live door sha256 | `0a5a7d3855e454fda8387a7bbb9ce3a60b320330f7283fc69150a65312bd3b82` |
| Live door digest | `blake3:a7efbf3014c5cc7dd5e6f8f016c3ec4d91f139174664e428e8e72b491cf7e546` |
| Live source digest | `blake3:916582bb433079f421c68242058a190e53cb851477dbbbe80b4300fb592879c2` |
| Live marker sha256 | `b567f860d56f8bae27274544a02be4ab8256f9b8eb371e882d2d4b06717a5f81` |
| Backup of previous door and marker | `devkit-example.exe.old-11af7598` and `devkit-marker.json.old-11af7598`; all older backups unchanged |
| Live publish check | live drift check held; live hash matches marker; version 0.1.0; main and origin/main unchanged at `defcc9f4a3d8d2be2ba51d4665f069b6fb6c958c` |
| Live outbox during publish | waiting 1 (kept notice), sent 198, parked 16; warnings `[]`; hashes unchanged |

### Scratch proof (candidate door sha256 `0a5a7d38…bd3b82`)

All cases ran in scratch copies under `probes/T-BUFFY-0051/drain-proof/quiet/` with a fake loopback gate and chat stand-in. Hashes are sha256.

| Case | Queue before | Queue after | Sent before → after | Result |
|---|---|---|---|---|
| Run that sends: 25 work rows + 1 old stop notice, gate passes | 26 waiting, `68febc42…50b700b1`, sent file absent | 7 waiting, `b0a65d26…6b876ff` | 0 → 20, sent hash `c7fa0f1d…ffc29033` | 1 batch, 20 sent, stop `outbox-drain-batch-limit`, gate checks 1 / refusals 0; old notice stayed pending; sent notice `r-outboxdrain-18f5bfd0a77d4308`; quiet state `80acf625…14f17418` (`last_notice_reason: sent`) |
| Run that refuses on the gate: 25 work rows, gate refuses every check | 25 waiting, `9518eabb…7bd8379`, sent absent | 25 waiting, same hash `9518eabb…7bd8379` | 0 → 0 | 1 gate check, 1 refusal, stop `outbox-drain-time-limit` at 31s proof deadline; no row written (`notice_written: false`); quiet baseline state `19615ec8…114110d`; fake chat calls 0 |
| Killed mid-batch: 25 work rows, 3 chat rows accepted, 4th held open, process killed with SIGKILL | 25 waiting, `9518eabb…7bd8379`, sent absent | 25 waiting, same hash `9518eabb…7bd8379` | 0 → 3, sent hash `02b14bf7…8d6e45b` | queue unchanged; 3 receipts for `r-quietproof-0001..0003`; no notice written; quiet state absent; kill at 4th chat call with 1 hung request |
| Six-hour notice once: 25 work rows, quiet state seeded 6h+2m old, gate refuses two runs | 25 waiting, `9518eabb…7bd8379`; stale state `08:27:51Z`, hash `c5c4f1e6…31dc6bc7d` | Run 1: 26 waiting, `28f08983…7250fb1`; Run 2: 26 waiting, same hash | 0 → 0 → 0 | Run 1 wrote quiet notice `r-outboxdrain-18f5bfe698e73a18` (`outbox drain-when-quiet quiet: … waiting 25`), state `504cc52f…ac56f0a0` with `last_notice_reason: quiet`, remaining 21600s; Run 2 wrote nothing (`notice_written: false`), state and queue hashes unchanged, remaining 21569s; quiet notice count 1 |
| Under 20: 20 work rows, stale quiet state 6h+2m old, gate refuses | 20 waiting, `83ae5bf1…409a7d`; state `dfe8178d…d8757c08` | 20 waiting, same hash; state same hash | 0 → 0 | no notice (`notice_written: false`); queue not over 20; stop `outbox-drain-time-limit` |

Proof evidence: `probes/T-BUFFY-0051/drain-quiet-proof-evidence.json`. Script: `probes/T-BUFFY-0051/prove-drain-quiet.mjs`.

### Timer on the tower

| Item | Value |
|---|---|
| Task name | `buffy-outbox-drain` |
| Task path | `\` (root) |
| Interval | every 15 minutes (`PT15M`), repeating with no end duration |
| Next run | 2026-12-29 07:35 local (14:35Z at install; task is Ready) |
| Action | `C:\Windows\System32\wscript.exe //B //Nologo "F:\Documents\systems_orchestration_manager\lives\wick\buffy-main-merge\probes\T-BUFFY-0051\outbox-drain-task\outbox-drain-hidden.vbs"` |
| Launcher files | `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/outbox-drain-task/outbox-drain-hidden.vbs` and `run-outbox-drain.cmd` |
| Command inside the launcher | `devkit-example.exe outbox --drain-when-quiet --max-batches 1 --ticket "T-BUFFY-0051 agents=blake3:0210e42ce21c6458ccc72cbefa5363e1d062f8fb44a751d1509b18a791632f71@systems_orchestration_manager"` with load gate on and no skip path |
| Principal | `ala`, Interactive, Limited |
| Settings | MultipleInstances `IgnoreNew`; ExecutionTimeLimit `PT2H` (covers the 90-minute gate wait); StartWhenAvailable true |
| Task log | `logs/records/outbox-drain-task.log` |

Test run: Wick triggered the task through Task Scheduler at 07:34:15 local. It exited 0. The log shows `stop_reason: outbox-drain-empty`, `notice_written: false`, `notice: null`, `sent: 0`, `waiting: 1`. The kept notice stayed pending. Waiting, sent and parked hashes did not change: `a9a51b95…41b5d0f`, `3be6f49c…7cc04a3`, `378db9bf…f0a5c69d`. The run wrote the baseline quiet state `logs/records/commons-outbox.drain-quiet.json` (`last_notice_at: 2026-12-29T14:34:15Z`, `last_notice_reason: baseline`, `last_notice_row_id: null`, sha256 `3e402f93991525001bb2115ea712a17676d7613e0fbb047759ab720f981d395a`). No commons row was added by the task run because it sent nothing and the queue was 1, not over 20.

When the gate refuses for the whole 90 minutes, the run ends with `outbox-drain-time-limit`; the next 15-minute run starts later. Nothing else changes.

### How to remove the task

Run this in PowerShell:

```powershell
Unregister-ScheduledTask -TaskName "buffy-outbox-drain" -Confirm:$false
```

Or from a command prompt:

```cmd
schtasks /Delete /TN "buffy-outbox-drain" /F
```

Removing the task stops future runs. The launcher files stay under `lives/wick/buffy-main-merge/probes/T-BUFFY-0051/outbox-drain-task/`; the log and quiet state stay under `logs/records/` unless removed by hand.

### Live state after Section Thirty-Six

- Waiting: **1** — kept stop notice `r-outboxdrain-18f5bee04fd7ed60` under `Wick`; no new row from the timer test
- Sent: **198**
- Parked as unattributed: **16** (unchanged)
- Warnings: `[]`
- Live door: `0a5a7d38…bd3b82`, digest `blake3:a7efbf30…cf7e546`
- Quiet state: baseline at `2026-12-29T14:34:15Z`; six hours from then is `2026-12-29T20:34:15Z`, and the queue (1) is not over 20, so no quiet notice is due
