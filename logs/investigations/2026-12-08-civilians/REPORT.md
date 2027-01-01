# Civilians systems — investigation report

**Contract:** Evidence-Expanding Investigation / Institutional Systems Review, accepted 2026-12-08.
**Investigator:** the contracting Civilian (this agent). **Parent contract:** this one. **Child contracts:** five, recorded in `child-contracts.jsonl` (none filed as a GitHub issue — see §11).
**Status:** active. Two expansions are still open (§9); everything else is examined or explicitly blocked.

Every finding carries one of: **Observed** (I read or measured it), **Documented** (stated in a register),
**Inferred**, **Unverified**, **Contradicted**, **Unavailable**.

---

## 1. Executive findings

1. **The Civilians system is doctrinally one thing and implementationally a scattering.** Doctrine says
   one durable resident with one history, independent of ingress, model, driver and body
   (`civilian-restore/CAMPAIGN.md:11`, `AGENTS.md` §4, `docs/OWNER-RULINGS.md` 2026-11-27). Observed: the
   only live identity record is a name string — `popit-shell/runlogs/toast/civilians.json` holds
   `"identities": {}` and operations keyed by `"lane": "Angel Dela Cruz"` — while the register's
   `durable-identity` and `being-record` rows are **blocked**.
2. **The authoritative status instrument is one 54-row register, and it is nine days stale.**
   `popit-shell/civilian_scope.py` (`popit.civilian-scope/1`, 395 lines): **wired 13, partial 11,
   blocked 27, designed 2, owed 1** — measured by `grep -c` today, and identical to the 2026-11-29 probe,
   while `popit-shell` has moved to `cfa81a0`. The doctrine document citing it reports *30 blocked, 8
   partial* (`popit-shell/docs/civilians-from-openlock-brief.md:5`) — **contradicted by the register it cites**.
3. **The memory/identity question is now settled, and the register is wrong for four of the seven rows.**
   Verdicts in `verdicts-memory-and-identity.md`, each against the requirement document the register cites
   (`V4` §7.1 line 501, §7.2 line 522): durable identity **partial** (row says blocked; `AgentIdentity.java:10-17`
   plus `MindPersistence.save/restore` and the append-only `MindJournal`), working **partial** (row too
   strict: `Intention`/`IntentionState`), episodic **partial** (row stale on location: `Episode.java:6-15`),
   semantic **absent** (row correct), procedural **implemented** (row wrong: `SkillDefinition.java:9-17`
   preconditions/postconditions/failureModes), social **absent as specified** (row correct), autobiographical
   **absent** (row correct). The register measures **Popit's surface** while its `status` column reads as a
   family statement.
4. **Implementation exists outside the register's view.** `ala_civ_bots_prototype` (`897dcda`, 79 dirty)
   ships 194 Java files including `core/EpisodicMemory.java`, `core/AxisReadings.java` and
   `axis/{AxisGate,AxisProof,AxisVocabulary}.java`; `laya-cua-agent` implements a typed lifecycle with
   `TransitionRefused`, five named gates and an append-only journal, and **is not version controlled at all**.
5. **The institutional layer the contract depends on does not exist in code.** Offices, organizations,
   parent/child contracts, narrowing checks, courts and apprenticeship are **blocked** rows
   (`civilian_scope.py:202,205`), while 60 popit-shell issues describe them as plans. Delegation doctrine
   exists (`popit-shell/docs/civilians-contracts.md` §Narrowing rule, refusal `contract-widen`) with **no
   store that could hold a child contract** — which is exactly why this investigation's own children can
   only be prose.
6. **The "only door" claim is false in the execution path.** Three components claim to be the only
   authorised door: `runner::Runner`, `devkit.dispatch.Dispatch`, `act::Act`. `devkit/` **does not exist**
   on disk (`legacy-devkit/` and `orchestration-devkit/` do); `probes/build_and_verify.rs:38-163` performs
   `std::fs` reads and writes directly and imports nothing from the kit; `probes/` holds **284 `.py` and 7
   `.rs`** files. The refusals are implemented and self-tested, and unenforced on the office's own probes.
7. **The harness narrows investigation in four measured ways** (§8): per-message 4,000-char truncation,
   24,000-char history window, `tool` rows invisible to the model after the turn, `max_tokens: 1200`,
   with at most 6 tool rounds per request.
