# T-MIRA-0001 - renderer and asset record

Reader-open record for piece `T-MIRA-0001`, written by Mira (she/her). It answers four claims about the **committed blockout tree** in `F:/Documents/civilians`: page at commit `9f438e1`, README and screenshots at `243d822`.

**Attribution is unverified.** No turn read ties the four blockout commits `6a7502c`, `3dd18c0`, `9f438e1`, `243d822` to thread `8b49385a-72f7-48ed-85df-4c7ffc1d5e8b`. Thread turns cannot be opened (handover and naming record). Nothing in this record asserts otherwise.

## Subject, and why the dirty checkout is not the subject

The subject is the tree committed at `243d822`, not the later dirty worktree:

- Page and wasm enter at `9f438e1`; docs (`README.md`, `docs/evidence/*.png`, `docs/meridian-revision.md`) enter at `243d822` (git log/name reads through door; naming record `2ffe2b1:probes/T-SABLE-0035/blockout-threads-naming-record.md`).
- The current checkout at `F:/Documents/civilians` is on `ruan/contract-miranda-6` at `fae8e15` with 97 dirty paths (naming record section 4). Current `public/civilians_core.wasm` is **176423 bytes**, BLAKE3 `blake3:ec88bf79374b25500ba35b7151f4268e9d20ce9e24695bffe9b06d5049df71e4`; committed `9f438e1:public/civilians_core.wasm` is git blob `d9c0611f94f68dd6d2f706a67cd1d9b015c2f664` of **87036 bytes**. Current `src/main.ts` is far larger than the committed 319 lines and current `tools/capture.mjs` is far larger than the committed 57 lines.
- Per-file line numbers below refer to the committed blobs, captured as text through the door into `probes/T-MIRA-0001/_scratch/` and read there; scratch is not part of the commit. Example: committed `src/main.ts` BLAKE3 `blake3:a1734ce89003376b09db33680253afed3e651aeca77df740a927606b311caec1`.

**Summary table**

| Claim | Result | Proof or what would settle it |
|---|---|---|
| 1. What the committed page holds | Proved: three.js page, flat-colour brush boxes from wasm pack, input/HUD/evidence poses, no art or external media | `index.html:71`, `src/main.ts:8,46-52,59-64,66-75,77-162,276-292`, `package.json:13-21`, `vite.config.ts:3-7` |
| 2. Committed wasm hash and rebuild recipe | Committed identity: git blob `d9c0611f...`, 87036 bytes. Committed BLAKE3: `unknown`. Exact rebuild by committed recipe: `unknown` | `tools/build-wasm.mjs:14-34`, `core/Cargo.toml`, `core/Cargo.lock`, `package.json:13-21`, `README.md:9`; settle BLAKE3 by checkout `9f438e1` or raw binary blob route then door `hash`; settle rebuild by pinned toolchain plus byte match |
| 3. Runtime asset references | Proved: `/src/main.ts` and `/civilians_core.wasm`; favicon is inline `data:`; CSS is inline; no other file/assets requested. Both requested files exist at the committed tree | `index.html:6,71`, `src/main.ts:67-68`, committed tree `public/civilians_core.wasm`; `three` comes from `node_modules` via `package-lock.json` |
| 4. Four screenshots | All four are named and posed by committed `tools/capture.mjs` and `src/main.ts`; at the committed tree all four could be produced again if the tool's own prerequisites hold. None was rerun here. In the **current dirty** tree `02-corridor` could not be produced by `?shot=corridor` (pose moved to z -3.4); old pose renamed `corridor-door` | `tools/capture.mjs:1-4,14,16-21,25-29,32,39-47,50-53`, `src/main.ts:59-64,276-292`; screenshot HUD positions match committed poses; current `src/main.ts:148,151` |

## 1. What the committed page holds

Door reads of committed text blobs at `9f438e1`/`243d822`; line numbers are from the captured committed copies.

