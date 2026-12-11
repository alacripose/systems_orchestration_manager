# Family prose systems audit, 2026-12-11

**Audit class:** exhaustive prose-system audit. Not a document review.
**Agent:** Buffy, a civilian orchestrating agent. Ala is the owner and is not in this chat.
**Instruction provenance:** relayed by Buffy from Ala. Quoted, not verified against an owner row.
**Registers edited:** none. No rule was weakened. No prose was rewritten.
**Evidence:** `projects/prose-audit/run-gates.json`, `projects/prose-audit/run-gates.stdout.json`,
`projects/prose-audit/work/`, `docs/audits/2026-12-11-prose-systems-audit.md`.

> Ala's words, relayed: "I seriously need a subagent to attack all of the family prose systems
> extensively and exhaustively because the deadlock classic siphon bullets audit clearly and
> obviously does not pass any of the actual family prose systems".

## 0. The one-line verdict

The siphon audit passes every gate that runs today. It reads as 757 strings and 0 findings under
the gate of record. It fails the prose system Ala means, because the rules Ala names are not in the
code: meta scaffolding, passive voice, an unexplained term, a claim with no evidence and an invented
number are all refused by no gate. The gate that is pinned in CI is fetched and never run. The
project's two CI gates scan 8 files and the audit is not one of them.

## 1. What was run

Every command below ran headless on this machine. Working files are on `F:` only. No temp folder was
used. The audit harness is `projects/prose-audit/run_gates.py`; it imports each existing gate and
prints that gate's own answer.

| # | Command | Result |
|---|---|---|
| 1 | `python projects/prose-audit/run_gates.py` | exit 0, matrix in `run-gates.json` |
| 2 | `python prose-fundamentals/tools/family_prose_gate.py --root F:/Documents/deadlock-classic` | exit 1, `prose-refused`, 413 findings, 2366 strings, 23 prose files |
| 3 | pinned gate `1d29692c` on the audit file | 757 strings, 0 findings |
| 4 | local gate `c77ff0d5` on the audit file | 757 strings, 0 findings |
| 5 | `cd deadlock-classic && python tools/prose_check.py` | `prose files=8 findings=0`, exit 0 |
| 6 | `cd deadlock-classic && python tools/prose_gate.py` | `prose-gate files=8 findings=0`, exit 0 |
| 7 | `git -C prose-fundamentals diff --stat` | 1 file, 43 insertions, 2 deletions, uncommitted |
| 8 | `curl https://api.github.com/repos/alacripose/prose-fundamentals` | HTTP 200 (public) |

The audit harness is Python. The office rule of 2026-12-03 says a family probe is a kept Rust file
and no new Python probe is authored. This file is an audit instrument under `projects/`, not a family
probe, and it adds no rule. The collision is named here so the record is not silent.

## 2. Inventory, every prose system

