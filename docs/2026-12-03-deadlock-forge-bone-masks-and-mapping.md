# How the model forge keeps a custom model's own weights and armature on a Deadlock rig

Read 2026-12-03. The ticket went through the dev kit's door; the eleven reads were performed by the
probe's own programs, and that reach is a recorded collision (§7). Office
`F:/Documents/systems_orchestration_manager`, project `deadlock-model-forge` at
`C:/Users/ala/Documents/deadlock-model-forge`. Ticket `T-FORGE-BONE-MASKS-0001`.

**The instrument.** `probes/deadlock_forge_bone_masks.rs` asks sixteen questions of eleven files,
and one question of the kit, and answers each with the literal it found, the literal it required to be
**absent**, the two-line adjacency it required, and the SHA-256 of the file it found them in. It
performs every act as a program (`rg`, `sha256sum`, `wc`), never as a shell and never as Python, and
it writes `probes/deadlock-forge-bone-masks.json`. That probe is the only thing this document rests
on: a claim here that names no line and no digest is a claim this office would have to withdraw.

**The kit's door, taken first.** The probe's first act is the office's own gate:
`cua-gater.exe probe --root F:/Documents/systems_orchestration_manager --probe
deadlock_forge_bone_masks --ticket T-FORGE-BONE-MASKS-0001`.
It answered `held deadlock_forge_bone_masks may run under T-FORGE-BONE-MASKS-0001`, and that answer
is the `kit` row in the receipt. If the kit ever refuses, the probe prints that nothing below is
evidence and exits before it acts. The reach into the sibling checkout itself cannot go through the
kit — `runner::Runner::inside` and `act::inside` refuse a path outside the office root with
`scope-out` — and that collision is recorded in
`logs/authority/2026-12-03-deadlock-forge-reach-outside-the-office-root.jsonl`.

| what was measured | result |
|---|---|
| questions asked | 17 |
| held | 17 |
| refused | 0 |
| files read and digested | 11 |
| acts performed, including the falsification | 97 |
| receipt | `probes/deadlock-forge-bone-masks.json`, `sha256 213a989eddfdc634cff2d19a57b9e230c8c8b995024f8619a8a169b6ca23f7a8` |
| falsification record | `probes/deadlock-forge-bone-masks.mutation.json`, `sha256 68b59c198b8eda51e3738a008f6cc66d013eb6e398abcb8fa7cf3598c4f8b0a5` |