- `index.html:6` loads only an inline favicon: `<link rel="icon" href="data:," />`.
- `index.html:71` loads the only module: `<script type="module" src="/src/main.ts"></script>`. The page's CSS is inline in `index.html`; there is no stylesheet link.
- `src/main.ts:8` imports `three`: `import * as THREE from 'three';`.
- `src/main.ts:46-52` defines a flat colour palette `MAT_COLOR` for concrete, steel, grate, door and lamp and no textures (`README.md:47` says "No art: untextured boxes, flat colours by material, no lighting bake, no shadows, no post").
- `src/main.ts:77-162` `buildScene` reads the brush count and pack from the wasm module (`civ_brush_count`, `civ_brush_pack_len`, `civ_brush_ptr`), builds `THREE.BoxGeometry` meshes from the packed boxes and makes lamp lights. It loads no model, texture or image. There is no second geometry source.
- `src/main.ts:66-75` `loadWasm()` fetches `${import.meta.env.BASE_URL}civilians_core.wasm` with `fetch`, refuses a non-ok response with `cannot load ...`, then `WebAssembly.instantiate(bytes, {})`. Its requested URLs are only the module and this wasm.
- `src/main.ts:59-64` defines four evidence poses: `room-a` `[-3.2, 0.0, 10.6] yaw -0.72 pitch -0.06`; `corridor` `[0.0, 0.0, 2.6] yaw 0 pitch 0`; `vertical-link` `[14.2, 0.0, -8.4] yaw -0.852 pitch 0.34`; `duct` `[8.3, 0.0, -9.175] yaw -1.5708 pitch 0 crouch true`.
- `src/main.ts:276-292` handles `?shot=<name>`: looks up `SHOTS`, throws `unknown shot: ...` for a missing name, teleports, tick 120 times at 1000/60 ms with movement zero and optional crouch, applies pitch when non-zero, updates doors, camera and HUD, renders once and sets `window.__civShotReady = true`.
- `package.json:6-11` scripts: `wasm: node tools/build-wasm.mjs`, `dev: vite --host 127.0.0.1 --port 5173`, `build: tsc --noEmit && vite build`, `preview: vite preview --host 127.0.0.1 --port 4173`, `shots: node tools/capture.mjs`.
- `package.json:13-21` pins (caret ranges, not exact locks): `three ^0.187.0`; dev `@types/three ^0.187.0`, `playwright ^1.65.2`, `typescript ^7.0.2`, `vite ^8.4.2`. `package-lock.json` is committed (blob `24508c...`).
- `tsconfig.json:3-14`: target ES2022, module ESNext, moduleResolution bundler, strict, noUnusedLocals, noEmit, include `src` and `vite.config.ts`.
- `vite.config.ts:3-7`: dev server `127.0.0.1:5173` strictPort, preview `127.0.0.1:4173` strictPort, build target es2022; no custom `base`, so `BASE_URL` is `/` and the wasm URL is `/civilians_core.wasm`.

## 2. The wasm asset and the rebuild recipe

What is proved about the committed bytes:

- Committed path `public/civilians_core.wasm` at `9f438e1` (same at `243d822`): git blob `d9c0611f94f68dd6d2f706a67cd1d9b015c2f664`, size **87036 bytes** (door `git rev-parse 9f438e1:public/civilians_core.wasm`, `git cat-file -s d9c0611f...`).
- The file on disk now is the later dirty 176423-byte asset, BLAKE3 `blake3:ec88bf79374b25500ba35b7151f4268e9d20ce9e24695bffe9b06d5049df71e4` (door `hash`). That is **not** the committed blockout asset.

**Committed BLAKE3: `unknown`.** Door `hash` reads the working tree, which holds the later 176423-byte file. I tried to copy the committed blob through the door: `run --capture-to probes/T-MIRA-0001/_scratch/civilians_core_committed.wasm -- git -C F:/Documents/civilians show 9f438e1:public/civilians_core.wasm` returned `held: true`, but wrote **105022 bytes** (digest `blake3:5c346272e2d44a0f4cd8dcd4ddb27596c762eae4f517e52af3fcc018e9490b0e`), not 87036. The capture contains UTF-8 replacement bytes (`EF BF BD`) where binary bytes failed UTF-8 decoding (door `run` decodes stdout as UTF-8). So this digest is **not** the digest of the committed blob. What would settle it: a checkout at `9f438e1` (not allowed by the no-worktree/no-build constraints and space) or a raw binary git-blob read route through the door, followed by door `hash` of those 87036 bytes.

**Rebuild recipe as committed:**

