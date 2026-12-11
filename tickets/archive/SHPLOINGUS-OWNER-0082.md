# SHPLOINGUS-OWNER-0082: Blocking waiting for file lock on build directory

Status: open. Planning ticket for an owner turn that the family session archive held and
the family registers did not.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `SHPLOINGUS-OWNER-0082`, `C:\Users\ala\Documents\shploingus-clean` |
| 2. Owner instruction | the row `SHPLOINGUS-OWNER-0082` `owner_verbatim` field, byte for byte |
| 3. Governing clause | contract clauses 3, 16, 17, 41 and 45 |
| 4. Exact objective | keep this owner turn durable and actionable: carry its words, its session and its turn |
| 5. Scope | the turn's own project; no other project is widened by this ticket |
| 6. Acceptance gate | the authority row exists with this ticket id, a source, a date and two signatures |
| 7. Evidence | store `shploingus-clean-470ce661-1784-4373-a46f-366cfd85546b`, thread `cd83eb35-d0dc-4318-9e5c-b2f28383d34d`, turn `seq 59`, at `2026-10-08T09:11:41Z` |

## The owner turn, in full

```
Blocking waiting for file lock on build directory
warning: output filename collision at F:/shploingus-target\debug\examples\surface_colours.exe
  |
  = note: the example target `surface-colours` in package `voxel-shapers v0.1.0 (C:\Users\ala\Documents\shploingus-clean\crates\voxel-shapers)` has the same output filename as the example target `surface-colours` in package `voxel-client v0.1.0 (C:\Users\ala\Documents\shploingus-clean\crates\voxel-client)`
  = note: this may become a hard error in the future; see <https://github.com/rust-lang/cargo/issues/6313>
  = help: consider changing their names to be unique or compiling them separately
warning: output filename collision at F:/shploingus-target\debug\examples\surface-colours.exe
  |
  = note: the example target `surface-colours` in package `voxel-shapers v0.1.0 (C:\Users\ala\Documents\shploingus-clean\crates\voxel-shapers)` has the same output filename as the example target `surface-colours` in package `voxel-client v0.1.0 (C:\Users\ala\Documents\shploingus-clean\crates\voxel-client)`
  = note: this may become a hard error in the future; see <https://github.com/rust-lang/cargo/issues/6313>
  = help: consider changing their names to be unique or compiling them separately
warning: output filename collision at F:/shploingus-target\debug\examples\surface_colours.pdb
  |
  = note: the example target `surface-colours` in package `voxel-shapers v0.1.0 (C:\Users\ala\Documents\shploingus-clean\crates\voxel-shapers)` has the same output filename as the example target `surface-colours` in package `voxel-client v0.1.0 (C:\Users\ala\Documents\shploingus-clean\crates\voxel-client)`
  = note: this may become a hard error in the future; see <https://github.com/rust-lang/cargo/issues/6313>
  = help: consider changing their names to be unique or compiling them separately
warning: associated function `synthetic_for_test` is never used
   --> crates\voxel-shapers\src\field_sampler.rs:502:19
    |
464 | impl FieldSpec {
    | -------------- associated function in this implementation
...
502 |     pub(crate) fn synthetic_for_test(
    |                   ^^^^^^^^^^^^^^^^^^
    |
    = note: `#[warn(dead_code)]` (part of `#[warn(unused)]`) on by default

warning: `voxel-shapers` (lib test) generated 1 warning
   Compiling voxel-client v0.1.0 (C:\Users\ala\Documents\shploingus-clean\crates\voxel-client)
warning: unused variable: `wireframe`
   --> crates\voxel-client\src\world.rs:606:9
    |
606 |         wireframe: bool,
    |         ^^^^^^^^^ help: if this is intentional, prefix it with an underscore: `_wireframe`
    |
    = note: `#[warn(unused_variables)]` (part of `#[warn(unused)]`) on by default

warning: `voxel-client` (lib) generated 1 warning (run `cargo fix --lib -p voxel-client` to apply 1 suggestion)
```

## What this ticket asks for

Read the turn, decide whether its work already exists in the project, and land what is
missing under this ticket. The ticket is not proof the work is done. It is proof the turn
is not forgotten.