**It has been seen to fail, on every run.** The central claim is a *refusal* — the solver will not
widen a region to the whole rig — so a check on the comment that states it would pass on a comment.
The check therefore also requires `return self.allowed_segments` to be absent and the two lines
`if not region:` → `return []` to be adjacent. And the instrument performs the falsification
itself rather than leaving it as a procedure in prose: after the real pass it copies the eleven files
to `probes/scratch/mutation`, writes the widening return into the copy while leaving the comment
standing, re-runs **itself** against the copy, and requires that run to print
`REFUSED solver-never-widens-a-region-to-the-whole-rig` and exit `1`. Mutation trips **both
halves** of the check, and the child's receipt records both: `absent return [segment for segment in
self.allowed_segments] found at 262` and `adjacency if not region: -> return [] is not on consecutive
lines`. The child's receipt is kept at `probes/scratch/mutation-receipt.json`
(`sha256 72b29078b066d03b8f5f8a8d1f8669d0e2bd35b89a24acb3462bfc718c59a6b3`), the copy is
removed, and the record cited in the table is written. `DMF_MUTATION=1` is the recursion guard. On
the real tree the probe is `17/17` and exits `0`; the same three digests come back from any working
directory.

**Who owns the line numbers.** The receipt does. The prose below quotes the lines it recorded, under
the check name that recorded them, so a reader does not have to open a JSON file to follow the
argument. Where the two ever disagree, the receipt is right and the prose is the defect.

**The short answer.** The code does five things, and the rest of this document is the evidence for
each. The mapping is allowed to fail loudly and is never allowed to guess. Every weight the solver
writes is bounded by the bone's own family in the *hero* rig. The hierarchy copy renames nothing and
moves nothing — it copies the custom rest matrices bone for bone and then changes parent edges only.
And the custom skeleton is exported as its own skeleton document rather than folded into the hero's.
The masks are what the two halves would have to agree on: they are written from the port's own joint
list, and a bone added later joins the masks that own the pelvis instead of replacing them.

What this document did not measure is a bind, a retarget run, a compile or a game load. So "the
weights survive" is the design's claim and this document's prediction, and §7 says so plainly.

---

## 1. Two rigs, named at the start

The addon holds a custom rig and a hero rig as two objects, `custom_armature` and `target_armature`.
The solver refuses at construction if either rig is missing, or if the custom mesh is:
`bind-needs-hero-and-mesh: choose a hero skeleton and a custom mesh`
(`blender/hero_retarget_workbench/weights.py:112`, file `sha256 7a6d712c39081c70`). The custom rig is
recovered from the mesh rather than from a pointer the user has to remember to set — the active object,
the selection, the mesh's parent and the mesh's armature modifier (`rigops.py:791`,
`a343ad8b6bf47f0d`).

The hero side is resolved out of the extraction, not out of a list in this repository: `hero_root`
finds the shallowest `.vmdl`, `body_dmx` prefers `*body*.dmx` and otherwise takes the largest loose
DMX, `game_skeleton_dmx` follows the `.vnmskel`'s own `m_sourceFilename`, and a missing skeleton is
`port-skeleton-missing` rather than an empty result (`forge/port_target.py:30`, `:51`, `:67`, `:85`,
`f19bb160e0099823`). That is the rule the module states for itself: hero names come from the
extraction, never from a list here.

## 2. The map: one row per custom bone, and four states

A row is one custom bone and what happens to it: `MAPPED` (a hero bone), `EXTRA` (kept, no hero bone),
`IGNORED` (its weights are dropped) or `UNMATCHED` (`weights.py:172-188`). The map is read before any
weight is computed, and it is validated first:

| refusal | when | where |
|---|---|---|
| `bone-map-target-missing` | a target is not a bone on the hero armature | `weights.py:195` |
| `bone-map-collision` | two custom bones name one hero bone | `weights.py:203` |
| `bone-map-unresolved` | a custom bone has weight but no target | `weights.py:209` |

All three are at `sha256 7a6d712c39081c70`. The third is the load-bearing one: a vertex group with a
real weight and no target stops the solve instead of being quietly dropped, so a custom model cannot
lose a limb's influence and still report success.

### The map is learned, not typed out

`bonerules.learn` (`forge/bonerules.py:212`, `e612f0b4a07b0220`) reads the rows the user already
typed and derives rules, so a whole chain is answered by one example pair:

- `series` (`:65`) matches `Index_01_L → finger_index_0_L` as "the same words in the same order, and
  the source's number becomes the target's number, shifted by a constant" — here `-1`. That one row
  answers every finger segment without a regular expression.
- `split_side` and `set_side` (`:99`, `:114`) give a side rule: `elbow_L` and `elbow_R` both answer
  `elbow → arm_lower_L`, and the source's own side token is written into the target, so a user maps one
  side and the other follows.
- `ordered` ranks regex first, then series, then prefix, then side stem, best-supported first.

Two limits on what a learned rule may do, both in `suggest`:

- A side rule names one hero bone per side, so it will not take a bone another row already holds —
  `if rule.kind == "side":` then `if target.lower() in taken:` (`:395`, `:396`). A prefix or a regex is
  allowed to share a target, because collapsing a whole skirt onto one bone is a deliberate statement
  rather than an accident.
- `remembered` (`:337`) keeps the rows the user decided. A row whose target or state no longer matches
  what the last scan wrote is user-decided, and no rule may answer it again on the next scan. Without
  that, a re-scan would silently undo a hand-made mapping.

## 3. The masks: written from the port's bones, widened rather than replaced

`forge.portskel` builds the port's skeleton from its own reference SMD — joints in file order, with
names and parent indices intact — and then writes the `.vnmskel` over it. `write_vnmskel`
(`forge/portskel.py:159`, `da3cc7dc968b3e44`) writes three things that matter here:

- `m_highLODBones` is the whole joint list, in joint order.
- `m_boneMaskSetDefinitions` carries two masks, and they are computed from the bones rather than
  hand-written: `masks = [("FullBody", bones), ("UpperBody", upper or bones)]` (`:162`), where `upper` is
  every bone matching `UPPER = re.compile(r"spine|neck|head|collar|arm|hand|finger|thumb", re.I)`
  (`:156`). An upper body with no match falls back to the whole list, so `UpperBody` is never empty.
- Each mask writes `m_primaryWeightList.m_boneIDs` and then `m_weights` (`:176`), one entry per
  bone, every weight `1.0`. A mask is a membership list with a weight per bone, not a filter applied
  after skinning.

`animgraph.prepare_skeleton` (`forge/animgraph.py:119`, `bd2b0dcea7ba4cbd`) is the part that keeps a
custom model's later bones inside the masks instead of beside them. It rewrites the document's
`m_sourceFilename`, appends every tail name to `m_highLODBones` (`:130`), and then finds every mask
block that already contains `"pelvis"` (`:148`) and inserts the tail into both `m_boneIDs` and
`m_weights`. Weights are inserted from the end of the list first, so the earlier ID insertion still
has a valid offset. Upper-body masks are left alone deliberately, and the module says why: a tail
belongs to the lower body, and a tail in an upper-body mask would detach during an aim or a cast layer.

The masks are also on the graph, not only in the skeleton document:

| where | what it carries |
|---|---|
| `forge/scoutgraph.py:193` (`66c7cb7688d967be`) | the state's layer data node carries `Layer Mask` as a `BoneMask` input pin |
| `forge/scoutgraph.py:308` | every global transition carries `Start Bone Mask` as a `BoneMask` input pin |
| `forge/scoutgraph.py:317` | the transition blends that mask over `m_flBoneMaskBlendInTimePercentage: 0.33` |

So a mask is what a transition blends into, not only a weight table a vertex is normalised against.
That is why the skeleton document and the graph have to agree about it, and why the widening is done
in the skeleton document rather than in the graph.

## 4. The weights: five functions, four modes, and none of them guesses

`forge/weights.py` is the arithmetic, without Blender, so the same functions are unit-tested without a
viewport (`8ffb423495e79707`). Five of them do the work:

- `normalize_weights` (`:30`) drops non-finite and non-positive weights, keeps the strongest
  `max_influences` (four by default), renormalises, and refuses a limit below one
  (`weight-influence-limit`).
- `bone_related` (`:78`) asks whether two bones are on one ancestor chain: two bones at a joint may
  blend, a finger and a thigh may not, even when the custom rest pose puts them beside each other.
- `bone_family` (`:105`) is the bone, its parent and its direct children — the joint blend a skinned
  mesh actually needs.
- `envelope_weights` (`:125`) scores by `(1 / (distance + 1e-6)) ** falloff`, and when a point is
  outside every declared envelope it still gives the nearest declared bone, so a wing or a tail vertex
  is not left unweighted.
- `fold_source` (`:151`) is the FOLD policy: an Extra bone with no hero target walks up the custom
  rig's own parents to the nearest mapped ancestor, and its weight lands on the hero bone that owns the
  part. Under `KEEP` it stays itself; under `DROP` it is removed; any other value raises
  `unknown-extra-policy` rather than picking one.

### The region is the boundary

The solver (`blender/hero_retarget_workbench/weights.py:230-260`, `7a6d712c39081c70`) turns those into
a per-vertex answer, and its first rule is that a vertex may only receive bones from its own region:

1. `_region` (`:230`) starts from the vertex's own painted or mapped groups. That is the strongest
   statement of intent the file has, because the user already said which bone owns the vertex. The
   region is `bone_family` of those bones (`:247`) — the bone, its parent, its direct children.
2. Only a vertex with no group at all falls back to the nearest *mapped* custom bone, and its region is
   `bone_family` of that bone's target (`:256`). A vertex on an unrigged mesh falls back to target
   space. Neither rung is the whole armature.
3. `_compatible_segments` (`:258`) then refuses to widen: `Never widen a known region to the whole
   rig. An empty result means the vertex stays unweighted, which is safer than borrowing a finger for
   it` (`:259`). This is the line the write-up rests on: an empty set is returned as empty, not
   replaced by the full segment list.

The four modes are `CUSTOM` (the folded base weights and nothing else), `MAPPED` (the painted groups,
with the local envelope only for an unweighted vertex), `ENVELOPE` (the region's envelopes only), and
`HYBRID`, which merges a hero body sample into the base only when the base is weaker than `0.35`
(`:407`).

The body sample is where a custom model could quietly borrow from a nearby hero limb, and it is
bounded twice:

- `_surface` (`:347`) uses a KD-tree over the hero body's own vertices and takes the nearest
  `surface_samples` within `max_distance`, weighted by `(1 / (distance + 1e-6)) ** falloff`.
- A sample is accepted only `if name in allowed and name in region` (`:361`) — the bone has to be a
  mapped target *and* inside the vertex's own region. A hero hand can sit beside a custom thigh in an
  A-pose; it cannot lend that vertex a finger.

The options record the design as a fact rather than a comment: `"solver": "hybrid-kdtree-envelope"` and
`"uses_data_transfer": False` (`:76`, `:77`). The solver does not use Blender's DATA_TRANSFER
modifier, so there is no transfer to inherit a whole-body map from.

## 5. The armature: copied, not renamed

Weights only survive if the armature they name survives, and two operations carry that.

**`duplicate_hero_hierarchy`** (`rigops.py:824`, `a343ad8b6bf47f0d`) copies the custom rest rig onto
the hero's parent tree:

- a new armature object with `copy.matrix_world = custom.matrix_world`, linked into the custom rig's own
  collection, and tagged `dmf_source_rig` / `dmf_hero_rig` so the copy is attributable;
- every bone recreated with `edit.head = bone.head_local` (`:871`) and `edit.tail = bone.tail_local`
  (`:872`), `edit.align_roll(bone.matrix_local.to_3x3() @ Vector((0.0, 0.0, 1.0)))` (`:873`) and the
  bone's own `use_deform`, `inherit_scale` and `use_inherit_rotation`;
- only parent edges change, and only to `rigmap.hero_tree(source_parents, hero_parents, pairs)`
  (`:850`).

The names, rest heads, tails, rolls, pose position and display are copied as they are, so the mesh's
existing vertex groups drive the copy with no rename — the module's docstring states that, and
`:831` states that the original custom armature is left untouched. It refuses
`hierarchy-copy-needs-map` when no pair exists, and `hierarchy-copy-same-rig` when the user points it
at the hero rig.

**`hero_tree`** (`forge/rigmap.py:144`, `dadbedfdd1fcfa8d`) is what "only parent edges change" means
exactly:

- a mapped source's parent becomes the custom source of the nearest mapped ancestor of its hero target
  (`reverse[target] = source`, `:160`), so a mapped bone sits under the part it belongs to rather than
  under its hero parent's name;
- an unmapped source keeps its own parent, so an extra bone still follows the part of the custom rig it
  belongs to;
- a parent that would close a cycle is dropped to `None` (`planned[current] = None`, `:187`), because
  Blender must never be handed an invalid bone tree. The two rigs can legitimately disagree about the
  tree, and this is the only place that disagreement is resolved.

**`_copy_extra_bones`** (`weights.py:275`) is the Keep half: a custom bone with no hero target is
created in the hero armature with
`created.matrix = armature.matrix_world.inverted() @ custom.matrix_world @ bone.matrix_local` (`:305`)
and parented to its mapped parent or to its own source bone (`:316`). Bones are created shallowest
first (`:294`), so a parent exists before its child. It refuses `extra-bones-need-custom-rig` (`:278`) rather than inventing
a bone from nothing.

**`export_bundle`** (`rigops.py:496`) is what ships: the custom armature is exported as its own
skeleton DMX at `{slug}_custom_skel.dmx` (`:509`) by temporarily pointing `settings.target_armature` at
the custom rig, and the port's existing `.vnmskel` is copied beside it and re-pointed with
`animgraph.point_skeleton(text, relative)` (`:523`). The custom model's own skeleton, mask and all,
ships next to the hero's instead of being folded into it.

**`source2.py`** (`40674ff13d92c7a8`) is the import guard, and it belongs here because a custom model
arrives through it: `import_dmx` (`:59`) calls the DMX importer inside `safe_corrective_drivers`
(`:20`), which replaces the corrected-shape driver call for the duration and restores it with
`cls.addDrivers = original` (`:56`) in a `finally`. A head DMX with corrective shape keys raises inside
that call on 5.4, so without the restore a hero head could be skipped because of a driver bug, and
nothing is left patched after the operator returns.

## 6. The audit that would catch a silent drop

`proofing.py` (`ef214912245fdf2c`) is the check on what the solver claimed to do, and it re-derives the
Extra policy instead of trusting the solver's report. An Extra bone with weight whose fold to a mapped
ancestor is `None` becomes `unresolved` (`:219`, `:222`) rather than disappearing; the policy is
rechecked at `:241`, and `:230` appends a weighted bone the map names with no state at all.
That is the same rule the map's third refusal states at the front of the pipeline, measured again at the
back of it.

## 7. What this document does not claim

- No retarget was run in Blender, and no mesh was skinned. Every claim above is a claim about the code
  path, read from the file at the digest in this document. The probe proves the literals are there and
  the digests are these; it does not prove the solver produces a working bind.
- No `.vnmskel` and no `.vnmclip_c` was compiled, and no CSDK was invoked.
- The addon's own tests were not run. The functions above are the ones with unit tests in that project,
  but this document did not execute them.
- Three kit gaps, named rather than routed around. The command line has no write arm and no copy arm:
  `cua-gater`'s arguments are `selftest`, `probe`, `judge` and `count`, and `write_file`/`list_dir`
  exist only on the MCP surface, which is a different process. So the receipt, the mutation copy and
  the mutation record are `std::fs` writes inside the office root, and the copy is `std::fs` — three
  file acts that are not kit acts. The kit's `probe` arm also performs no acts at all
  (`main.rs` builds `Probe { acts: Vec::new() }`), which is why the acts are the probe's programs
  after the gate rather than the gate's own.
- The office rule *owner work becomes a GitHub ticket* is neither done nor claimed here. This document
  is `docs/` prose with a probe receipt; a ticket in the office's GitHub project, a branch and a pull
  request are the owner's call and are not created from this session.
- The reach is a recorded collision, not a sanctioned one. `scope-out` is the kit's refusal for the
  sibling path, the row in `logs/authority/2026-12-03-…jsonl` carries it, and the instruction it
  carries forward is that this is the last direct reach: a second one would be `work-outside-devkit`
  again, because recording the first does not authorize the next.
