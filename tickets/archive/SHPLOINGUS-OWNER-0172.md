# SHPLOINGUS-OWNER-0172: Compiling shploingus v0.1.0 (C:\Users\ala\Documents\shploingus-clean\crates\shploingus)

Status: open. Planning ticket for an owner turn that the family session archive held and
the family registers did not.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `SHPLOINGUS-OWNER-0172`, `C:\Users\ala\Documents\shploingus-clean` |
| 2. Owner instruction | the row `SHPLOINGUS-OWNER-0172` `owner_verbatim` field, byte for byte |
| 3. Governing clause | contract clauses 3, 16, 17, 41 and 45 |
| 4. Exact objective | keep this owner turn durable and actionable: carry its words, its session and its turn |
| 5. Scope | the turn's own project; no other project is widened by this ticket |
| 6. Acceptance gate | the authority row exists with this ticket id, a source, a date and two signatures |
| 7. Evidence | store `shploingus-clean-470ce661-1784-4373-a46f-366cfd85546b`, thread `0ca4a89d-6d9a-473c-a9ae-c1a2b144d464`, turn `seq 240`, at `2026-10-09T13:43:34Z` |

## The owner turn, in full

```
Compiling shploingus v0.1.0 (C:\Users\ala\Documents\shploingus-clean\crates\shploingus)
error[E0308]: mismatched types
    --> crates\shploingus\src\main.rs:1079:38
     |
1079 |             graphics.world.write_sky(&table);
     |                            --------- ^^^^^^ expected `&[LinearRgb]`, found `&(Vec<LinearRgb>, f64)`
     |                            |
     |                            arguments to this method are incorrect
     |
     = note: expected reference `&[LinearRgb]`
                found reference `&(Vec<LinearRgb>, f64)`
note: method defined here
    --> crates\voxel-client\src\world.rs:726:12
     |
 726 |     pub fn write_sky(&self, table: &[LinearRgb]) -> Option<()> {
     |            ^^^^^^^^^

For more information about this error, try `rustc --explain E0308`.
error: could not compile `shploingus` (bin "shploingus") due to 1 previous error
PS C:\Users\ala\Documents\shploingus-clean>
```

## What this ticket asks for

Read the turn, decide whether its work already exists in the project, and land what is
missing under this ticket. The ticket is not proof the work is done. It is proof the turn
is not forgotten.
