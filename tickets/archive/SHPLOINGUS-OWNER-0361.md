# SHPLOINGUS-OWNER-0361: error[E0425]: cannot find value `cloud_fade` in this scope

Status: open. Planning ticket for an owner turn that the family session archive held and
the family registers did not.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `SHPLOINGUS-OWNER-0361`, `C:\Users\ala\Documents\shploingus-clean` |
| 2. Owner instruction | the row `SHPLOINGUS-OWNER-0361` `owner_verbatim` field, byte for byte |
| 3. Governing clause | contract clauses 3, 16, 17, 41 and 45 |
| 4. Exact objective | keep this owner turn durable and actionable: carry its words, its session and its turn |
| 5. Scope | the turn's own project; no other project is widened by this ticket |
| 6. Acceptance gate | the authority row exists with this ticket id, a source, a date and two signatures |
| 7. Evidence | store `shploingus-clean-470ce661-1784-4373-a46f-366cfd85546b`, thread `7272fcb1-e4d1-43b8-b422-5d8ba39e5f2c`, turn `seq 812`, at `2026-10-15T03:55:30Z` |

## The owner turn, in full

```
error[E0425]: cannot find value `cloud_fade` in this scope
   --> crates\voxel-client\src\world.rs:816:13
    |
144 |     cloud_fade: f32,
    |     ---------- a field by that name exists in `Self`
...
816 |             cloud_fade,
    |             ^^^^^^^^^^
...
897 |     pub fn cloud_fade(&self) -> f32 {
    |            ---------- a method by that name is available on `Self` here

error[E0425]: cannot find value `record_count` in this scope
    --> crates\voxel-client\src\world.rs:1350:41
     |
1350 |                 pass.draw(0..scan_count(record_count), 0..1);
     |                                         ^^^^^^^^^^^^ not found in this scope

error[E0425]: cannot find function `scan_count` in this scope
    --> crates\voxel-client\src\world.rs:1350:30
     |
1350 |                 pass.draw(0..scan_count(record_count), 0..1);
     |                              ^^^^^^^^^^ not found in this scope

For more information about this error, try `rustc --explain E0425`.
```

## What this ticket asks for

Read the turn, decide whether its work already exists in the project, and land what is
missing under this ticket. The ticket is not proof the work is done. It is proof the turn
is not forgotten.