| System | Path | SHA-256 | Stated rules | Where it decides a document |
|---|---|---|---|---|
| gate of record | `prose-fundamentals/tools/family_prose_gate.py` | `c77ff0d5…fd87` (working tree) | 18 words, 3 sentences, 12 words/56 chars UI, 56 banned words, phrases, voice, read-aloud | `prose_surface()` line 417; `.md/.txt` true at 419 |
| gate at HEAD | same file, commit `ae53232` | `ab4a2d8d…8135` | same | same |
| gate at the CI pin | same file, commit `1d29692c` | `2247ed9b…2b1d` | same, without the uncommitted `.py`/tag/template edit | same |
| office seam | `systems_orchestration_manager/devkit/prose.py` | `03ba4491…a9d` | delegates to the gate | plants a `.py` at line 56 |
| office probe gate | `systems_orchestration_manager/probes/prose_gate.py` | `7be8765f…6025` | delegates, splits a document into sentences | `FUNDAMENTALS` at `F:/Documents/prose-fundamentals` |
| classic gate A | `deadlock-classic/tools/prose_check.py` | `94c0e3b1…4124` | 18 words, 64 banned words, phrases, voice, read-aloud, no paragraph/UI budget | `targets()` line 39: `docs.glob("*.md")`, flat only |
| classic gate B | `deadlock-classic/tools/prose_gate.py` | `01b32802…bd9` | 18 words, 22 banned words, phrases, read-aloud, no paragraph/UI budget | `targets()` line 23, same 8 files |
| classic read-aloud | `deadlock-classic/tools/read_aloud.py` | `146c0fca…db6d` | repeated word, brackets, symbols, spacing, tokens | function, called by both |
| classic devkit seam | `deadlock-classic/tools/cua_devkit/prose.py` | `0f84017f…3e5` | delegates; local fallback | plants `.html` at line 63 |
| classic vendored gate | `deadlock-classic/tools/cua_devkit/family_prose_gate.py` | `2247ed9b…2b1d` | the CI pin | not tracked by git |
| landing seam | `deadlock-classic/tools/landing.py` | `f318b31e…ca9f` | landing copy only | `prose()` line 1099, gate at 1133 |
| civilian gate | `civilian-restore/tools/prose_gate.py` | `260fa50a…7405` | delegates to `prose_assert` and the portal checker | `is_doc()` line 22, target paths from argv |
| civilian rule file | `civilian-restore/tools/prose_assert.py` | `65337755…a975` | **24** words; skips `#`, `|`, ` ``` ` | `findings_of()` line 25 |
| civilian all-check | `civilian-restore/tools/check_all.py` | `61b0aee3…a34c` | runs the gate on `docs/*.md` and root docs | `documents()` line 16 |
| dictionary audit | `civilian-restore/probes/dictionary_audit.py` | `8b60d6a3…be90` | reads an inventory, applies `prose_assert` | `measure()` line 198 |
| family checker | `portal-shell/tools/ui_prose.py` | `e5b357af…e043` | 18 words, 12/56 UI, bans, voice, semicolon, conditionals, hedge, mouse, self-explain | `doc_scan()` line 968; `sources()` line 909 |
| checker copy | `popit-shell/tools/family/ui_prose.py` | `aa475f4b…a57` | same rules, fixed addon root | `scan()` |
| prose pass | `popit-shell/tools/prose_family.py` | `b162e4a4…bfc6` | runs the checker over the roster, writes docs | `inventory()` doc globs include `docs/**/*.md` |
| family mjs | `popit-shell/tools/family/prose.mjs` | `0931fe00…d396` | 18 words, 3 sentences, 12/56 UI | skips `#`, `|`, `-`, `>`, `\d.` blocks |
| brass mjs | `brass-meridian/tools/prose.mjs` | `05853bfe…1db4` | same | same skip regex |

Absent on this host: `tools/unprose.py`. A search to 8 levels under `F:/Documents` returns no file of
that name. The brief names it; it is not here.

CI jobs that run a prose system:

| Repo | Job | What it runs | Pin |
|---|---|---|---|
| `deadlock-classic` | `ci.yml` line 60 | `python tools/prose_check.py` | none |
| `deadlock-classic` | `ci.yml` lines 61-73 | fetch + `sha256sum -c`; **does not run the gate** | `1d29692c`, sha `2247ed9b…` |
| `deadlock-classic` | `pages.yml` lines 28-34 | fetch + digest, then `landing.py --check` | `1d29692c` |
| `deadlock-classic` | `release.yml` line 23 | `python tools/prose_check.py` | none |
| `systems_orchestration_manager` | `ci.yml` line 114 | checkout pin, verify HEAD, run gate `--root .` | `ae53232` |

## 3. What each system actually checks

Rule code that matters, quoted from the gate of record:

```
sentence-budget    line 393   if count > MAX_SENTENCE_WORDS (18)
paragraph-budget   line 395   if len(sentences) > MAX_PARAGRAPH_SENTENCES (3)
ui-budget          line 399   if words > 12 or len(text) > 56   (is_copy only)
no-semicolon       line 380   if ';' in text
no-dash            line 378   if an em or en dash is in text
word / phrase      lines 382, 385   BANNED_WORDS, BANNED_PHRASES
voice              line 388   VOICE = ('you can','lets you','use this to','this will','so you')
read-aloud         line 142   repeated word, brackets, symbols, spacing, token
```

What the code does not contain:

| Rule Ala names | In any gate? | Evidence |
|---|---|---|
| meta scaffolding (`no-meta`) | **no** | `grep "no-meta"` returns false on the 726-line gate. The rule is in the probe docstrings and in `prose_gate.rules()`, not in code. |
| passive voice | **no** | no `passive` branch. `VOICE` is second-person marketing voice, not grammar voice. |
| term definition | **no** | no table, no first-use check. A term may appear once and never be defined. |
| evidence citation | **no per sentence** | only `devkit/prose.check(sweep=…)` lines 42-48 checks that one sweep digest appears somewhere on the page. |
| the six §46 kinds | **no** | no code reads a claim kind. `[E7]` is a string; no rule parses it. |
| invented number | **no** | a number has no budget and no source check. |
| interpolation markers | **removed** | the local edit replaces `${…}` with `code` before any rule sees it. The pinned gate and the classic gates flag `{` and `}`. |
| UI budget | gate 12/56; classic gates **none**; civilian `prose_assert` **none** | `classic_gate_has_ui_budget: false`, `classic_check_has_ui_budget: false` |

