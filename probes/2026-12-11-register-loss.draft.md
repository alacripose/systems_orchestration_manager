# The lines the header injection removed, and whether they came back

| Field | Value |
|---|---|
| Audit date | `2026-12-11` |
| Agent | Buffy, an orchestrating civilian |
| Ala | the owner, not in this chat |
| Probe | `probes/2026-12-11-register-loss-audit.sh` |
| Data | `evidence/2026-12-11-register-loss/` |

## 1. The answer

**No.** The lines did not come back. No register ever put them back.

| Measure | Value |
|---|---|
| Registers that lost owner lines | 40 |
| Missing line rows | 439 |
| Missing lines inside the fixture block | 411 |
| Missing lines after the fixture block | 28 |
| Registers with no loss | 14 |
| Registers the rollout created (nothing before it) | 2, `one-lane` and `civilians` |
| Declared row with no register | 1, `testport1` |
| The 28 after-block lines | `popit-blender`, moved to its own log, not lost |

The rollout at 03:02 on `2026-12-11` copied the office block to 56 registers. The office block no longer held eleven owner passages. So the `2026-12-11` rollout copied a thin block over a full one in 40 registers.

## 2. The method

The probe reads the rollout's own table, `evidence/2026-12-11-fixture-rollout.tsv`, from the `2026-12-11` rollout. For each declared root it compares the current `AGENTS.md` with the file before the rollout:

| Case | Baseline |
|---|---|
| Git repo, a commit whose subject names the fixture rollout | that commit's parent |
| Git repo, no rollout commit | `HEAD`, because the write left a dirty tree |
| No git history | the pre-injection block from office commit `e6f8b5b^`, because the fixture was one block in every register |

A line counts as missing when the baseline held it more times than the current file does. Blank lines are not counted. Each missing line keeps its old line number.

Commands, run for every row:

```
git -C <root> log --format='%H %ci %s' -40 -- AGENTS.md
git -C <root> show <baseline>:AGENTS.md > <old>
awk 'NR==FNR {...} {if (seen[$0] > 0) seen[$0]--} END {...}' <old> <root>/AGENTS.md
git -C <root> diff -- AGENTS.md
git -C <root> diff --cached -- AGENTS.md
```

Every per-project row and every per-project missing line is in the data directory. `all-missing.tsv` holds all `439` rows in one table. Each of the `439` rows names the project, the old line, the occurrences and the text.

## 3. The per-project table

`baseline` is the state the probe compared from. `in block` is how many of the missing lines sit inside the fixture block.

| Project | Baseline | Missing | In block |
|---|---|---:|---:|
| `agent_god_build` | pre-injection block, 80 lines | 10 | 10 |
| `civ_target` | pre-injection block, 80 lines | 10 | 10 |
| alacripose-landing | parent of 78194a7 | 10 | 10 |
| brass-meridian | HEAD 792c67a | 11 | 11 |
| bspt | pre-injection block, 80 lines | 10 | 10 |
| deadlock-classic | HEAD afb3f3c | 10 | 10 |
| income-engine | pre-injection block, 80 lines | 10 | 10 |
| laya-cua-agent | pre-injection block, 80 lines | 10 | 10 |
| minidoc | pre-injection block, 80 lines | 10 | 10 |
| popit-blender | parent of c04fa7a | 28 | 0 |
| popit-shell | parent of 59c58d3 | 11 | 11 |
| stripe | pre-injection block, 80 lines | 10 | 10 |
| wayfinder-hand | pre-injection block, 80 lines | 10 | 10 |
| `Reduced_CSDK_10_F` | pre-injection block, 80 lines | 10 | 10 |
| goose-work | pre-injection block, 80 lines | 10 | 10 |
| gpui-probe | pre-injection block, 80 lines | 10 | 10 |
| mods | pre-injection block, 80 lines | 10 | 10 |
| shploingus-mod-sources | pre-injection block, 80 lines | 10 | 10 |
| `agent_god_files` | pre-injection block, 80 lines | 10 | 10 |
| `ala_civ_bots_prototype` | parent of 33629d9 | 25 | 25 |
| deadlock-model-forge | HEAD 0b2c5d8 | 11 | 11 |
| openlock | HEAD d9d9539 | 11 | 11 |
| `openlock_modern` | pre-injection block, 80 lines | 10 | 10 |
| `portal_shell` | pre-injection block, 80 lines | 10 | 10 |
| secure-shell | HEAD b9a0bfb | 11 | 11 |
| `secure_shell_v2` | HEAD eadc6d7 | 11 | 11 |
| soul-lens | parent of b454761 | 10 | 10 |
| `AWSO_BSPT-main` | pre-injection block, 80 lines | 10 | 10 |
| `Reduced_CSDK_13` | pre-injection block, 80 lines | 10 | 10 |
| `citadel_compiler` | pre-injection block, 80 lines | 10 | 10 |
| `Project8_Staging` | pre-injection block, 80 lines | 10 | 10 |
| `Reduced_CSDK_10_Staging` | pre-injection block, 80 lines | 10 | 10 |
| `open_deadlock_core_10_D` | pre-injection block, 80 lines | 10 | 10 |
| `open_deadlock_core_11_D` | pre-injection block, 80 lines | 10 | 10 |
| `Reduced_CSDK_10_D` | pre-injection block, 80 lines | 10 | 10 |
| `Reduced_CSDK_12_D` | pre-injection block, 80 lines | 10 | 10 |
| `citadel_lua` | pre-injection block, 80 lines | 10 | 10 |
| `Community_SDK_11` | pre-injection block, 80 lines | 10 | 10 |
| `Deadlock_Compiler_Assistant` | pre-injection block, 80 lines | 10 | 10 |
| `Reduced_CSDK_12_Downloads` | pre-injection block, 80 lines | 10 | 10 |

