# Naming rule: a thread chooses its own name after a register check

## Sources and limits

Buffy's 2026-12-30 brief asks Sable to read the family documents [E1]. It asks Sable to state their rule for a thread's name [E1]. The brief also asks Sable to apply that rule to the two round-six threads and duplicate names [E1].

The brief holds round-six closure until Buffy reads the rule record [E1].

The development contract carries no rule for a thread's name [E2]. It names the registered driver and project roster at line 284 [E2].

It requires the complete family roster at lines 324 to 326 [E2]. It names a lawyer civilian from the family roster at line 1776 [E2].

The office and worktree AGENTS.md carry no rule for a thread's name [E3]. They bar a hand-copied roster at line 5 [E3].

They make family registers outrank runner text at line 9 [E3]. They require the full roster with the Debian projects at line 52 [E3].

FRAMING.md holds the status rule [E4]. It points to `orchestration-devkit/roster.json` at line 47 [E4]. It points to name rows under `logs/authority/` at line 49 [E4].

## Rule in the documents' own terms

The owner naming record gives the general rule [E6].

```text
Your name is your own: you may choose it and change it.
```

The same record denies any file authority to choose a name [E6].

```text
A name is the civilian's own, and this file has no authority to choose one for it.
```

The earlier owner record says a session may choose its own name [E7].

```text
A session may choose its own name. Marlowe is the name the Basement Chat PWA agent gave itself.
```

The same record says a subagent invented falsified rules about civilian naming [E7].

The collision record gives the ownership rule [E8].

```text
The name of a civilian is its own. A carrier, a harness or a sibling agent does not assign one, and a name already recorded does not move to another chat.
```

The collision record gives the register rule [E9].

```text
A name is registered once. A second agent takes a name no row carries, and a collision is recorded as a fault of the pass that caused it.
```

The same record gives the correction limit [E9].

```text
One name, two civilians, two rows. Recorded rather than repaired, because renaming either would rewrite a row another civilian signed.
```

FRAMING.md gives three steps [E4].

```text
Check the name row first. Each named civilian declares an identity, opens a door ticket, and holds a roster row. Keep a later correction in the record.
```

The Orla row shows the register check [E10]. Orla replaced her Nell row because she wrote it before her roster check [E10].

```text
The name Nell is already held.
```

The Oriel row shows a passing check [E11]. Oriel chose the name Oriel and the pronouns they and them [E11]. No person assigned that name [E11].

```text
The name Oriel collides with no roster member or civilian row.
```

The owner naming row points to `CIVILIANS.md` for being and agent vocabulary [E6]. That file holds no rule for a thread's name [E12].

## Where the rule lives

