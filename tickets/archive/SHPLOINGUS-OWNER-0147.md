# SHPLOINGUS-OWNER-0147: Compiling voxel-client v0.1.0 (C:\Users\ala\Documents\shploingus-clean\crates\voxel-client)

Status: open. Planning ticket for an owner turn that the family session archive held and
the family registers did not.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `SHPLOINGUS-OWNER-0147`, `C:\Users\ala\Documents\shploingus-clean` |
| 2. Owner instruction | the row `SHPLOINGUS-OWNER-0147` `owner_verbatim` field, byte for byte |
| 3. Governing clause | contract clauses 3, 16, 17, 41 and 45 |
| 4. Exact objective | keep this owner turn durable and actionable: carry its words, its session and its turn |
| 5. Scope | the turn's own project; no other project is widened by this ticket |
| 6. Acceptance gate | the authority row exists with this ticket id, a source, a date and two signatures |
| 7. Evidence | store `shploingus-clean-470ce661-1784-4373-a46f-366cfd85546b`, thread `2ace4384-b067-4ec0-899a-0312d49176e2`, turn `seq 189`, at `2026-10-09T00:19:09Z` |

## The owner turn, in full

```
Compiling voxel-client v0.1.0 (C:\Users\ala\Documents\shploingus-clean\crates\voxel-client)
error[E0432]: unresolved imports `crate::quad::origin_bytes`, `crate::quad::ORIGIN_SIZE`
  --> crates\voxel-client\src\world.rs:27:19
   |
27 | use crate::quad::{origin_bytes, QuadRecord, ORIGIN_SIZE};
   |                   ^^^^^^^^^^^^              ^^^^^^^^^^^ no `ORIGIN_SIZE` in `quad`
   |                   |
   |                   no `origin_bytes` in `quad`

error[E0425]: cannot find value `base` in this scope
   --> crates\voxel-client\src\scene.rs:368:33
    |
368 | ...                   base,
    |                       ^^^^
    |
help: the binding `base` is available in a different scope in the same function
   --> crates\voxel-client\src\scene.rs:356:37
    |
356 | ...                   let base = scene.vertices.len() as u32;
    |                           ^^^^

error[E0425]: cannot find value `base` in this scope
   --> crates\voxel-client\src\scene.rs:369:33
    |
369 | ...                   base + 1,
    |                       ^^^^
    |
help: the binding `base` is available in a different scope in the same function
   --> crates\voxel-client\src\scene.rs:356:37
    |
356 | ...                   let base = scene.vertices.len() as u32;
    |                           ^^^^

error[E0425]: cannot find value `base` in this scope
   --> crates\voxel-client\src\scene.rs:370:33
    |
370 | ...                   base + 2,
    |                       ^^^^
    |
help: the binding `base` is available in a different scope in the same function
   --> crates\voxel-client\src\scene.rs:356:37
    |
356 | ...                   let base = scene.vertices.len() as u32;
    |                           ^^^^

error[E0425]: cannot find value `base` in this scope
   --> crates\voxel-client\src\scene.rs:371:33
    |
371 | ...                   base,
    |                       ^^^^
    |
help: the binding `base` is available in a different scope in the same function
   --> crates\voxel-client\src\scene.rs:356:37
    |
356 | ...                   let base = scene.vertices.len() as u32;
    |                           ^^^^

error[E0425]: cannot find value `base` in this scope
   --> crates\voxel-client\src\scene.rs:372:33
    |
372 | ...                   base + 2,
    |                       ^^^^
    |
help: the binding `base` is available in a different scope in the same function
   --> crates\voxel-client\src\scene.rs:356:37
    |
356 | ...                   let base = scene.vertices.len() as u32;
    |                           ^^^^

error[E0425]: cannot find value `base` in this scope
   --> crates\voxel-client\src\scene.rs:373:33
    |
373 | ...                   base + 3,
    |                       ^^^^
    |
help: the binding `base` is available in a different scope in the same function
   --> crates\voxel-client\src\scene.rs:356:37
    |
356 | ...                   let base = scene.vertices.len() as u32;
    |                           ^^^^

error[E0425]: cannot find function `composition_for` in this scope
   --> crates\voxel-client\src\scene.rs:341:88
    |
341 | ...                   scene.records.push(QuadRecord::of_composition(quad, chunk, composition_for(quad)));
    |                                                                                  ^^^^^^^^^^^^^^^ not found in this scope

error[E0425]: cannot find function `composition_for` in this scope
   --> crates\voxel-client\src\scene.rs:352:40
    |
352 | ...                   let comp = composition_for(quad);
    |                                  ^^^^^^^^^^^^^^^ not found in this scope

error[E0599]: no method named `selection_blend` found for reference `&voxel_mesh::Quad` in the current scope
   --> crates\voxel-client\src\scene.rs:391:26
    |
391 |         let blend = quad.selection_blend(quad.selection);
    |                          ^^^^^^^^^^^^^^^ method not found in `&voxel_mesh::Quad`

error[E0609]: no field `selection` on type `&voxel_mesh::Quad`
   --> crates\voxel-client\src\scene.rs:391:47
    |
391 |         let blend = quad.selection_blend(quad.selection);
    |                                               ^^^^^^^^^ unknown field
    |
    = note: available fields are: `face`, `slice`, `uv`, `extent`, `material`

warning: unused variable: `composition_for`
   --> crates\voxel-client\src\scene.rs:400:9
    |
400 |         composition_for: impl Fn(&'a voxel_mesh::Quad) -> [MaterialId; 2],
    |         ^^^^^^^^^^^^^^^ help: if this is intentional, prefix it with an underscore: `_composition_for`
    |
    = note: `#[warn(unused_variables)]` (part of `#[warn(unused)]`) on by default

warning: unused variable: `wireframe`
   --> crates\voxel-client\src\world.rs:847:9
    |
847 |         wireframe: bool,
    |         ^^^^^^^^^ help: if this is intentional, prefix it with an underscore: `_wireframe`

Some errors have detailed explanations: E0425, E0432, E0599, E0609.
For more information about an error, try `rustc --explain E0425`.
warning: `voxel-client` (lib) generated 2 warnings
error: could not compile `voxel-client` (lib) due to 11 previous errors; 2 warnings emitted
PS C:\Users\ala\Documents\shploingus-clean>
mate you fucked the codebase
```

## What this ticket asks for

Read the turn, decide whether its work already exists in the project, and land what is
missing under this ticket. The ticket is not proof the work is done. It is proof the turn
is not forgotten.
