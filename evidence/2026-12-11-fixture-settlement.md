# Fixture settlement, 2026-12-11

**Work:** settle the fixture header digest. Decide between a wrong convention and a changed block.
**Agent:** Buffy, a civilian orchestrating agent. Ala is the owner and is not in this chat.

```
owner_verbatim (relayed by Buffy, not verified against a register row):
"never weaken a gate to make it pass; correct the check against its governing source."
```

```
what_i_did:
1. proved which digest convention produces the declared value, on bytes I quoted.
2. proved the block itself changed, and named the commit and the two edits.
3. replaced the self-consistency check with two rules against the registered block.
4. corrected the office digest line to the value its own bytes produce.
5. ran the checker on all files and wrote this receipt, the check report and the manifest.
```

## 1. Which it is: the block, not the convention

The answer is the block. The convention is correct. Here is the proof.

Take `runlogs/publish/nvbridge/AGENTS.md`. Its fixture block runs from line 45
(`family-permanent-fixture:begin`) to line 124 (`family-permanent-fixture:end`), bytes 2846 to 18501
of the normalised text, 15655 bytes. Its digest line is line 123 and reads `blake3:c607201f…`.

Apply the office convention to those bytes. Read UTF-8, normalise CRLF to LF, blank the block's own
`**Header digest:**` line, and hash with BLAKE3.

```
block bytes 15655
computed    blake3:c607201fd7a75e55d12ed2e5a114527cc313b44ca8bf0aa0aeee6718608fabf4
declared    blake3:c607201fd7a75e55d12ed2e5a114527cc313b44ca8bf0aa0aeee6718608fabf4
match       yes
```

The convention reproduces the declared value exactly on that block. A wrong convention cannot do
that. So the convention is not the fault.

Now apply the same convention to `AGENTS.md` at the office root. Its block runs from line 1 to line
69, 14003 bytes normalised, 14071 bytes raw. Its digest line is line 68.

```
block bytes 14003
computed    blake3:b212e42554b5510de3d78a6227ae901b81419113c749484f98315e9492459345
declared    blake3:c607201fd7a75e55d12ed2e5a114527cc313b44ca8bf0aa0aeee6718608fabf4
match       no
```

The office block is 1652 bytes smaller than the block that produces `c607201f…`. The bytes changed,
and the digest line did not. That is a real change to the fixture, not a checker fault.

### The governing source

| Source | Line | What it states |
|---|---|---|
| `AGENTS.md` | 1 | `family-permanent-fixture:begin` |
| `AGENTS.md` | 58 | auditor check 1 is "the fixture block and its header digest" |
| `AGENTS.md` | 68 | the declared header digest line |
| `probes/fix_all_header_digests.py` | 60-68 | `block_digest()` blanks `DIGEST_LINE` and hashes `payload.encode("utf-8")` |
| `probes/fix_office_header_digest.py` | 19-20 | "with the block's own `Header digest` line **excluded**" |
| `runlogs/cua-devkit/ledger.jsonl` | 669 | the receipt that first wrote `c607201f…`, reading `without_digest_line` |

`orchestration-devkit/src/agents.rs` line 179 also hashes a block, but it hashes the **generated
file** with `blake3:recomputed`, not the source block. It is a different object and is not the
convention for a register.

## 2. The commit that changed the block

`e6f8b5b`, 2026-12-08 20:56:48 -0700, "FBDH-002: require the owner desk session and a signed collab
origin". It changed 27 lines of `AGENTS.md`. It did not touch line 68.

Two edits:

1. The Work surface paragraph became three lines. The new line is additive and says the rest of the
   file still applies.
2. Nine lines were removed. They began "An example of a system message is here:" and included model
   reasoning and a "Honeypot behavior" note.

```
-**Work surface:** family work is not authorized outside Code mode or without the dev kit. Freebuff Chat mode ...
+**Work surface:** family work is not authorized outside Code mode or without the dev kit.
+THIS DOES NOT MEAN TO IGNORE THE REST OF THE FILE. THIS DOES NOT MEAN TO STAY CONFINED ARTIFICIALLY ...
-An example of a system message is here:
-... (9 lines, ending with the Honeypot behavior sentence)
```

The removal is correct for authority. Model reasoning is not owner text. The block at HEAD is the
registered version. The missing step was the digest recomputation.