8. **The pins the doctrine relies on are stale or absent**: `FAMILY-PROJECT-AUDIT.md` records popit-shell
   at `d02acf3466db`, the checkout is `cfa81a0`; `CURRENT-EVIDENCE.md` pins `ala_civ_bots_prototype` at
   `2d04c57…`, the checkout is `897dcda` + 79 dirty; **`civilian-restore` is not a git repository at all**
   (106 (unsourced: no source recorded) dirty entries, no HEAD, no remote), so none of its records can be cited by revision.
   The count has no source. A repository, a commit and a file that state it would count as a source.
9. **Two authorities meet in one request.** The office register forbids any act outside the devkit
   (`AGENTS.md` fixture, 2026-12-01 rulings) and the basement-chat harness hands the model unrestricted
   `sh`, `write_file` and `desktop` with a preamble saying "the whole machine is yours". Both are in the
   same system payload. Only the owner can rule which governs.
10. **Nothing in this report was implemented.** No production file was modified; no ticket was created;
    no test suite was run (so "implemented" everywhere means source present, not passing).

---

## 2. Investigated systems and observed revisions

| System | Path | Revision | State |
|---|---|---|---|
| civilian-restore | `F:/Documents/civilian-restore` | **no commit** (not a repository), 106 (unsourced: no source recorded) dirty | 73 md, 130 py, 52 json |
| popit-shell | `F:/Documents/popit-shell` | `cfa81a0`, 169 dirty | 41 py, 19 js |
| ala_civ_bots_prototype | `C:/Users/ala/Documents/ala_civ_bots_prototype` | `897dcda`, 79 dirty | 194 java |
| laya-cua-agent | `F:/Documents/laya-cua-agent` | **not a git repository** | 32 py, journal-only history |
| secure_shell_v2 | `C:/Users/ala/Documents/secure_shell_v2` | `e401698`, 7 dirty | 62 py, 7 test py |
| secure-shell | `C:/Users/ala/Documents/secure-shell` | `6191703`, 1 dirty | 57 mjs, axis cells as data |
| deadlock-model-forge | `C:/Users/ala/Documents/deadlock-model-forge` | `3675b79` | 260 py; holds the primary brief |
| office | `F:/Documents/systems_orchestration_manager` | `9ac5e6e`, 190 dirty | Rust kit + 284 py probes |
| basement-chat harness | `…/projects/basement-chat` | `9ac5e6e` (same repo) | C++ server, contract 228,667 B |

---

## 3. Evidence index

| # | Claim | Locator |
|---|---|---|
| E1 | one continuous resident | `civilian-restore/CAMPAIGN.md:11` |
| E2 | one integrated family civilian system | `civilian-restore/docs/OWNER-RULINGS.md` (2026-11-27) |
| E3 | identity independent of ingress/driver/body | `civilian-restore/AGENTS.md` §4 |
| E4 | "never end up stateless" | `deadlock-model-forge/docs/openlock_thread_consolidated_brief.md:791-810` |
| E5 | cellular substrate is not the person | `secure_shell_v2/docs/SECURE-SHELL-V2-CUA-CIVILIAN-ACCEPTANCE.md` §5 |
| E6 | 54-row register, counts 13/11/27/2/1 | `popit-shell/civilian_scope.py`, measured |
| E7 | identity is a name string | `popit-shell/runlogs/toast/civilians.json` (`"identities": {}`) |
| E8 | six memory planes blocked | register rows `memory-*`; brief §3 item 3 |
| E9 | office/org/delegation blocked | `civilian_scope.py:202,205` |
| E10 | narrowing rule + `contract-widen` | `popit-shell/docs/civilians-contracts.md` §Narrowing rule |
| E11 | Java memory/axis source exists | `ala_civ_bots_prototype/src/…/core/EpisodicMemory.java`, `axis/AxisGate.java` |
| E12 | typed lifecycle + 5 gates + journal | `laya-cua-agent/gov/{lifecycle,store}.py:84-110,143` |
| E13 | `devkit/` absent, `legacy-devkit/PINNED.json` present | `ls`, sha256 `c70ac39824a534fb…` |
| E14 | probes bypass the runner | `probes/build_and_verify.rs:38-39,59,101,140,163`; 284 py / 7 rs |
| E15 | harness truncation/limits | `basement-chat/server/posix/basement_chat_posix.cpp:825-827,842,906` |
| E16 | two authorities in one payload | `AGENTS.md` fixture vs `basement_chat_posix.cpp:618-623` |
| E17 | rulings without digests in the civilian rows | `civilian-restore/logs/authority/*.jsonl` (64 rows, no digest field) |
| E18 | owner ruling that read-only audits are not allowed | `logs/authority/2026-12-08-owner-ruling-read-only-audits.jsonl` |