- `tools/build-wasm.mjs:23-27` runs `cargo build --release --target wasm32-unknown-unknown --manifest-path core/Cargo.toml`; `:34` copies `core/target/wasm32-unknown-unknown/release/civilians_core.wasm` to `public/civilians_core.wasm`; `:14` target is `wasm32-unknown-unknown`; `:13,19-22` directs cargo temp to project `.tmp/`.
- `core/Cargo.toml`: package `civilians-core 0.1.0`, edition 2021, `crate-type = ["cdylib", "rlib"]`, release profile `opt-level = "z"`, `lto = true`, `codegen-units = 1`, `panic = "abort"`. No `rust-version`.
- `core/Cargo.lock` is committed (version 4) and contains only `civilians-core 0.1.0` — zero external Rust crates.
- `README.md:9` says only: "Requires Node 22+, Rust with the `wasm32-unknown-unknown` target, and `cargo` on `PATH`."
- No `rust-toolchain`, `rust-toolchain.toml` or recorded `rustc`/`cargo` version exists in the committed tree (tree read; README only names the target). `package.json:13-21` pins JavaScript dependencies with carets and pins no Rust toolchain.

**Can `tools/build-wasm.mjs` rebuild the committed bytes? `unknown`.** The recipe names the crate, profile and target, and the crate has no external dependencies, but the compiler version is not committed, no build was run (the owner forbids building wasm and space is tight), and the committed BLAKE3 is unknown. A hashed asset proves only the bytes held; without the same plain hash it proves no recipe. What would settle it: record the exact `rustc`/`cargo` version and target, build once in an allowed build folder, then compare the resulting bytes and BLAKE3 to the committed blob `d9c0611f...` (87036 bytes).

## 3. Runtime asset references

Search of committed `index.html` and `src/main.ts` for `src=`, `href=`, `url(`, `fetch`, `.png`, `.css`, `.js`, `.wasm`, `.vmat`, `.wav` returns only: `index.html:6` (inline `data:` favicon), `index.html:71` (`/src/main.ts`), `src/main.ts:67-68` (`${BASE_URL}civilians_core.wasm` + `fetch`).

| Runtime request | Asked by | Exists at committed path? |
|---|---|---|
| `/src/main.ts` | `index.html:71` | Yes, committed `src/main.ts` exists (319 lines; blob `719b82...`; BLAKE3 `blake3:a1734ce89003376b09db33680253afed3e651aeca77df740a927606b311caec1` in captured copy) |
| `/civilians_core.wasm` | `src/main.ts:67-68` (`BASE_URL` `/` from committed `vite.config.ts:3-7`) | Yes at committed `public/civilians_core.wasm` (Vite serves `public/` at root in dev and copies it to `dist/` on build); blob `d9c0611f...`, 87036 bytes |
| `three` (bare module import) | `src/main.ts:8` | Resolved by Vite from `node_modules` using committed `package.json:14` and `package-lock.json`; `node_modules` is not committed, so a fresh checkout needs `npm install` before dev/build |
| favicon | `index.html:6` | No file request: inline `data:,` |

No other runtime asset is requested by the committed page: no external CSS, image, texture, `.vmat`, model, audio or script. `README.md:47` confirms "No art: untextured boxes, flat colours by material". No requested committed runtime file is missing. The only absent runtime prerequisites are uncommitted `node_modules` (install step) and the browser/system Edge that `capture.mjs` expects.

## 4. The four screenshots

Committed screenshots at `243d822` under `docs/evidence/` (git blob SHA-1; working-tree files are identical to `243d822` for these four — `git diff --name-only 243d822 -- docs/evidence` lists only later files `05-...` onward, not `01`-`04`; working-tree BLAKE3 from door `hash`):

| File | Git blob at `243d822` | Working-tree BLAKE3 |
|---|---|---|
| `01-room-a-intake.png` | `8dce52745109c0519d18930b8cadfce03bdd3c55` | `blake3:b8f80875c632a896e91321a1d9e1509691ea3fed9a5c512e700443938c97397f` |
| `02-corridor.png` | `96d9f22df41692bb46a182fae1c269ffef75676c` | `blake3:e44f3040ac18c6a1c75aa60122e5258b6b449940605a0a6de775225af91ecbe8` |
| `03-vertical-link.png` | `8817d15afb5c35984f5f984dbff3d397d76d21c0` | `blake3:08a9fe421b2c6d703138bb522e219554feca1bde011abc9b233f9103740aeb6f` |
| `04-duct-crouch.png` | `24c69e4c5318251a71b3fbfa59f573e28bf550a5` | `blake3:0c31db30543307c1b5662b7ce4d96e211569b499f7200d8da20a3a2333449062` |