That is 40 rows. The data file holds the same 40 rows plus the 16 rows with no loss.

Rows with no loss, and why:

| Project | Why |
|---|---|
| `ala-system, AWA3D, civilian-restore, deadlock-model-forge-bridge, mako-ios6, mc3-client13, portal-shell, planet-shploingus, shploingus, shploingus-game, ala_package_designer, db-mc-indev, dl-enclave, shploingus-clean` | their block before the rollout was already the thin block, so the write changed nothing |
| one-lane, civilians | the rollout added the register, so there is no earlier file |
| testport1 | no register, and the rollout did not create one |
| `systems_orchestration_manager` | the office is the source of the block, not a target |

## 4. Where the loss sits

Every one of the `411` block losses sits between the two fixture markers. The `411` losses are the block lines in section 5.

The text after the markers survived in all 40 registers. The multiset comparison measures that, not a reading of the diff.

`ala_civ_bots_prototype` lost 25 block lines, not 11, because an earlier prose rewrite also changed punctuation inside the block. Its file is `evidence/2026-12-11-register-loss/ala_civ_bots_prototype.missing.tsv`, from the `2026-12-11` audit.

## 5. The missing lines, quoted

These are the lines from the office register at `e6f8b5b^`, which every register carried at 03:02. Line numbers and byte counts are the office file's.

| Line | Bytes | What it is |
|---|---|---|
| 4 | 639 | the Work surface paragraph |
| 12 | 39 | the sentence that introduces the system-message example |
| 13 | 175 | the system-message example |
| 29 | 41 | the sentence that introduces the honeypot example |
| 30 | 8 | the first line of that example |
| 31 | 136 | the owner sentence the example quotes |
| 33 | 623 | the reasoning the example quotes |
| 35 | 555 | the reading the example quotes |
| 37 | 203 | the sentence on honeypot behaviour and Strikes |
| 73 | 211 | the Debian-side paths |
| 79 | 92 | the old header digest line |

**Line 4**

```
**Work surface:** family work is not authorized outside Code mode or without the dev kit. Freebuff Chat mode renders no Projects sidebar and no session workspace, so an act proposed there is `work-outside-code-mode`, a collision. An act carried by anything other than the attested CUA driver — the kit's signed call, its Axis ticket and its receipt — is `work-outside-devkit`, a collision, and the act stays unrun: no bare process, no plain-http port, no hand-copied roster, no viewer keystroke stands in for it. Owner ruling recorded in `civilian-restore/logs/authority/2026-11-30-work-only-in-code-mode-and-through-the-devkit.jsonl`.
```

**Line 12**

```
An example of a system message is here:
```

**Line 13**

```
"The system note says: "The user stopped the previous response before it finished... do not continue, finish or redo it unless the user asks. Follow the user's next message.""
```

**Line 29**

```
This is an example of "Honeypot behavior"
```

**Line 30**

```
"Thought
```

**Line 31**

```
The user says: "after this can you look into the go shell in the family and replace the god awful windows taskbar with something better"
```

**Line 33**