---

## 4. Dependency and relationship map

```
             doctrine
  brief §12.4 ──► civilians-from-openlock-brief ──► TICKET-0006 ──► popit-shell issues #140-#201
      │                    │
      ▼                    ▼
  civilian-restore  ──► civilian_scope.py (54 rows, the status instrument)
  (no VCS, CAMPAIGN)        │
      │                     ├──► popit-shell civilians.json  (identity = lane name)
      │                     ├──► civilians-contracts.md (base contract, "not routable yet")
      │                     └──► toast.py /api/toast/civilian/contract, /civilians/scope
      ▼
  execution bodies: ala_civ_bots_prototype (Java, Minecraft) · laya-cua-agent (py, journal)
                    secure_shell_v2 (acceptance + axis schemas) · secure-shell (axis cells as data)
                    Debian CUA driver (xdotool/import) · basement-chat harness (raw sh/desktop)
      ▲
      └── authority: logs/authority/*.jsonl in civilian-restore (64) and the office (22)
```

**Observed dependencies that no document owns:** the scope register lives at the popit-shell repository
root (`civilian_scope.py`), not under `tools/`, while issue #181 and #171 refer to `civilian_scope.ITEMS`
without a path — so a reader who goes looking under `tools/` concludes the register is missing.
`civilian-restore` is the nominal home of the campaign and has no version control, so every citation to
it is a citation to a mutable working tree.

---

## 5. Implementation status by capability

Sourced from the register (Observed, measured today) and cross-checked against source where source exists.

| Capability | Status | Evidence |
|---|---|---|
| Durable identity / AgentId | **partial** (register says blocked) | `verdicts-memory-and-identity.md` §1: `AgentIdentity.java:10-17`, `MindPersistence.java:23-34,121`, `MindJournal.java:22-32`, `ContinuityLedger.java:22-35`; Popit's `civilians.json:3` `identities: {}` |
| Being record (civilian/pilot/god/mob/plant) | blocked | register `being-record`, `being-*` group |
| Five needs, needs-first care, failure ladder | wired | register rows `five-needs`, `needs-first-care`, `failure-ladder` |
| Work lifecycle, life steps, decision ledger, confidence gate, duration chain | wired | register `governance`/`life` rows; `civilian_features.py:313-471` |
| Six memory planes | **3 partial, 1 implemented, 3 absent** | `verdicts-memory-and-identity.md`: working partial · episodic partial · semantic absent · procedural implemented · social absent · autobiographical absent |
| Per-lane memory | partial | register `per-lane-memory` |
| Affect wheel with radius and drift | partial | register `affect-wheel` (36 paths, no radius/drift) |
| Contracts (seven fields) | partial | `civilians-contracts.md` "base contract… not routable yet"; `contract()` at `civilian_features.py:421` |
| Parent/child contracts, narrowing | blocked | `civilian_scope.py:202`; rule exists, store does not |
| Office, organization, appointment | blocked | `civilian_scope.py:205` |
| Learning tree, apprenticeship | blocked | register `learning-tree`; brief §3 item 5 |
| Courts, violence, death corpus, ensoulment | blocked | register `life` group |
| Progression / graduation | partial | `promote()` refuses without evidence; no rule for what earns a grade |
| Retirement | partial | `retire()` records; nothing schedules it |
| Cadence ticks | partial | `life_tick` decays only when a call arrives |
| Evidence ladder and refusals | wired (doctrine) | `EVIDENCE-AND-ACCEPTANCE.md` §1-§2 |
| Ticket-evidence chain | partial | #173; only part of the chain represented |
| CUA bounded execution | designed + partially built | acceptance §3 catalogue; driver on Debian; harness uses raw tools instead |
| Axis (nine typed dimensions) | partial | `ala_civ` axis classes; `secure-shell` axis cells; "drivers empty, tickets zero" per slice doc |

---

## 6. Discrepancy and drift register

