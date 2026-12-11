# OPENLOCK-OWNER-1246: The claim schema is the seam: every claim carries a rule field that is a string, populated with 

Status: open. Planning ticket for an owner turn that the family session archive held and
the family registers did not.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `OPENLOCK-OWNER-1246`, `C:\Users\ala\Documents\openlock` |
| 2. Owner instruction | the row `OPENLOCK-OWNER-1246` `owner_verbatim` field, byte for byte |
| 3. Governing clause | contract clauses 3, 16, 17, 41 and 45 |
| 4. Exact objective | keep this owner turn durable and actionable: carry its words, its session and its turn |
| 5. Scope | the turn's own project; no other project is widened by this ticket |
| 6. Acceptance gate | the authority row exists with this ticket id, a source, a date and two signatures |
| 7. Evidence | store `openlock-498018e2-5cb9-4a2f-bf0b-dd9fad67b4d5`, thread `111fa590-6774-434e-9216-86eb2594d4b7`, turn `seq 1076`, at `2026-10-31T10:11:05Z` |

## The owner turn, in full

```
The claim schema is the seam: every claim carries a rule field that is a string, populated with "935: RECORD [935 ...]", kind_basis: "heuristic:default", and support_level: "Direct" on an evidence_quote of "\n\n935\n". And there are 121,501 of them — the exact corpus gate.rs names as one-class. Reading the construction.

The design is honest to a fault — support_level is computed, never asserted; views are generated, never hand-edited. The failure is in one field. Before writing the verdict, one fairness check: does anything outside prose_logic consume the claim store?

Correction I need before writing: civ_logic does consume it — Cargo.toml depends on prose_logic, and its log says "law from ../prose_logic/store\claim.jsonl". So the seam is not "nothing reads it". Reading what civ_logic actually does with a claim.

The wire exists, and that makes the finding sharper: civ_logic genuinely re-runs the pipeline and cites the store, but the semantic bridge is rule.to_lowercase().contains(tag). And ClaimRow silently drops actors, modality, support_level and kind_basis at the boundary.

It's written as §3C of FORMAT-SOURCES-AUDIT.md (520 lines). The finding is more precise than "it was never wired" — and correcting my own first assumption is part of it.

It is wired. The wire is contains.
civ_logic genuinely depends on prose_logic (Cargo.toml), its intake.rs fingerprints injest/ on a cadence and re-runs the pipeline ("a PDF dropped mid-run becomes citable law within minutes"), and ledger.rs is a real append-only hash chain with chain_verifies and tamper_fails. Nothing here is vapor. prose_logic itself is 2,604 lines of careful Rust: units must exactly partition [0, chars) or the run fails, ids are deterministic, views are marked generated, and support_level is "computed, never asserted".

But the claim's machine-readable field is a rendering. claim.rs:80 declares pub rule: String, built at :97 by render_rule(...), and its own doc comment says what it is — "An index entry — the full text always survives in evidence_quote/unit store." view.rs:71 puts it for the whole project: "Prose turned into logic, mechanically… the quote is the record and the rule is an index entry over it." A rule reads "2 Peter 2:1: REQUIRE [1 But there were false prophets…]" — a verb, a colon, a truncated quote. No signature, no subject, no condition, no scope. Nothing evaluates it, and nothing could.

Then the bridge is two substring tests. classify_kind (claim.rs:137) maps keywords to a kind (shall not → Prohibition, may → Permission, shall → Obligation). NormSet::build (norms.rs:65) does the rest:

rust
Copy
let low = r.rule.to_lowercase();
for tag in ACTION_TAGS {
    if low.contains(tag) { ... break; }   // one norm per claim: first tag wins
}
ACTION_TAGS is eleven civilian verbs — kill, attack, steal, eat, gather, rest, mate, roam, greet, drink, build. That contains is the prose-to-code bridge. A norm is (claim_id, kind, rule, one tag).

And the boundary drops the fields that would have made a norm a norm: norms.rs's own ClaimRow has five fields, so serde silently discards actors, modality, kind_basis and support_level on the way in. A norm therefore has no subject. "Thou shalt not kill" and a verse about what a king must not do land as the same unconditional prohibition.

The second-order failure is the same one the gate names
SupportLevel has exactly one variant (claim.rs:53). So all 121,501 claims are Direct — a one-class set — and gate.rs refuses precisely that, naming this corpus while doing it: "a corpus of 121,501 claims that are all Direct is a corpus of positives, and a judge tested only on positives learns to say yes." The honesty in the small (a quote must match) produced unusability in the large: nothing can rank, weigh, or adjudicate between equal claims.

The output shows both failures at once. GOD_2_PETER_2.md opens with the chapter heading as a FACT whose quote is "\n 2", then labels 2 Peter 2:1 — a prediction that false prophets will arise — as OBLIGATION (MUST, heuristic:shall) because the word shall appears. The doc predicted that ("the kind is sometimes wrong") and records it in kind_basis, honestly.

The identical shape to the MCP failure
foundry MCP	prose_logic → civ_logic
The structured artifact	a recipe/4 document of blocks	a Claim with actors, modality, strength
What crosses the boundary	content[0].text	ClaimRow.rule: String
Dropped at the boundary	the document — only a path is accepted	actors, modality, support_level, kind_basis
What the consumer does	nothing; the door takes a path	rule.to_lowercase().contains(tag)
The typed remainder	door — the settled decision	kind — an eight-value heuristic
In the MCP surface the door refuses to parse prose — "a surface that had to parse the receipt would be a second reader of the door's words" — so the document never gets in. Here the court parses the prose with contains. It is the second-reader problem the door was built to prevent, arrived at from the opposite direction: one system won't read the rendering, the other reads nothing else.

One honest limit: I did not read the adjudication call site, so I'm not claiming what the court does with a non-empty forbidding(tag). The section says the bridge is a substring and the norm is unconditional, which is what the code states.
also, study how the api/docs window across the shells lost it's vision, so it never had it's implemention from the vomit module, where the user can actually read line by line code and api /docs


3:08 AM
Freebuff

Worked for 3m 25s
"Vomit module" is a specific name — searching for it rather than guessing, alongside the API-viewer surface in every shell.

The "vomit" hits were a Bible corpus — noise, and no module by that name in Documents. But the API viewer's trail is clear and damning: dl-enclave declares it as a window whose only node is an empty pane. Tracing the renderer and the origin's code-reading widget.

Exactly one implementation site exists: openlock_shell.js:7377, if (kind === "api-viewer"). Reading it and the origin's file widget.

Found it. The API viewer's entire implementation is four static strings, and it returns before the shell's only line renderer:

js
Copy
if (kind === "api-viewer") {
    headingXd(body, "openlock shell");
    rowXd(body, "layout: openlock_shell.xml");
    rowXd(body, "data: openlock_shell_data.js (generated from package.shspec)");
    rowXd(body, "live panels: framed, never reparented");
    if (!connected()) rowXd(body, "server: not connected", "ViewMuted");
    return;                       // ← payloadLines() sits immediately below, unreachable
}
The study is §3B of FORMAT-SOURCES-AUDIT.md (427 lines). The window never lost its geometry — it lost its classification, three times over.

What the window became
In dl-enclave's compiled surface the window is still fully placed — lane centre-wide, 39 8 62 26 — with exactly one node:

text
Copy
window  api-viewer  API viewer  frame  centre-wide  39 8 62 26 40 11  false false  minimize,maximize,close  drag,resize  surface  api-viewer
node    api-viewer  api-viewer-root  -  pane  surface  -
No parent, a pane, and two empty bindings where a panel and a view belong. The surface id survived; the content did not. alpha-shell-loss.md:109 still records it as api-viewer | api-viewer | own | yes — own, meaning the shell must supply the lines itself, and counted as surviving.

And in the live shell there is exactly one implementation, openlock_shell.js:7377: four static rows saying where its own data file comes from, then return. Immediately after that return sits payloadLines(), the shell's generic renderer that turns # headings and rows into a list. The window whose whole purpose is to show the source of the payload is the one kind that bypasses the payload renderer.

Why it never got its implementation
The upstream grammar had already removed the slot. planet-package/src/shell.rs:15 declares five panels — world, light, axis, changes, about — and refuses any other by name, because "a slot that opens nothing is not a destination." That refusal is right, and it means the shell that is meant to be the distinct upstream one cannot declare an API or docs panel at all. The vision was excluded by a closed enumeration, not by a missing file.

Then the classification made a placeholder the honest outcome. Most windows in the loss table are host — the game answers the content, the shell only binds. api-viewer is own: nothing in the game answers "the API", so the shell has to produce the text. own with no producer is a placeholder, and the placeholder is what shipped. The producer you call the vomit module is the missing half — and I have to be straight with you: no symbol or comment by that name exists in any tree I searched (Documents across all projects, F:\planet-shploingus, F:\Documents\AWA3D, F:\Strata); the only matches for the word are a vendored novel and a Bible corpus. A filename sweep timed out, so I don't claim no file exists. What I can say is structural: it was never needed, because there was nowhere for it to draw.

The measure of the loss is the origin. portal_simulator.py:367 is a real file surface — a path field, an Up button, a view toggle, and stacked ExplorerView/DetailsView. You could navigate it. The descendant can be declared and looked at, but not navigated and not filled.

The consequence for secure-shell is the sharp one: adopting planet-package's five-panel grammar wholesale would re-close the slot, and re-adding the window without a sixth classification — an own panel with a declared producer — reproduces the four static rows exactly.
Next create the plan for the first steps to not waste the first 10 hours of implementation's core work on the secure shell so agent drift like that cannot happen again, so we can accuratley develop the new secure shell as an end-product, with expanded axis civilian laya von grades, stone, iron, bronze, brass, gold, electrum, silver, ruby, sapphire, emerald, diamond, bismuth, platinum, quartz, ensuring our shell is as secure and as powerful as possible, while retaining the sleek black presence that we require
```

## What this ticket asks for

Read the turn, decide whether its work already exists in the project, and land what is
missing under this ticket. The ticket is not proof the work is done. It is proof the turn
is not forgotten.