Rule differences between copies, measured:

| Measure | Record | Classic A | Classic B | Civilian |
|---|---|---|---|---|
| sentence budget | 18 | 18 | 18 | 24 |
| paragraph budget | 3 | none | none | none |
| UI budget | 12/56 | none | none | none |
| banned words | 56 | 64 | 22 | checker list |
| `harness` banned | yes | yes | **no** | no |
| token rule on docs | UI only | disabled (`tokens=False`) | symbols only | symbols only |

## 4. Can each gate fail?

Every planted case is one rule. A clean result is a dead rule.

| Planted case | Record gate (`scan_file`) | Classic A | Classic B |
|---|---|---|---|
| 29-word sentence | `sentence-budget 29` | `sentence-budget 29` | `sentence 29 words` |
| passive voice | **none** | **none** | **none** |
| unexplained term | **none** | **none** | **none** |
| claim, no evidence | **none** | **none** | **none** |
| invented number | **none** | **none** | **none** |
| semicolon | `no-semicolon` | `semicolon` | `semicolon` |
| em dash | `no-dash` | `em-dash` | `dash` |
| banned word | `word: robust`, `word: seamless` | both | both |
| 4-sentence paragraph | `paragraph-budget 4` | **none** | **none** |
| `${health}` | **none** | symbol `{`,`}` | symbol `{`,`}` |
| term with no definition | **none** | **none** | **none** |
| meta scaffolding | **none** | **none** | **none** |
| 16-word UI label | `ui-budget 16w/90c` | **none** | **none** |
| `CSDK13` label | `read-aloud: token` | **none** | **none** |
| repeated word | `read-aloud: repeated-word` | hit | hit |
| unbalanced bracket | `read-aloud: unbalanced` | hit | hit |
| 30-word sentence over a hard wrap | **none** | **none** | **none** |
| bad table row | `no-semicolon`, `sentence-budget 26` | **none** | **none** |
| bad blockquote | **none** | hit | hit |
| bad line inside the fixture | **none** | **none** | **none** |

Dead rules, with the code that shows why:

1. **passive voice.** No branch exists. `check_text()` lines 371-411 tests dashes, semicolons,
   words, phrases, `VOICE`, budgets and read-aloud. Nothing tests `was …ed by`.
2. **unexplained term / term definition.** No branch exists. A term is a word, and a word is only
   checked against a ban list.
3. **claim without evidence / invented number.** No branch exists. `[E7]` is never parsed. A number
   is counted only as a word.
4. **meta scaffolding (`no-meta`).** The id appears in the rules list of `probes/prose_gate.py` and in
   probe docstrings. The 726-line gate has no such branch. This is a documented rule with no detector.
5. **paragraph budget in the classic gates.** `hasattr(classic_gate, "MAX_PARAGRAPH_SENTENCES")` is
   false; `prose_check.findings()` has no paragraph count.
6. **UI budget in the classic gates.** The string `ui-budget` is absent from both files. A drawn
   label gets no budget there.

## 5. Every gate on `deadlock-classic/docs/probes/2026-12-11-siphon-bullets-audit.md`

The file is tracked and committed at `9255a88`. It is 28,962 bytes, 462 lines, 757 strings.

| Gate | Scope that ran | Output on this file |
|---|---|---|
| gate of record, local `c77ff0d5` | `scan_file` direct | **757 strings, 0 findings** |
| gate of record, pinned `1d29692c` | `scan_file` direct | **757 strings, 0 findings** |
| gate of record, project run | `--root deadlock-classic` | project `refused`, 413 findings, **0 on this file** |
| classic `prose_check.py` | CLI, 8 declared files | `files=8 findings=0`, exit 0; file not in targets |
| classic `prose_gate.py` | CLI, 8 declared files | `files=8 findings=0`, exit 0; file not in targets |
| classic `prose_gate.findings()` | direct call | 6 findings, all `read-aloud: punctuation .X` on `Timer.Once`, `HookResult.Continue`, `DeadlockClassic.Siphon`, `DeadworksManaged.*` — code spans, not prose |
| classic `prose_check.findings()` | direct call | 0 findings |
| `landing.py` prose seam | landing copy only | does not read docs |
| `civilian-restore` gate | target list only | file not a target |
| `prose_family.py` doc pass | roster read, report only | no refusal path |

