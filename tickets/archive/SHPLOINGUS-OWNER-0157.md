# SHPLOINGUS-OWNER-0157: warning: function `signed_area` is never used

Status: open. Planning ticket for an owner turn that the family session archive held and
the family registers did not.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `SHPLOINGUS-OWNER-0157`, `C:\Users\ala\Documents\shploingus-clean` |
| 2. Owner instruction | the row `SHPLOINGUS-OWNER-0157` `owner_verbatim` field, byte for byte |
| 3. Governing clause | contract clauses 3, 16, 17, 41 and 45 |
| 4. Exact objective | keep this owner turn durable and actionable: carry its words, its session and its turn |
| 5. Scope | the turn's own project; no other project is widened by this ticket |
| 6. Acceptance gate | the authority row exists with this ticket id, a source, a date and two signatures |
| 7. Evidence | store `shploingus-clean-470ce661-1784-4373-a46f-366cfd85546b`, thread `e997a5b9-0dbd-4dbd-ad1d-8f45426ee77c`, turn `seq 210`, at `2026-10-09T08:52:13Z` |

## The owner turn, in full

```
warning: function `signed_area` is never used
   --> crates\voxel-mesh\src\mesh.rs:858:4
    |
858 | fn signed_area(corners: &[[i16; 2]]) -> i64 {
    |    ^^^^^^^^^^^
    |
    = note: `#[warn(dead_code)]` (part of `#[warn(unused)]`) on by default

warning: `voxel-mesh` (lib) generated 1 warning
   Compiling shploingus v0.1.0 (C:\Users\ala\Documents\shploingus-clean\crates\shploingus)
warning: unused import: `voxel_model::MaterialId`
  --> crates\voxel-client\src\scene.rs:37:5
   |
37 | use voxel_model::MaterialId;
   |     ^^^^^^^^^^^^^^^^^^^^^^^
   |
   = note: `#[warn(unused_imports)]` (part of `#[warn(unused)]`) on by default

warning: unused variable: `wireframe`
   --> crates\voxel-client\src\world.rs:847:9
    |
847 |         wireframe: bool,
    |         ^^^^^^^^^ help: if this is intentional, prefix it with an underscore: `_wireframe`
    |
    = note: `#[warn(unused_variables)]` (part of `#[warn(unused)]`) on by default

warning: `voxel-client` (lib) generated 2 warnings (run `cargo fix --lib -p voxel-client` to apply 2 suggestions)
    Building [=======================> ] 188/190: shploingus(build)
```

## What this ticket asks for

Read the turn, decide whether its work already exists in the project, and land what is
missing under this ticket. The ticket is not proof the work is done. It is proof the turn
is not forgotten.
