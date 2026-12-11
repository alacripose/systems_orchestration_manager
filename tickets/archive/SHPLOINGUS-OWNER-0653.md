# SHPLOINGUS-OWNER-0653: so records is the newer format right? why is it doing this? records is 0 for every frame while v

Status: open. Planning ticket for an owner turn that the family session archive held and
the family registers did not.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `SHPLOINGUS-OWNER-0653`, `C:\Users\ala\Documents\shploingus-clean` |
| 2. Owner instruction | the row `SHPLOINGUS-OWNER-0653` `owner_verbatim` field, byte for byte |
| 3. Governing clause | contract clauses 3, 16, 17, 41 and 45 |
| 4. Exact objective | keep this owner turn durable and actionable: carry its words, its session and its turn |
| 5. Scope | the turn's own project; no other project is widened by this ticket |
| 6. Acceptance gate | the authority row exists with this ticket id, a source, a date and two signatures |
| 7. Evidence | store `shploingus-clean-470ce661-1784-4373-a46f-366cfd85546b`, thread `6a16cfd2-3f53-476d-b260-48a8d8f8129f`, turn `seq 1454`, at `2026-10-26T02:56:24Z` |

## The owner turn, in full

```
so records is the newer format right? why is it doing this? records is 0 for every frame while vertices grows to thousands. So this build draws all terrain from the vertex path, not records! Interesting — perhaps the game is running with a "refine everything" config, or the mesh path switched entirely to vertices. That matches the user's "subvoxel region flips": terrain is refined geometry (bent quads), and the plane_axis fix matters exactly here.

So the digest on vertices is the right one, and the probe should be the nearest vertex to the eye projected... but vertices are dense (8104 near start). The probe: nearest vertex to the eye is likely directly below or a leaf.

Since records are 0, my ground branch never fires. Fix: choose the probe from vertices: the nearest vertex (that's a piece of surface in frame). Then radius 6 m covers a patch.

But careful: nearest vertex might be on the player's body/ghost. Bodies are appended... Vertex has chunk and body vertices have chunk = the body's own origin entry. Fine.

Also with an eye 19.6 m up, nearest vertex is ~18 m below (ground) or a leaf 3 m away. Either is a valid surface. For the flip we want the ground visible in the lower part of the screen; nearest vertex below the eye is most likely the ground directly under.

Implement: if ground (records) is None, choose the nearest vertex below the eye (world y < eye.y) to break ties toward ground rather than a leaf above. Then probe = that world point.

Then re-run.

Note also: the fact that records is 0 everywhere means every terrain face is refined into triangles in this build — that's a big performance/architectural fact but not this pass's target.

Let me implement the vertex fallback now (removing the debug print afterwards, or keep behind env — keep, it's useful and gated). 
Can you fix that?
```

## What this ticket asks for

Read the turn, decide whether its work already exists in the project, and land what is
missing under this ticket. The ticket is not proof the work is done. It is proof the turn
is not forgotten.