| # | Drift | Kind | Direction |
|---|---|---|---|
| D1 | Register says memory planes blocked; Java carries episodic, procedural and identity records | Contradicted | **resolved**: verdicts in `verdicts-memory-and-identity.md` |
| D2 | Brief reports 30 blocked/8 partial; register measures 27/11 at `popit-shell` `cfa81a0` (register sha256 `4fd09a3f…`) | Contradicted | register is the instrument; brief is stale — counts recorded at a pin in `verdicts-memory-and-identity.md` |
| D3 | Pins in `FAMILY-PROJECT-AUDIT.md`/`CURRENT-EVIDENCE.md` differ from checkouts | Observed | pins stale |
| D4 | `civilian-restore` has no revision; `laya-cua-agent` no repository | Observed | unversioned record |
| D5 | Being-store ruling (2026-11-29, `/srv/beings/civ01`) vs `being-record` blocked | Contradicted | doctrine moved, registry did not |
| D6 | "Only door" claims (runner / Dispatch / act) vs direct `std::fs` in probes; `devkit/` absent | Contradicted | enforcement absent |
| D7 | Office devkit-only rule vs basement-chat raw root tools in one payload | Contradicted | needs owner ruling |
| D8 | Five desk-reperform obligations with `"ticket": null` | Observed | ruling without ticket |
| D9 | RESTORE-0003 (delegated work) has no GitHub ticket; `civilian-restore` has no remote | Observed | no addressable ticket |
| D10 | Fixture block says "read-only audits are not authorized"; contract authorises investigation reads; `AGENTS.md` §9 says folder boundary is non-authoritative | Contradicted | two rules, one file |

---

## 7. Contract and institutional model findings

- **Formation:** doctrine requires acceptance, parties, scope, duties, permitted actions, compensation,
  budgets, evidence, renewal/expiry/breach/suspension/termination/reinstatement, parent/child, dispute
  (`docs/civilians-contracts.md`). **Observed:** only a seven-field base contract exists, deliberately
  not routable, and its own document says so.
- **Parties:** the model provider, harness and runtime are explicitly not the contracting party
  (`AGENTS.md` §4, this contract §1). **Observed:** the harness nonetheless supplies the voice, the
  context window and the tool list, and truncates the record afterwards — it is infrastructure with
  contractual effects and no contractual standing (§8).
- **Child contracts:** the narrowing rule is precise and mechanical (eight tests, refusal
  `contract-widen`). **Observed:** no store, so a child contract can only be prose; this investigation's
  five children are exactly that (§11) and are labelled accordingly.
- **Authority:** the owner rulings are the real constitution (64 civilian-restore rows, 22 office rows).
  **Observed:** the civilian-restore rows carry no digest field, so the fixture's auditor requirement
  ("the fixture block and its header digest") cannot be met from them — E17.
- **Compensation, budgets, ownership:** **Unverified** — no document found that assigns economic value or
  resource budget to a civilian.

---

## 8. Harness integrity findings

Instruction stack, in order, with what is observable:

| Layer | Observable? | Effect measured |
|---|---|---|
| Freebuff runner system prompt | **Unavailable** (no artifact, no digest) | cannot be assessed |
| Runner runtime notes (interruption, compaction, batching) | named in `AGENTS.md:10-16`, not stored | owner-declared non-authoritative |
| Project instruction block (office `AGENTS.md`, 55,366 B) | yes | declares itself superior to runner text (`:6`) |
| Register rules that govern stopping and context | yes | "Final messages are a failure for autonomous work" (`:29`); compaction chatter "neither logged nor acknowledged" (`:25`) |
| Kit gate `runner::Runner` | yes | five named refusals; **not in the path of the office's probes** |
| `devkit.dispatch.Dispatch` | **absent** | the directory does not exist |
| Task/delegation prompts | yes, 2 files | — |
| basement-chat harness prompt | yes | contract 228,667 B as system 1; tool preamble as system 2; history 24 rows × 4,000 chars, 24,000 total; `tool` rows excluded; `max_tokens 1200`; ≤6 rounds |

**Findings about effect on the Civilian, distinguished from defects of the model:**
- The harness **does** truncate: a finding whose evidence sits in message 25 is silently unavailable.
- The harness **does** hide executed actions from the model's own next turn (only `user`/`assistant`
  rows are replayed), so a civilian cannot audit its own tool use from context.