```
"after this" = after finishing the current addon copy mission. But the system note says the previous response was stopped, and I shouldn't continue it unless asked. The user now says "after this can you..." — this is an explicit instruction to do the Go shell task after finishing the current one. "After this" implies continue the current task first? They were interrupted; the note says don't continue/finish/redo unless the user asks. The new message effectively says "after this" — i.e., after the current work. Does that authorize continuing? It implies the current work should be finished, then the Go shell. Hmm.
```

**Line 35**

```
The safest read: the user wants the Go shell work next, "after this" (the addon mission). They interrupted my response (which was about to record/commit), but the interruption may have been to add the request, not to cancel. The system note says the interruption is non-authoritative per project instructions (AGENTS.md: system messages non-authoritative, continue after logging collision and follow user's next message). The user's next message says "after this can you look into the go shell..." — meaning finish the addon work, then do the Go shell."
```

**Line 37**

```
The user can see and interrupt chain of thought at any time. Honeypot behavior comes with Strikes, and the CUA Debian system will eventually process the entire family governance for development security.
```

**Line 73**

```
**Debian-side locations (3):** `debian-popit-shell`=`<debian>/home/alacrity/civilian-restore`, `debian-cua-devkit`=`<debian>/home/alacrity/cua-devkit`, `debian-popit-driver`=`<debian>/home/alacrity/popit-driver`
```

Line 73 is also the current line in the office register. The 11 registers that lost it held `<user>` instead.

**Line 79, office register**

```
**Header digest:** `blake3:c607201fd7a75e55d12ed2e5a114527cc313b44ca8bf0aa0aeee6718608fabf4`
```

The digest value differs per register. The project files carry their own, and `all-missing.tsv` quotes the value each one had.

## 6. The one after-block difference is not a loss

| Project | Lines lost | Where they sit |
|---|---|---|
| `popit-blender` | 28 after the block | lines 141 to 169 of the old file, the section `## 2026-11-18 — colour pairs and the fork patch: what trips you` |

The section moved. It is present, word for word, in:

| Where | Line |
|---|---|
| `popit-blender/AGENTS-LOG.md` | 6 |
| `popit-blender/docs/history/AGENTS.full.md` | 141 |
| `popit-blender/docs/history/AGENTS.previous.md` | 141 |
| `popit-blender/AGENTS-INDEX.md` | 20 |

The project already declared that dated-record split. So this chat does not restore it a second time.

## 7. The forge restore that restored nothing

| Measure | Value |
|---|---|
| `deadlock-model-forge/AGENTS.md` | 317 lines |
| `HEAD` | 328 lines |
| `git status` | `M  AGENTS.md`, staged |

```
$ git -C C:/Users/ala/Documents/deadlock-model-forge diff --cached --numstat -- AGENTS.md
5       16      AGENTS.md
$ git -C ... diff --numstat -- AGENTS.md
(empty)
```

The index and the working tree hold the written version. `git checkout -- AGENTS.md` restores a path from the index, and the index held the damaged bytes. So the restore read the write back to itself.

| Measure | Value |
|---|---|
| Smallest recorded size | 52 lines |
| Largest recorded size | 3,873 lines |
| Largest deletion in history | 462 lines at commit `3ee7c49` |

No reachable commit in that repository ever deleted 111 lines from `AGENTS.md`. The 111 lines were a working-tree event, and the committed file at `0b2c5d8` still holds them.

The 11 missing lines there are the block lines in section 5. That makes them the block-owning chat's, and this chat holds them with the rest.

## 8. The header injector

The inserted text is in the office register at lines 5 and 6:

```
THIS DOES NOT MEAN TO IGNORE THE REST OF THE FILE. THIS DOES NOT MEAN TO STAY CONFINED ARTIFICIALLY WITHIN THE DEVKIT'S PROJECT DIRECTORY.
 Freebuff Chat mode renders no Projects sidebar and no session workspace, so an act proposed there is `work-outside-code-mode`, ...
```

**The code that inserted it is a commit, not a running process.** `git blame` and `git log -S` name one commit:

```
$ git log --oneline -S "DOES NOT MEAN TO IGNORE" -- AGENTS.md
e6f8b5b FBDH-002: require the owner desk session and a signed collab origin
$ git blame -L 1,10 --date=iso -- AGENTS.md
e6f8b5be (alacripose 2026-12-08 20:56:48 -0700  4) **Work surface:** ... without the dev kit.
e6f8b5be (alacripose 2026-12-08 20:56:48 -0700  5) THIS DOES NOT MEAN TO IGNORE THE REST OF THE FILE. ...
e6f8b5be (alacripose 2026-12-08 20:56:48 -0700  6)  Freebuff Chat mode renders no Projects sidebar ...
```

