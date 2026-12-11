# SHPLOINGUS-OWNER-0199: ahh, those errors are because of this:

Status: open. Planning ticket for an owner turn that the family session archive held and
the family registers did not.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `SHPLOINGUS-OWNER-0199`, `C:\Users\ala\Documents\shploingus-clean` |
| 2. Owner instruction | the row `SHPLOINGUS-OWNER-0199` `owner_verbatim` field, byte for byte |
| 3. Governing clause | contract clauses 3, 16, 17, 41 and 45 |
| 4. Exact objective | keep this owner turn durable and actionable: carry its words, its session and its turn |
| 5. Scope | the turn's own project; no other project is widened by this ticket |
| 6. Acceptance gate | the authority row exists with this ticket id, a source, a date and two signatures |
| 7. Evidence | store `shploingus-clean-470ce661-1784-4373-a46f-366cfd85546b`, thread `ffb992c0-d218-4bc7-a2b9-2445175921f1`, turn `seq 294`, at `2026-10-10T02:44:33Z` |

## The owner turn, in full

```
ahh, those errors are because of this:
warning: function `signed_area` is never used
   --> crates\voxel-mesh\src\mesh.rs:858:4
    |
858 | fn signed_area(corners: &[[i16; 2]]) -> i64 {
    |    ^^^^^^^^^^^
    |
    = note: `#[warn(dead_code)]` (part of `#[warn(unused)]`) on by default

warning: `voxel-mesh` (lib) generated 1 warning
warning: unused import: `voxel_model::MaterialId`
  --> crates\voxel-client\src\scene.rs:37:5
   |
37 | use voxel_model::MaterialId;
   |     ^^^^^^^^^^^^^^^^^^^^^^^
   |
   = note: `#[warn(unused_imports)]` (part of `#[warn(unused)]`) on by default

warning: `voxel-client` (lib) generated 1 warning (run `cargo fix --lib -p voxel-client` to apply 1 suggestion)
we were working on the sparse voxel octree's hyper greedy remesher's ability to back walk and create cubic n-gons to cut the quad count even further while still retaining materials and allowing for the subvoxel animation interpolation, the clouds system is supposed to have the fixes for this which we apply to the rest of the terrain rendering for accurate materials and increased performance
```

## What this ticket asks for

Read the turn, decide whether its work already exists in the project, and land what is
missing under this ticket. The ticket is not proof the work is done. It is proof the turn
is not forgotten.