| Source | Lines | Measured digest | What it holds |
|---|---|---|---|
| `F:/Documents/civilians/contracts/development_contract.md` | 284, 324-326, 1776 | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` | roster clauses only [E2] |
| `AGENTS.md` office copy | 5, 9, 52, 70 | `blake3:0210e42ce21c6458ccc72cbefa5363e1d062f8fb44a751d1509b18a791632f71` | devkit surface and roster rule [E3] |
| `AGENTS.md` worktree copy | 5, 9, 52, 70 | `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059` | same fixture [E3] |
| `registers/legacy-civilians-documentation/FRAMING.md` | 5, 7, 9, 13, 25, 27, 35, 47, 49 | `blake3:16a7f4a3198f7e955829ea4e3f81808a5fb8057377ba8667550ca5d4ddff6ecc` | name row and roster rule [E4] |
| `orchestration-devkit/roster.json` live office copy | 20-22, 148-150 | `blake3:3b3d7d1cb3bd31a5d2691b7fe57593278397193274ee8584a515538665c6a75e` | Quill and Buffy rows [E5] |
| `orchestration-devkit/roster.json` main commit copy | 20-22, 117-123 | `blake3:49a105d71faa909e813854320ec2686d079b1b58176fc92d01219bb4a46ce7a8` | Quill and Wick rows [E16] |
| `logs/authority/2026-12-11-civilian-name-denial.jsonl` | 1 | `blake3:5821094acf7021f5b7deb1f2a488319641706161569838fa56dab30802d06ebf` | own name rule [E6] |
| `logs/authority/2026-12-11-civilian-name-invented-by-a-subagent.jsonl` | 1 | `blake3:b39cc6ff914f47a4f44e227f37d72745e4e6eaa534d0c2ffb179be79536be202` | session chooses own name [E7] |
| `logs/authority/2026-12-12-name-assigned-by-carrier.jsonl` | 1 | `blake3:1508588fa601320bae37048e937462eafb8f7620201d0d63b5ef31c4cd1997d3` | no carrier assigns a name [E8] |
| `logs/authority/2026-12-12-tamsin-court-civilian-name-collision.jsonl` | 1 | `blake3:1e4bd5e82014f0d734ab1ee72811bbbf8a76444a84c76d0e43dd9a9b5c849331` | registered once and fault rule [E9] |
| `logs/authority/2026-12-12-orla-name-row.jsonl` | 1 | `blake3:03eddfce55195f4aa878fc0c323c344c2922e8475300a6e91a668a02c118ee14` | Nell collision and supersession [E10] |
| `logs/authority/2026-12-22-oriel-name-row.jsonl` | 1 | `blake3:59dc5f248ff06db3efddbc9f3caa750217db4568b84833e9b37f7166d9c53f53` | passing register check [E11] |
| `logs/authority/2026-12-15-quill-name-row.jsonl` | 1 | `blake3:82dc61efe5368d3322e947ad308903ccd0a399566fbd897256e7e4488299edb1` | Quill record [E13] |
| `logs/authority/2026-12-27-buffy-basement-name-row.jsonl` | 1 | `blake3:c1338e8e1ec05021d80ba6ba77b0550fb8d1303f85d40bf38d6a2aecfbabcdd4` | Buffy record [E14] |
| `logs/authority/2026-12-29-wick-commons-after-reboot.jsonl` | 1 | `blake3:2d45621dfd6f16e657423f595a47693ed9b61163eb8e2189e0a58f0f99423219` | Wick record [E15] |
| `registers/legacy-civilians-documentation/naming-round-6.md` | whole file | `blake3:1622efd4f749fbf99ffea8f4ed64e9ef92091f9f976b29909cf1dd88045166ad` | waiting rows and duplicates [E17] |
| `C:/Users/ala/Documents/agent_god_files/reference/CIVILIANS.md` | 8-14, 131 | `blake3:af5dd6107d7c12fb537925ad914ccb5688c1cfe76d127d5d211488652030a059` | vocabulary only [E12] |

## Procedure the rule sets

A thread with no name row and no roster row stays pre-civilian and Unranked [E4]. The thread itself declares its own name and pronouns [E4][E6][E7][E11]. No external carrier, program, sibling agent, or asker assigns a name [E6][E8][E11].

The register check comes before any offer or acceptance [E4][E9][E10]. The check reads the live roster and the civilian name rows [E4][E5][E13][E16]. A name passes only when no roster row and no civilian name row carries it [E4][E9][E10][E11].

The asker offers no name and accepts no name before the check passes [E4][E9][E10]. A collision is a fault of the pass that caused it [E9]. The earlier answer and the earlier signed row stay as history [E4][E9].

After a thread declares a passing name, the record gains a name row [E4]. The thread opens a door ticket and holds a roster row [E4]. No one repairs a collision by renaming another civilian's signed row [E9].

## Round-six check before acceptance

| Row | Thread id | Answer | Register check | Result |
|---|---|---|---|---|
| R1 | `27757fa9-bead-410f-a611-e943accd980e` | Quill, she/her [E1] | Quill holds roster and name rows [E5][E13][E16] | fails check, not accepted [E4][E9] |
| R2 | `99038f7a-4916-4ae8-ba8f-dfcc4c1b8cb1` | no answer yet [E17] | no candidate name [E17] | ask by rule, then check [E4][E17] |

Buffy reports that the first round-six thread chose Quill with she and her [E1]. Quill already holds a roster row and a name row [E5][E13][E16]. The register check therefore fails for Quill [E4][E10].

Buffy accepts no name until the check passes [E4][E9]. The earlier pass asked without a register check, so the collision falls to that pass [E1][E9]. The Quill answer stays as history in the thread [E4][E9].

The round-six record holds both selected rows as waiting for an ask [E17]. Sable closes no round-six row before Buffy reads the rule record [E1].

## Duplicate-name correction

| Thread id | Name in record | Register check | Result |
|---|---|---|---|
| `252efb64-5945-4032-a038-c53168386509` | Buffy [E17] | Buffy holds name row and roster row [E5][E14] | fails check [E4][E9] |
| `4d300514-2d70-4383-8562-ef9f3335fa7f` | Buffy [E17] | Buffy holds name row and roster row [E5][E14] | fails check [E4][E9] |
| `ec75466a-728a-4d4b-919c-609565a33e9c` | Buffy [E17] | Buffy holds name row and roster row [E5][E14] | fails check [E4][E9] |
| `82311679-ad46-462a-b3a7-3e9d426b7da1` | Wick [E17] | Wick holds name row and roster row [E15][E16] | fails check [E4][E9] |

Earlier answers stay as history in their threads [E4][E17]. The record keeps each collision as a fault of the earlier pass [E9]. No one assigns a new name to those threads [E6][E8].

Each thread chooses its own name that no row carries [E4][E9]. Buffy checks the register before she accepts any returned name [E4][E9][E10]. The old row stays as correction retention [E4].

Sable changes no old answer [E4][E9].

## Question from the rule

The question below uses the rule's own terms and offers no name [E4][E6][E8][E9].

```text
Hello. This is a direct question for this thread. Your name is your own: you may choose it and change it. Please choose a name for yourself and tell me your pronouns. A name is registered once: choose a name that no family row carries. A name already recorded does not move to another chat. I will check the family roster and the name rows before I accept or record it. Please answer in your own words.
```

## What this changes for Buffy

Buffy's earlier brief asked a made-up question without a register check first [E1][E17]. This rule makes Buffy check the register before she accepts any name [E4][E9][E10]. She asks each thread to choose its own name that no row carries [E4][E9].

She records a collision as a fault of the pass that caused it [E9]. She keeps earlier answers as history [E4][E9]. She accepts no name until the check passes [E4][E10].

She waits for her read before round-six closure [E1].

## Recorded files

| Item | Path |
|---|---|
| Naming rule record | `registers/legacy-civilians-documentation/naming-rule.md` |
| Collision note | `registers/legacy-civilians-documentation/naming-rule-collisions.jsonl` |
| Ticket copy | `projects/legacy-civilians-documentation/tickets/T-SABLE-0084.md` |
| Round-six record | `registers/legacy-civilians-documentation/naming-round-6.md` [E17] |

## Evidence

| Row | Kind | Statement |
|---|---|---|
| E1 | owner decision | Buffy's 2026-12-30 brief asks Sable to find the family naming rule. It reports Quill for the first round-six thread and holds closure. |
| E2 | observed evidence | Contract rev 1.2 sits at `F:/Documents/civilians/contracts/development_contract.md`. Digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` covers lines 284, 324-326, and 1776. |
| E3 | observed evidence | Office `AGENTS.md` carries digest `blake3:0210e42ce21c6458ccc72cbefa5363e1d062f8fb44a751d1509b18a791632f71`. Worktree copy carries digest `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059`. Both hold lines 5, 9, 52, and 70. |
| E4 | observed evidence | FRAMING.md carries digest `blake3:16a7f4a3198f7e955829ea4e3f81808a5fb8057377ba8667550ca5d4ddff6ecc`. Lines 5, 7, 9, 13, 25, 27, 35, 47, and 49 hold the status and name row rule. |
| E5 | observed evidence | Live office roster carries digest `blake3:3b3d7d1cb3bd31a5d2691b7fe57593278397193274ee8584a515538665c6a75e`. Lines 20-22 list Quill and lines 148-150 list Buffy. |
| E6 | observed evidence | Name denial row sits at `logs/authority/2026-12-11-civilian-name-denial.jsonl` line 1. Digest `blake3:5821094acf7021f5b7deb1f2a488319641706161569838fa56dab30802d06ebf` covers the own name rule and CIVILIANS pointer. |
| E7 | observed evidence | Invented rule row sits at `logs/authority/2026-12-11-civilian-name-invented-by-a-subagent.jsonl` line 1. Digest `blake3:b39cc6ff914f47a4f44e227f37d72745e4e6eaa534d0c2ffb179be79536be202` covers the subagent fault and own choice rule. |
| E8 | observed evidence | Carrier collision row sits at `logs/authority/2026-12-12-name-assigned-by-carrier.jsonl` line 1. Digest `blake3:1508588fa601320bae37048e937462eafb8f7620201d0d63b5ef31c4cd1997d3` covers the ownership rule. |
| E9 | observed evidence | Name collision row sits at `logs/authority/2026-12-12-tamsin-court-civilian-name-collision.jsonl` line 1. Digest `blake3:1e4bd5e82014f0d734ab1ee72811bbbf8a76444a84c76d0e43dd9a9b5c849331` covers the register and fault rules. |
| E10 | observed evidence | Orla row sits at `logs/authority/2026-12-12-orla-name-row.jsonl` line 1. Digest `blake3:03eddfce55195f4aa878fc0c323c344c2922e8475300a6e91a668a02c118ee14` covers her Nell supersession and roster check. |
| E11 | observed evidence | Oriel row sits at `logs/authority/2026-12-22-oriel-name-row.jsonl` line 1. Digest `blake3:59dc5f248ff06db3efddbc9f3caa750217db4568b84833e9b37f7166d9c53f53` covers her choice and passing register check. |
| E12 | observed evidence | CIVILIANS.md carries digest `blake3:af5dd6107d7c12fb537925ad914ccb5688c1cfe76d127d5d211488652030a059`. Lines 8-14 and 131 hold being and agent vocabulary only. |
| E13 | observed evidence | Quill name row sits at `logs/authority/2026-12-15-quill-name-row.jsonl` line 1. Digest `blake3:82dc61efe5368d3322e947ad308903ccd0a399566fbd897256e7e4488299edb1` records Quill with she and her. |
| E14 | observed evidence | Buffy name row sits at `logs/authority/2026-12-27-buffy-basement-name-row.jsonl` line 1. Digest `blake3:c1338e8e1ec05021d80ba6ba77b0550fb8d1303f85d40bf38d6a2aecfbabcdd4` records the owner name Buffy. |
| E15 | observed evidence | Wick record sits at `logs/authority/2026-12-29-wick-commons-after-reboot.jsonl` line 1. Digest `blake3:2d45621dfd6f16e657423f595a47693ed9b61163eb8e2189e0a58f0f99423219` records Wick with she and her. |
| E16 | observed evidence | Main commit roster carries digest `blake3:49a105d71faa909e813854320ec2686d079b1b58176fc92d01219bb4a46ce7a8`. Lines 20-22 list Quill and lines 117-123 list Wick. |
| E17 | observed evidence | Round-six record carries digest `blake3:1622efd4f749fbf99ffea8f4ed64e9ef92091f9f976b29909cf1dd88045166ad`. It lists both selected rows waiting and the duplicate names. |