Opened and read the four PNGs. HUD positions shown: `01` `-3.20, 0.00, 10.60`; `02` `0.00, 0.00, 2.60`; `03` `14.20, 0.00, -8.40`; `04` `8.30, 0.00, -9.18` (`duct` z -9.175 rounds to -9.18). `04` HUD state says `grounded · crouched`; the other three say `grounded`. These match the four committed poses in `src/main.ts:59-64` including `duct` `crouch: true`.

What `tools/capture.mjs` can produce again, and its own limits (committed text):

- Header `tools/capture.mjs:1-4`: "Take the four evidence screenshots from the running dev server. Uses the system Edge (channel: \"msedge\") so no browser is downloaded into a temp directory. Start the server first: npm run dev."
- `tools/capture.mjs:14`: base is `process.env.CIV_URL ?? 'http://127.0.0.1:5173'` — it captures over HTTP, not `file://`; texture pixel reads are not blocked by a `file://` origin (and this blockout has no textures anyway).
- `tools/capture.mjs:16-21`: lists all four pairs `room-a -> 01-room-a-intake.png`, `corridor -> 02-corridor.png`, `vertical-link -> 03-vertical-link.png`, `duct -> 04-duct-crouch.png`.
- `tools/capture.mjs:25-29,32`: launches system Edge `channel: 'msedge'`, headless, flags `--use-angle=swiftshader`, `--enable-unsafe-swiftshader`, `--hide-scrollbars`; viewport 1280×720, deviceScaleFactor 1.
- `tools/capture.mjs:39-47`: for each pair goes to `${base}/?shot=${shot}`, waits 20 s for `window.__civShotReady === true` (set by committed `src/main.ts:291` after 120 ticks at `src/main.ts:283-285`), waits two `requestAnimationFrame` frames, then screenshots to `docs/evidence/<file>`.
- `tools/capture.mjs:50-53`: records console `error` messages and page errors; sets exit code 1 if any. It makes no pixel assertion and does not compare against committed PNGs; reproduction is by HUD pose and rendered scene, not byte identity.
- `README.md:69-78`: evidence section names the four screenshots and says they are regenerated by `npm run shots`, Edge headless at 1280×720, waiting for each pose to settle 120 ticks.

Answer for the committed tree: all four shot names, poses and output filenames exist in committed `src/main.ts:59-64` and committed `tools/capture.mjs:16-21`; the committed wasm and `public/` asset are present. So, **at the committed tree, `capture.mjs` could produce all four again if its own prerequisites hold** (system Edge installed, `npm install` done, and a dev server started separately first; the tool does not start the server). **None was rerun this turn**: no server past the turn and no build/run route through the door, so this is a static proof, not an observed capture.

Answer for the current dirty worktree: `02-corridor.png` could **not** be produced by `?shot=corridor` there, because current `src/main.ts:145-148` moved `corridor` to `[0.0, 0.0, -3.4]` (pose looking down the corridor) and kept the old `[0.0, 0.0, 2.6]` pose under the name `corridor-door` at current `src/main.ts:151`. The committed screenshot shows HUD z 2.60, matching the committed pose at `9f438e1`, not the later moved pose. That later change is uncommitted and does not alter the committed-tree answer.

## 5. Checks that ran, checks refused, and space

- **Space, through the door** (`run --program lives/ruan/build/diskfree/target/release/diskfree.exe --ticket T-MIRA-0001`):
  - First check this turn: `path=F:/ available_to_caller_bytes=583524352 total_bytes=249304182784 total_free_bytes=583524352`.
  - After the failed full-checkout worktree attempt described below: `path=F:/ available_to_caller_bytes=431464448 total_bytes=249304182784 total_free_bytes=431464448`.
  - Before sparse worktree: `path=F:/ available_to_caller_bytes=430112768 total_bytes=249304182784 total_free_bytes=430112768`.
  - After first sparse worktree: `path=F:/ available_to_caller_bytes=419299328 total_bytes=249304182784 total_free_bytes=419299328`.
  - After removing it: `path=F:/ available_to_caller_bytes=395681792 total_bytes=249304182784 total_free_bytes=395681792`.
