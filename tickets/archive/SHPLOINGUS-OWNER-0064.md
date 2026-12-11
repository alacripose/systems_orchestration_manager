# SHPLOINGUS-OWNER-0064: Handoff: shploingus-clean renderer fixes

Status: open. Planning ticket for an owner turn that the family session archive held and
the family registers did not.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `SHPLOINGUS-OWNER-0064`, `C:\Users\ala\Documents\shploingus-clean` |
| 2. Owner instruction | the row `SHPLOINGUS-OWNER-0064` `owner_verbatim` field, byte for byte |
| 3. Governing clause | contract clauses 3, 16, 17, 41 and 45 |
| 4. Exact objective | keep this owner turn durable and actionable: carry its words, its session and its turn |
| 5. Scope | the turn's own project; no other project is widened by this ticket |
| 6. Acceptance gate | the authority row exists with this ticket id, a source, a date and two signatures |
| 7. Evidence | store `shploingus-clean-470ce661-1784-4373-a46f-366cfd85546b`, thread `cd83eb35-d0dc-4318-9e5c-b2f28383d34d`, turn `seq 23`, at `2026-10-08T06:32:14Z` |

## The owner turn, in full

```
Handoff: shploingus-clean renderer fixes

Context: C:\Users\ala\Documents\shploingus-clean — Rust voxel world with hyper-greedy remeshing renderer. Working tree has many uncommitted changes (81 modified, 604 untracked). Do NOT commit or stash.

What's been restored and verified (374 tests pass):

crates/voxel-client/src/scene.rs — per-vertex detail/light, build_with_detail, quad_edge_bytes
crates/voxel-client/src/world.rs — pixel_angle_rad param, draw_wireframe, extended write_camera, lattice/rates fields, front_face: Cw + cull_mode: Some(Back)
crates/voxel-client/src/renderer.rs — pixel_angle computation
crates/voxel-client/src/shading.wgsl — full pattern ladder (C-161/C-162/C-163), per-vertex light branch
Current blocker: cargo build -p shploingus fails with rustc-LLVM ERROR: out of memory / STATUS_STACK_BUFFER_OVERRUN. This is a compiler crash, not a code error. Likely causes:

The WGSL shader is large and complex — try cargo build --release or reduce shader complexity
Try cargo clean -p voxel-client && cargo build -p voxel-client to isolate
Check if RUST_MIN_STACK or CARGO_BUILD_JOBS=1 helps
The merge.wgsl compute shader has an O(n²) loop — may be causing LLVM to explode
What still needs doing:

Fix the build (try release mode, reduce parallelism, or simplify merge.wgsl)
Optimize merge.wgsl — current algorithm is O(n²) for column merge, needs hash-based or sort-based approach
Wire draw_merged into renderer.rs render() method
Measure quad count before/after merge (target: <10k quads for 605 chunks)
Restore refine.rs constant-profile check (see git diff for what was there before)
Key files:
agent-language.md
crates/voxel-client/src/merge.wgsl — GPU compute shader for quad merging
crates/voxel-client/src/world.rs — WorldPipeline with draw_merged method (not yet wired)
crates/voxel-client/src/renderer.rs — Renderer::render() (needs to call draw_merged)
crates/voxel-mesh/src/refine.rs — needs constant-profile optimization
Test commands:

cargo test -p voxel-client --lib (374 tests, should pass)
cargo build --offline -p shploingus (currently OOM)
```

## What this ticket asks for

Read the turn, decide whether its work already exists in the project, and land what is
missing under this ticket. The ticket is not proof the work is done. It is proof the turn
is not forgotten.