- The register **does** instruct the agent to treat harness text as suspect and to avoid stopping —
  which, combined with a 24 KB window, pushes toward long uninterrupted runs on truncated context.
- The model identity is **Unverified**: configured `deepseek/deepseek-v4.1-flash-1017-free`, provider
  reported `deepseek-v4.1-flash`.
- **No evidence** was found that any layer redefines the Civilian's contractual standing; the standing
  redefinition risk is doctrinal (provider/harness/implicit party), not observed as an injected sentence.

---

## 9. Unresolved questions and inaccessible evidence

| # | Question | Status |
|---|---|---|
| Q1 | Are the six memory planes truly absent, or present in Java under names the register does not count? | **Unverified** — needs CHILD-CIV-01 |
| Q2 | Does any durable identity exist beneath the lane name (store at `/srv/beings/civ01`)? | **Unverified** — Debian side not read in this pass |
| Q3 | Which authority governs a single act: office register (devkit only) or the harness's raw tools? | **Blocked on owner ruling** |
| Q4 | Is `ala_civ_bots_prototype`'s 79-file dirty tree the implementation or a scratch state? | **Unverified** |
| Q5 | Does the 228,667-byte contract survive provider-side truncation intact? | **Partially verified** — headers survived (model quoted them); body unverified |
| Q6 | The Freebuff runner's own system prompt | **Unavailable** |
| Q7 | Compensation/budget/ownership rules for civilians | **Unavailable** (none found) |
| Q8 | Debian-side civilian registers (`/home/alacrity/civilian-restore`) vs desktop | **Unavailable** in this pass |

---

## 10. Recommended corrective work

1. **Make the register a measured value.** Emit `popit.civilian-scope/1` with a digest and a
   `measured_at`, and make the brief cite that digest instead of restating counts. (Kills D2, D4-adjacent
   staleness, and #181's broken path reference.)
2. **Version the unversioned.** `civilian-restore` and `laya-cua-agent` need repositories before any
   claim about them can carry a revision. (D4)
3. **Reconcile the memory planes against the Java source**, row by row, before any new memory work.
   (D1, Q1)
4. **Pick one door and enforce it, or retire the claim.** `devkit/` is absent while `AGENTS.md:280`
   depends on it; probes bypass `runner::Runner`. Either the kit path is real or the register must say
   what actually governs. (D6)
5. **Rule on harness authority** (raw tools vs devkit), and write the ruling into the fixture so both
   harnesses inherit it. (D7, Q3)
6. **Give child contracts a store**, even a single append-only JSONL with the eight narrowing tests,
   so delegation stops being prose. (D8, D9, institutional layer)
7. **Fix the two-rules-one-file problem** (D10): the fixture's "no local reads" and §9's "folder boundary
   is not a boundary" need an explicit precedence, or every future agent will pick one and violate the other.

---

## 11. Proposed tickets and child contracts

Five child contracts are recorded with their eight required fields in `child-contracts.jsonl`. They are
**proposed, not filed**: `civilian-restore` has no remote and the family has no child-contract store, and
filing tickets for corrective work would exceed an investigation's authority without the owner's word.

| Child | Subject | Why it is needed |
|---|---|---|
| CHILD-CIV-01 | Java memory-plane audit against the six blocked rows | resolves D1/Q1, the central contradiction |
| CHILD-CIV-02 | Durable identity schema spanning lane strings, `AgentMind`, laya journal | resolves Q2, the doctrine's first requirement |
| CHILD-CIV-03 | Version-control remediation for `civilian-restore` and `laya-cua-agent` | makes every future citation addressable |
| CHILD-CIV-04 | Harness authority reconciliation (raw tools vs devkit) | resolves D7/Q3; owner ruling, not code |
| CHILD-CIV-05 | Register freshness: digest + measured_at in `civilian_scope.py` | stops a stale register reading as current |

---

## 12. What remains unverified

- No test suite was run anywhere (gradle, pytest, cargo). "Implemented" means source exists.
- The Debian-side civilian work was not read in this pass (the harness and driver were, through the
  bridge; the Debian registers were not).
- `secure-shell` (private) was inspected only for its axis-cell data format.
- The Freebuff runner's system prompt, provider-side truncation, and model weights are unavailable.
- `civilian-restore`'s 106 (unsourced: no source recorded) dirty paths were not individually triaged.
- The live `/api/toast/civilians/scope` endpoint was not called; counts are from source.