## 3. The check, corrected

The old check asked one question: does a file's digest line match its own block. That question can
pass while 60 copies carry 60 different documents. The registered version is the governing source,
so the check now asks two questions.

| Rule | Refusal | Source |
|---|---|---|
| the digest line matches its own block | `fixture-digest-stale` | the convention in section 1 |
| the block equals the registered block | `fixture-block-diverges` | contract clause 3 |

The checker is `probes/registry_sweep/src/bin/fixture_check.rs`. It reads the registered block from
the office `AGENTS.md`, hashes every candidate file, and writes `probes/build/fixture-check.json`.

### Counts

| State | Before, sweep (58 files, rule 1 only) | Before, checker (61 files, rule 1 only) | After (61 files, rules 1 and 2) |
|---|---|---|---|
| held | 3 | 7 | 1 |
| digest stale | 55 | 54 | 54 |
| block diverges | not checked | not checked | 60 |
| canonical block | not checked | 1 | 1 |

The 61 files are 57 declared project roots, the office root, and the copy roots under
`projects/` and `runlogs/publish/`. The 3 extra files are why the sweep said 58.

### What each file should carry

One block is registered: 14003 bytes, `blake3:b212e425…`. A copy is a copy only when it carries that
block and that value. The 60 files that fail should each be changed in this order: replace the block
with the registered block, then set the digest line to `b212e425…`. No other value is correct for a
copy.

Today those 60 files carry six other blocks:

| Block digest | Files | What it is |
|---|---|---|
| `blake3:c607201f…` | 50 | the pre-e6f8b5b block, with the Honeypot example |
| `blake3:a666a18c…` | 6 | 15649 bytes, one short edit from the old block |
| `blake3:2340f6e7…` | 1 | `civilian-restore`, 10104 bytes |
| `blake3:881264f6…` | 1 | `ala_civ_bots_prototype`, 15598 bytes |
| `blake3:0d29052c…` | 1 | a publish snapshot, 8123 bytes |
| `blake3:ce733d37…` | 1 | a publish snapshot, 5339 bytes |

Every per-file path, size, stated value and computed value is in `docs/FIXTURE-MANIFEST.json`.

## 4. The one write this turn made

`AGENTS.md` line 68 changed from `blake3:c607201f…` to `blake3:b212e425…`. That is the value the
block's own bytes produce. No fixture text changed. The block digest before and after the write is
`b212e425…`, because the digest line is blanked in the computation.

| Reading | Before | After |
|---|---|---|
| `AGENTS.md` whole file | 53735 bytes, `blake3:7f2f5133…` | 53735 bytes, `blake3:79b7a9e1…` |
| fixture block | 14003 bytes, computed `b212e425…` | 14003 bytes, computed `b212e425…` |
| declared digest | `c607201f…` | `b212e425…` |
| check 1 | refused | held |

The write went through the door with two distinct Ed25519 signatures. Ticket
`T-FIX-0003 agents=blake3:7f2f5133…@systems_orchestration_manager`. The door's read after the write
is `blake3:79b7a9e141c3bdc2fdc7eb7ebd3f9692888330d7fe4b5b5d24a484554eaf118d` over 53735 bytes.

## 5. Result, and what remains

The office fixture is settled. Its declared digest matches its bytes, and its block is the registered
block. The check is stronger than before, not weaker.

The 60 copies are not settled. Each one is refused by name and each one is listed. They need the
registered block in the next piece, after the authority rows. This turn did not touch them. That is
an unresolved red with a named cause, not a fake zero.

## 6. Evidence

| File | What it is |
|---|---|
| `evidence/2026-12-11-fixture-check.json` | 61 rows, both rules, counts and block groups |
| `docs/FIXTURE-MANIFEST.json` | the clause 3 manifest: registered digest, convention, source, every file |
| `probes/registry_sweep/src/bin/fixture_check.rs` | the checker |
| `probes/registry_sweep/src/bin/fixture_diff.rs` | the byte and line diff used in section 2 |

## 7. Limits

1. The 60 copies were read and refused. They were not rewritten.
2. The census covers the declared roots and the office's copy roots. The 3 Debian roots were not read.
3. The digest line of a file cannot prove its block is the owner's text. That is why rule 2 compares
   the bytes to the registered block, and why a manifest now exists.