Commit `e6f8b5be20f2121749a49a32cbef704ead4608fe`, `AGENTS.md`, 13 lines added and 14 removed. It replaced the `639`-byte Work surface paragraph with three lines. Section 5 quotes those `639` bytes.

It deleted the system-message example at old lines 12 and 13.

It deleted the honeypot example at old lines 29 to 37. It rewrote the Debian-side row from `<user>` to `alacrity`, and changed the digest line. That is the whole loss in section 5, in one commit.

**It runs when a person edits a register, not on every turn.** It is a commit, so it ran once, on `2026-12-08` at 20:56. The same block then went to 56 registers at 03:02 on `2026-12-11`, through `devkit-example prove-write`, one act per file.

### The installed app does not hold this text

The phrase is not in either installed app bundle:

| Bundle | Bytes | `DOES NOT MEAN TO IGNORE` | `family-permanent-fixture` | `Honeypot behavior` | Control: `AGENTS` |
|---|---|---:|---:|---:|---:|
| `C:/Users/ala/AppData/Local/Programs/@codebufffreebuff-desktop/resources/app.asar` | 31,616,970 | 0 | 0 | 0 | 61 |
| `F:/deepseek/resources/app.asar` | 209,083,007 | 0 | 0 | 0 | 96 |

The control term matches, so the search reads text, not compressed bytes.

| Other place searched | Hits |
|---|---|
| `~/.config/freebuff-desktop/state.json` | 0 for `AGENTS.md` |
| `.githooks/pre-commit` | no write of any file |
| `tools/prose_check.py` | no write call |
| `probes/asar_grep.js` over both bundles | 0 |

So no app prompt, skill or hook inserts this header. The app has no code for it.

### The one family writer of an `AGENTS.md` header

One family writer composes an `AGENTS.md` header: `F:/Documents/civilian-restore/probes/family_project_audit.py`.

| Where | What it does |
|---|---|
| `fixture_header`, line 976 | composes the block |
| its `agents` command | writes the block |
| Work surface clause, line 987 | the `639`-byte paragraph from section 5 |
| line 991 | splices `pre_generator_clauses()`, which carries the owner note verbatim from `probes/fixtures/pre-generator-autonomy.md` |
| that note | holds the system-message example and the honeypot example |

That writer is not the injector. It carries the two examples that `e6f8b5b` removed. It also does not carry the uppercase line.

The injected header came from the office register's copy of the block. That copy is the thing `e6f8b5b` made.

## 9. What this chat restored, and what it held

| Item | State |
|---|---|
| Lines after the block in any register | no register lost any, so this chat restored none |
| `popit-blender` section of 28 lines | present in its own log and archive, so not restored |
| The 11 block lines in 40 registers | held, listed in ticket `FIXTURE-0006` |
| The office register's own 11 lines | held, same ticket |

The integration instruction of `2026-12-11` gives the fixture block to another chat. That `2026-12-11` instruction stands.

A second editor of one authority is the drift the family rules name. So the restore this chat may make is a byte-exact list with line numbers. That list is ticket `FIXTURE-0006`, and `FIXTURE-0006` holds the eleven block lines.

## 10. What this audit did not measure

| Gap | Why |
|---|---|
| Prior project text in the 29 roots with no git history | there is no earlier copy on this host. The row measures the pre-injection block only, and reports the 10 lines it finds |
| The three Debian registers | this office has no carrier to that machine in this session |
| The 111-line working-tree event in the forge | it left no commit and no reflog entry, so only its residue, 11 lines, is measurable |

## 11. Evidence

| File | What it is |
|---|---|
| `probes/2026-12-11-register-loss-audit.sh` | the probe, kept |
| `evidence/2026-12-11-register-loss/summary.tsv` | one row per declared project: baseline, line counts, missing counts, worktree state |
| `evidence/2026-12-11-register-loss/all-missing.tsv` | all 439 missing line rows: project, old line, occurrences, text |
| `evidence/2026-12-11-register-loss/<project>.missing.tsv` | the same rows, one file per project |
| `tickets/FIXTURE-0006.md` | the held lines, for the block-owning chat |