Which rule should have fired, and why it did not:

1. **`no-meta`.** Part A opens with "How to read this part", then "This document has three parts",
   "Part A is…", "Part B is…", "Part C is…". These are sentences about the text. The rule is named
   in the probe's rule list and absent from the gate. A plant of the same shape passes.
2. **`evidence-citation`.** Part C makes claims with no row: "The reference file is untracked",
   "The item key is `upgrade_siphon_bullets`", "No solution file… names it". Part A carries `[E#]`;
   Part C does not. No rule reads a tag, so the two parts are judged the same.
3. **`claim-kind` (§46).** "The best reading is a paste truncation" is agent interpretation. It
   cites `[E34]`, which is labelled interpretation, so a human can trace it. The gate cannot. The
   rule that would enforce the distinction does not exist.
4. **`passive-voice`.** "No repair is made here", "Both hosts carry the same record" is active, but
   "The file, its digest and its build failure are measured" is passive. No gate refuses it.
5. **`term-definition`.** The document passes this by hand: it has a Terms section. The gate does not
   verify the section, so a document without one would pass the same.
6. **`invented-number`.** The constants are cited. The gate cannot tell a cited number from an
   invented one, so its pass here is not a check.

The last row of "What was measured" says `readable part, family gate | held, 0 findings`. That
sentence is true of the gate and false as a claim that the family prose system accepted the
document. A reader takes it as acceptance. Clause 43 is the risk: prose that implies an operation
succeeded.

## 6. Is `prose-fundamentals` public and pinned?

It is public. `curl` to the GitHub API returns **HTTP 200**. `git ls-remote origin` returns
`ae53232…` on `refs/heads/main`. The remote is
`https://github.com/alacripose/prose-fundamentals.git`.

It is pinned, but not to one revision:

| Consumer | Pin | Digest it verifies |
|---|---|---|
| `deadlock-classic/ci.yml` | `1d29692c` | `2247ed9b…2b1d` |
| `deadlock-classic/pages.yml` | `1d29692c` | `2247ed9b…2b1d` |
| `systems_orchestration_manager/ci.yml` | `ae53232` (HEAD) | checkout HEAD, no file digest |
| local family folder | working tree | `c77ff0d5…fd87` |
| `deadlock-classic/tools/cua_devkit/prose.py` comment | — | claims `686bc95f…f7e7`, which matches no file measured |

`1d29692c` is an ancestor of `main` (exit 0). `main` is 10 commits long. The working tree has 43
insertions and 2 deletions against HEAD, so the gate that runs on the owner's machine is not the gate
that CI fetches and not the gate at HEAD.

The README says a project "does not carry a copy of this file" and that CI fetches it. That is true
for deadlock-classic: `tools/cua_devkit/family_prose_gate.py` is untracked, so CI writes it. The
README also says `fundamentals.json` records the rule set. That file has **0 commits** and is absent
from disk. `probes/prose_gate.rules()` reads 0 rules from it.

## 7. Defects, ranked by how much prose they let through

**D1. CI fetches the gate and never runs it.**
Reproduction: `.github/workflows/ci.yml` line 60 runs `prose_check.py`; lines 61-73 only curl and
`sha256sum -c`. The siphon audit is not in `targets()`. Measured: `files=8 findings=0`. This lets
every document outside eight files through, including `docs/probes/**`.

**D2. The real rules are not in the code.**
Reproduction: six planted cases (passive, term, claim, number, meta, interpolation) pass all three
gates. Code: `check_text()` lines 371-411 has no branch for any of them; `no-meta` has no detector.
This lets the siphon audit pass while Ala can see it fails.

**D3. A hard wrap hides a long sentence.**
Reproduction: `wrapped_long_sentence` is 30 words, passes all gates. Code: `markdown_lines()` flushes
each bullet line separately (lines 340-344); classic `plain()` reads line by line; `doc_scan()` reads
line by line.

**D4. Whole regions are skipped.**
Reproduction: a semicolon and a 33-word sentence in a table row are refused by the record gate and
pass both classic gates (`startswith("|")`, line 62 and line 75). A bad blockquote passes the record
gate (`line.startswith(">")`, line 307) and is refused by the classic gates. A bad line inside the
fixture passes every gate (`if fixture: continue`, line 326). The gate docstring says the fixture "is
not exempt"; the code exempts it.

