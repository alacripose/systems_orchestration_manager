# SHPLOINGUS-OWNER-0145: error: this file contains an unclosed delimiter

Status: open. Planning ticket for an owner turn that the family session archive held and
the family registers did not.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `SHPLOINGUS-OWNER-0145`, `C:\Users\ala\Documents\shploingus-clean` |
| 2. Owner instruction | the row `SHPLOINGUS-OWNER-0145` `owner_verbatim` field, byte for byte |
| 3. Governing clause | contract clauses 3, 16, 17, 41 and 45 |
| 4. Exact objective | keep this owner turn durable and actionable: carry its words, its session and its turn |
| 5. Scope | the turn's own project; no other project is widened by this ticket |
| 6. Acceptance gate | the authority row exists with this ticket id, a source, a date and two signatures |
| 7. Evidence | store `shploingus-clean-470ce661-1784-4373-a46f-366cfd85546b`, thread `2ace4384-b067-4ec0-899a-0312d49176e2`, turn `seq 185`, at `2026-10-08T23:48:31Z` |

## The owner turn, in full

```
error: this file contains an unclosed delimiter
   --> crates\voxel-client\src\quad.rs:155:32
    |
 78 | impl QuadRecord {
    |                 - unclosed delimiter
...
152 |     pub fn bytes(records: &[QuadRecord]) -> Vec<u8> {
    |                                                     - unclosed delimiter
153 |         let mut out = Vec::with_capacity(records.len() * Self::SIZE as usize);
154 |         for r in records {
    |                          - unclosed delimiter
155 |             r.write(&mut out);
    |                               ^

error: could not compile `voxel-client` (lib) due to 1 previous error
PS C:\Users\ala\Documents\shploingus-clean>
```

## What this ticket asks for

Read the turn, decide whether its work already exists in the project, and land what is
missing under this ticket. The ticket is not proof the work is done. It is proof the turn
is not forgotten.