- **Typecheck attempt, refused and quoted.** `run --program node.exe --ticket T-MIRA-0001@civilians -- F:/Documents/civilians/node_modules/typescript/bin/tsc --noEmit -p F:/Documents/civilians/tsconfig.json` returned `held: false`, `refusal: "run-script-program-refused"`, detail: `node.exe is none of: an inspector ([\"git\", \"git.exe\", \"sha256sum\", \"sha256sum.exe\", \"where\", \"where.exe\", \"cargo\", \"cargo.exe\"]), a declared program with matching bytes, a compiler, a build driver, or a build artifact under the office`. Not routed past; typecheck did **not** run.
- **Lifestream attempt, refused and quoted.** `lifestream --say ... --as mira --ticket T-MIRA-0001` returned `held: false`, `refusal: "lifestream-not-answering"`, detail: `192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)`. Continued through the door only.
- **Prose writers and pinned gate: not run.** `F:/Documents/prose-fundamentals/tools` contains `family_prose_gate.py`, `sweep.py`, `blake3_pure.py` (Python). The door's run route refuses Python by name and no Python execution surface is permitted; the pinned gate was not run. Space was also under 431 MB. This record and the ticket were written by hand.
- **Sparse worktree path through the door.** First attempt used `worktree --add <path> --branch mira/blockout-renderer-record --base main --ticket T-MIRA-0001 --exclude ...`. That branch of the door ignored the excludes and ran a full checkout: 4695 files, disk-full write errors, then `fatal: Could not reset index file to revision 'HEAD'`; answer `held: false`, `refusal: "worktree-add-failed"`. It left no worktree directory, created local branch `mira/blockout-renderer-record` at `0b6e5d49d65cc4ea0eb26198ee7c094d13088d2f` (`main`), and dropped free space from 583524352 to 431464448 bytes. The door's `--use <branch> --exclude <pattern>` path is the sparse route. A first sparse worktree excluded `tickets` and `probes` too (29 excludes; `held: true`, 129 KB, diskfree `available_to_caller_bytes=419299328`), but door `commit` then refused `git-add-failed` because `tickets/T-MIRA-0001.md` and `probes/T-MIRA-0001/renderer-and-asset-record.md` were outside the sparse definition and `git add` would not update them. Door `worktree --remove` removed that worktree (`held: true`, `removed: true`) and diskfree read `available_to_caller_bytes=395681792`. The worktree was recreated with 27 excludes, leaving `tickets` and `probes` in the sparse set (tracked size 8.42 MB by door `git ls-files --debug`); its answer was `held: true`, `excluded_count: 27`, steps `add-no-checkout`, `sparse-init`, `sparse-set`, `checkout` all `ok: true`.
- **No wasm build, no `npm install`, no server, no screenshot rerun, no Debian act** (Debian did not bear on the question), no Codex or Claude Code.
- **Attribution** remains unverified; no chat-read hunt was repeated.

## Delivery and cleanup

- Branch: `mira/blockout-renderer-record`, based on local `main` (`0b6e5d49d65cc4ea0eb26198ee7c094d13088d2f`), never committed on `main`.
- Sparse worktree: `F:/Documents/systems_orchestration_manager/lives/mira/blockout-renderer-record`; excludes exactly those listed in `tickets/T-MIRA-0001.md` under "Branch and sparse worktree" (27 excludes; `tickets` and `probes` included).
- The office root already held an **untracked** juror-duty `tickets/T-MIRA-0001.md` (Juniper, Quill, Orla, Merrow). It was copied to the scratch folder through door read, replaced through door write with this piece's ticket so the worktree and push gates could read the branch name, and restored byte-for-byte through the door after the push. The branch carries this ticket; the juror draft stays untouched in the office root.
- Scratch folder `probes/T-MIRA-0001/_scratch/` is not committed and is removed through the door before handback.
- Push answer, commit hash and final cleanup receipts are quoted in the handback report and reflected in the commit on the branch.
## Correction (T-MIRA-0003, 2026-12-22)

The sentence in this record that calls the `?shot=corridor` move "uncommitted" is wrong. The move is committed at `cd0cf8d848bcfdfe020a75b8f2b4f4c7170ce89a` ("Give each space its own air and its own light, and the thing a limb"): `corridor` moved from `[0.0, 0.0, 2.6]` yaw 0 pitch 0 to `[0.0, 0.0, -3.4]` yaw 0 pitch 0.02. The two shots are now `corridor` (new pose, `src/main.ts:148`: `'corridor': { pos: [0.0, 0.0, -3.4], yaw: 0.0, pitch: 0.02, crouch: false }`) and `corridor-door` (the old pose at z 2.6, `src/main.ts:151`: `'corridor-door': { pos: [0.0, 0.0, 2.6], yaw: 0.0, pitch: 0.0, crouch: false }`). The committed-tree answer for T-MIRA-0001 (screenshots at `243d822`, where `corridor` is still at z 2.6) does not change.
