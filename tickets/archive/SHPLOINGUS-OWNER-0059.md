# SHPLOINGUS-OWNER-0059: error[E0277]: the trait bound `[f32; 3]: From<[i32; 3]>` is not satisfied

Status: open. Planning ticket for an owner turn that the family session archive held and
the family registers did not.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `SHPLOINGUS-OWNER-0059`, `C:\Users\ala\Documents\shploingus-clean` |
| 2. Owner instruction | the row `SHPLOINGUS-OWNER-0059` `owner_verbatim` field, byte for byte |
| 3. Governing clause | contract clauses 3, 16, 17, 41 and 45 |
| 4. Exact objective | keep this owner turn durable and actionable: carry its words, its session and its turn |
| 5. Scope | the turn's own project; no other project is widened by this ticket |
| 6. Acceptance gate | the authority row exists with this ticket id, a source, a date and two signatures |
| 7. Evidence | store `shploingus-clean-470ce661-1784-4373-a46f-366cfd85546b`, thread `62d5e768-a8ba-470f-aa1d-39662170c56a`, turn `seq 11`, at `2026-10-07T13:11:15Z` |

## The owner turn, in full

```
error[E0277]: the trait bound `[f32; 3]: From<[i32; 3]>` is not satisfied
   --> crates\voxel-client\src\scene.rs:222:93
    |
222 | ...                   voxel_mesh::Vertex { position: corners[3].into(), normal: n.into() },
    |                                                                                   ^^^^ the trait `From<[i32; 3]>` is not implemented for `[f32; 3]`
    |
    = help: the following other types implement trait `From<T>`:
              `[T; 1]` implements `From<(T,)>`
              `[T; 1]` implements `From<GenericArray<T, UInt<UTerm, B1>>>`
              `[T; 2]` implements `From<(T, T)>`
              `[T; 2]` implements `From<euclid::point::Point2D<T, U>>`
              `[T; 2]` implements `From<euclid::size::Size2D<T, U>>`
              `[T; 2]` implements `From<euclid::vector::Vector2D<T, U>>`
              `[T; 2]` implements `From<GenericArray<T, UInt<UInt<UTerm, B1>, B0>>>`
              `[f32; 2]` implements `From<zeno::geometry::Vector>`
            and 103 others
    = note: required for `[i32; 3]` to implement `Into<[f32; 3]>`
    = note: the full name for the type has been written to 'F:/shploingus-target\debug\deps\voxel_client-6af31d4ee8293cfe.long-type-17935877530393073077.txt'
    = note: consider using `--verbose` to print the full type name to the console

For more information about this error, try `rustc --explain E0277`.
warning: `voxel-client` (lib) generated 1 warning
error: could not compile `voxel-client` (lib) due to 12 previous errors; 1 warning emitted
PS C:\Users\ala\Documents\shploingus-clean>
```

## What this ticket asks for

Read the turn, decide whether its work already exists in the project, and land what is
missing under this ticket. The ticket is not proof the work is done. It is proof the turn
is not forgotten.