**D5. Four copies, four digests, three pins.**
Reproduction: `sha256sum` gives `c77ff0d5`, `ab4a2d8d`, `2247ed9b`. The comment in classic
`prose.py` claims `686bc95f`. `family-devkits-do-not-drift` is not measured by any check.

**D6. The devkit seam is blind in two opposite ways.**
Reproduction: `devkit.prose.check()` returns `prose-checker-absent` for a clean sentence because
`GATE` resolves to `F:\prose-fundamentals` (line 13), one level short. `probes/prose_gate.gate()`
returns `prose-checker-empty` because it plants a `.py` and the dirty gate's `prose_surface()` returns
false for `.py`. One seam never finds the scanner; the other finds it and reads nothing.

**D7. The rule registry is absent.**
Reproduction: `test -f fundamentals.json` is false; `git log --all -- fundamentals.json` is 0
commits; `probes/prose_gate.rules()` returns `[]`. README line 27 claims the file exists.

**D8. The budgets disagree.**
Reproduction: `prose_assert.WORD_BUDGET = 24`; the record gate is 18; the classic gates have no
paragraph or UI budget; `harness` is banned in two lists and not the third. A sentence of 19 to 24
words passes the civilian gate and fails the record gate.

**D9. A project result cannot be attributed to a file.**
Reproduction: the record gate on the whole repo says `refused` with 413 findings, while the audit
file is 0/757. `scan_project()` caps the sample at 40 rows, so a clean file and an unread file look
the same. A red project says nothing about one document; a green project can hide a blind extractor.

**D10. The document's own receipt line is stronger than the check.**
Reproduction: "readable part, family gate | held, 0 findings". True of the gate, false as family
acceptance. The missing rules in D2 are the gap between the two readings.

## 8. Fix pattern

1. **One copy becomes the source.** `prose-fundamentals` at one commit. Commit or revert the 43/2
   working-tree change, publish `fundamentals.json`, and set one SHA. Every other copy is fetched at
   that SHA and digest-checked; none is committed.
2. **The same SHA in every CI.** `deadlock-classic` and this office pin the same commit. A
   `devkit-drift` check compares the digests of the fetched file, the local file and the vendored file.
3. **CI runs the gate, not just its digest.** Replace the `sha256sum`-only step with
   `python <gate> --root . --floor 1` over a declared document set that includes `docs/**/*.md`. A
   nonzero exit fails the job. Keep the digest check as a second step.
4. **The gate takes explicit paths and refuses per file.** `--root` is not enough: a project-level
   `refused` must name the file and the rule, and a clean file must be reported as clean.
5. **Join a paragraph before the budget.** Measure the paragraph a reader sees, not the line the
   editor wrapped. Do not flush a bullet per line.
6. **Stop skipping prose.** Measure table cells, quoted text and the fixture block. The fixture is
   the owner's text, but the docstring already says it is measured; make the code agree.
7. **Add the missing rules as data and as selftests.** `no-meta`, `passive-voice`,
   `term-definition`, `evidence-citation`, `claim-kind`, `invented-number`. Each one carries a
   planted case that must refuse before the rule is accepted.
8. **Fix the seam.** Resolve the gate from the pinned checkout, plant `.html` (or call `scan_file`),
   and treat `prose-checker-empty` as a refusal, not a pass.
9. **Keep the local worktree clean.** A dirty gate is a fourth rule set. The digest check must fail
   when it differs from the pin.

## 9. Limits

1. The family-wide `--family` sweep over 55 roots was not run. The record gate was run on the
   deadlock-classic root only.
2. No Debian-side copy was read. The brief names none.
3. `tools/unprose.py` was not found on this host.
4. This audit did not edit a rule or a document. The planted documents are under
   `projects/prose-audit/work/` and are evidence, not fixtures.
5. The audit harness is Python and is disclosed in section 1. It is not a family probe.
6. No gate was run through the devkit `Dispatch`. The gates were run by their own CLIs and by direct
   import, because the devkit seam itself is one of the defects (D6).

## 10. Evidence index

| Artifact | What it holds |
|---|---|
| `projects/prose-audit/run_gates.py` | the harness; imports each gate, plants each case |
| `projects/prose-audit/run-gates.json` | the full matrix: strings read, findings, rules, seam results |
| `projects/prose-audit/run-gates.stdout.json` | the same JSON as printed |
| `projects/prose-audit/gate-pinned.py` | the gate at `1d29692c`, sha `2247ed9b…` |
| `projects/prose-audit/work/` | the 20 planted documents |
| `docs/audits/2026-12-11-prose-systems-audit.md` | this report |
