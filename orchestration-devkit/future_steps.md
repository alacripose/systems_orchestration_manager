RE-AUDIT-APPLE-WAY.md The Apple way: vertical integration, the deletion schedule. And the first run Apple's operating philosophy is not a product category. It is four engineering commitments that appear across silicon, OS, SDK, and supply chain:

Vertical integration as a moat.

Apple designs the silicon (M-series, A-series), the OS, the SDK, and the system software together.

The 2026 reorganization under John Ternus and Johny Srouji makes this explicit: Srouji carries the new title "Chief Hardware Engineer," and the stated rationale is that in-house silicon lets Apple "deeply integrate software and hardware" and "avoid unnecessarily consuming precious compute resources".

The architecture is reusable across products by design: "a scalable architecture lets us reuse components across different products".

Co-design from day one.

Apple's "Pro Workflow" mechanism puts chip architects and software teams in the same room at the design stage.

So the unified memory architecture is shaped by system requirements rather than by an off-the-shelf component.

The reorganization collapsed functional silos;

industrial design, hardware engineering, and AI teams were merged.

And mid-level management layers were cut to shorten the command chain.

Aggressive legacy removal, on a schedule, with a named bridge.

Apple Silicon dropped x86 macOS support in three years.

Rosetta 2 is now in its final phase: macOS 27 is the last release with full Rosetta support, macOS 28 (expected fall 2027) will substantially stop supporting it.

And Apple has been surfacing system alerts in macOS 26.4/26.5 to give developers a named migration window.

The pattern is: hard break, temporary bridge, named end date, public notification.

Not quarantine-forever.

"It just works" as a hard constraint on the first hour. Setup, defaults, empty states, error copy, and recovery paths are designed with the same care as the hero feature. The 2026 macOS Golden Gate design language is a continuation: the UI is a designed object, not a rendering of a spec.

What this means for the family's situation
The family's rigid baselines are the inverse of the Apple way in three specific dimensions the audits do not name:

No vertical integration.

The stack is split across a Windows host, a WSL Debian guest, a physical Debian machine, a Node/mineflayer operation layer, a Rust devkit (17 modules), a Python legacy kit with a dispatch.py the current kit does not have, a Qt client that does not yet exist in client/.

And an AGENTS.md that multiple sessions race on (seq 32).

Each layer is owned by a different tool, and none can fix the others.

The Apple move is to pick one vertical and own every layer in it — not to carry six layers and call the sum a platform.

No deletion schedule.

The planet-* crates are quarantined, not deleted.

The Node mineflayer body is pinned as the "operation layer" (CUA-CIVILIAN-ACCEPTANCE §10).

The Python legacy kit is still on disk.

The WSL Debian guest "stands in for" the physical Debian machine (seq 37/64/73/82).

The work-outside-devkit finding repeats four times (seq 34/61/70/79) and is never resolved.

Rosetta has a sunset date;

the family's legacy has none.

The Apple move is to name a deletion date for every quarantined artifact and to announce it, not just record it.

No first-run experience.

The first thing a new session sees is a JSONL log with authority: non-authoritative on every row, a README that says "No Dispatch" in its own "What is not claimed" section, and a work-outside-devkit collision that repeats.

That is the opposite of "it just works." The swf-cell-runtime README is the closest thing to a first-run document the family has;

it should be the template for every project.

Gaps the audits do not name
Apple principle	Family state	Named in the audits?
Vertical integration (silicon → OS → SDK)	Split across 6+ layers, no shared runtime	No
Co-design from day one	Rust devkit, Debian store, MCP harness co-designed; Node/Python/WSL inherited	No
Aggressive legacy removal with a named bridge	planet-*, Node body, Python kit, WSL stand-in all quarantined, no sunset date	No — "quarantine" is treated as the end state
"It just works" first-run	JSONL + README contradictions + repeated collision findings	No
One product, many surfaces	Desktop, Debian, WSL, Node, Rust, Python treated as separate projects	No
Concrete next moves
Pick the vertical. The family's moat should be the Rust devkit + Debian store + MCP harness + receipt ledger + civilian model. The Node body, Python legacy kit, WSL stand-in, and planet-* crates are migration debt, not part of the product. Name them as such.

Publish a deletion schedule. One date per quarantined artifact, with a migration path and a public notification (a deletion-schedule.md in docs/, cited by every README). The Rosetta model: hard break, temporary bridge, named end date.

Write the first-hour experience.

The first devkit-example command a new user runs should produce a receipt, a frame.

And a named refusal — in under five minutes, on a clean host.

That is the "it just works" bar.

Fix the AGENTS.md race (seq 32) before anything else. Vertical integration is impossible with a governance file that one session removes from under another.

RE-AUDIT-NVIDIA-WAY.md The Jensen Huang / NVIDIA way: the long bet, the ecosystem moat. And the reference architecture NVIDIA's operating philosophy is not "AI." It is five platform-engineering principles that Huang has carried for two decades and that are now the organizing logic of the company:

The long bet, carried before it pays. Huang bet the company on CUDA in 2006, when the market for GPUs was gaming and the market for CUDA was "nobody." GTC 2026 marked CUDA's 20th anniversary;

Huang described it as "the flywheel driving accelerated computing" and "the platform that supports every single phase of the AI lifecycle". The bet was carried for over a decade before deep learning made it pay. The principle: pick the platform shift the rest of the industry has not committed to, and commit to it for years.

The ecosystem is the moat, not the chip.

CUDA is a 20-year investment in compilers, libraries, profilers, documentation, samples, and community.

The CUDA-X libraries are the "crown jewels" of the company.

Competitors can make faster chips;

they cannot copy the ecosystem in a quarter.

The principle: build the tools, the libraries, the docs, the samples, and the community;

the ecosystem becomes the product.

Full-stack co-design.

NVIDIA designs the GPU, the CPU, the interconnect, the storage, and the software together, not as separate layers.

The 2026 blog on memory explicitly states: "NVIDIA intentionally designs GPUs, CPUs, networking, storage and software together to get more useful work from memory at every layer of the AI factory".

Vera Rubin is described as "the entire system, vertically integrated, complete with software, extended end to end, optimized as one giant system".

Ship the reference architecture, let others build on it. The Vera Rubin DSX AI Factory reference design (March 2026) is a complete, repeatable blueprint for building and operating AI infrastructure, with a published digital-twin blueprint (Omniverse DSX) so partners can design and simulate before they build. The reference is the product;

the derivatives are the market.

Define the category, don't compete in it.

NVIDIA did not enter the "GPU market";

it defined "accelerated computing." It did not enter the "AI chip market";

it defined "the AI factory." The category name is the strategy.

What this means for the family's situation The family has NVIDIA-shaped pieces and anti-NVIDIA-shaped pieces. And the audits name neither the thesis nor the category:

The long bet is not named.

The family is building CUA automation, a civilian model, a Rust devkit, a Debian store, an MCP harness.

And a receipt ledger — but none of these is declared as "the bet." The log shows the work;

it does not show the thesis.

The Huang move is to name the bet — "civilian-backed agents on real machines" — and commit to it for years, publicly, in the register.

The ecosystem moat is real but undocumented.

The devkit's receipt discipline, the AGENTS.md rules, the cellular_generativity document, the CUA-CIVILIAN-ACCEPTANCE contract.

And the swf-cell-runtime README are all ecosystem pieces.

They are not presented as an ecosystem;

they are presented as separate projects.

The CUDA move is to name the ecosystem, document it as one thing.

And ship a "first hour" experience for it.

Full-stack co-design is partially present and partially absent.

The Rust devkit, Debian store, MCP harness, and (when it exists) Qt client are co-designed.

The Node body, Python legacy kit, WSL stand-in, and planet-* crates are inherited.

The NVIDIA move is to declare which layers are in the reference stack and which are migration debt.

No reference architecture is published.

The SECURE-SHELL-RESTORE@1 documents are the closest thing, but they are not presented as a reference architecture. The DSX move is to publish "Restore@1" as the reference civilian-agent runtime, with a named shape, a named first-run.

And a named deletion schedule for everything not in it.

No category is named. The family is not "the secure shell project" or "the SWF renderer project" or "the CUA devkit project." It is all of those, which means it is none of them. The Huang move is to name the category and make every project a reference implementation of it.

Gaps the audits do not name NVIDIA principle	Family state	Named in the audits?

The long bet, carried for years	Work is present;

thesis is unnamed	No Ecosystem as moat	Pieces exist;

not presented as an ecosystem	No Full-stack co-design	Partially present;

migration debt mixed in	No Ship the reference architecture	Restore@1 is closest;

not published as reference	No Developer's first hour is the product	First hour is a JSONL log	No Define the category	No category named	No Ship on a cadence	Selftest grew 55 → 120 in one session;

cadence real, framing absent	No Concrete next moves Name the thesis, in the register.

One paragraph, one owner decision: what is the family building, and what is the multi-year bet?

Every project in the roster should be classifiable as "in the bet" or "migration debt."

Publish Restore@1 as the reference architecture. Not as a planning document, but as the reference implementation: Rust devkit + Debian store + MCP harness + Qt client + receipt ledger, with the Node body and Python legacy kit explicitly named as migration debt with deletion dates.

Build the first hour.

The first devkit-example command should produce a receipt, a frame.

And a named refusal — in under five minutes, on a clean host.

The swf-cell-runtime README is the closest thing to a CUDA sample the family has;

it should be the template.

Define the category.

The family has enough pieces to name a category.

"Civilian-backed agent runtime" is one candidate;

the owner should choose one and use it in every document, every ticket, and every README.

Ship on a cadence. The family already has a cadence (selftest counts, seq numbers, revision numbers). Make the cadence a public commitment: one reference release per quarter, with a named deletion and a named addition each time.

RE-AUDIT-CUA-ESSENCE.md
The purest essence: accessibility-tree-first, hybrid, irreversibility-aware, REPL-shaped
The question is not "what is the best CUA framework." It is what is the smallest, most honest interface between a developer and a computer that makes the developer faster, without pretending to be the developer. The December 2026 evidence converges on four technical commitments and one interaction shape:

Accessibility-tree-first perception, with vision as fallback.

The evidence is now unambiguous.

hypruse reads the AT-SPI accessibility tree over D-Bus to target controls by name with exact coordinates.

And notes that the OSWorld benchmark — the standard computer-use benchmark — reports the accessibility-tree-plus-screenshot combination as its best configuration.

Agent-S tags each tree element with an id because MLLMs "lack an internal coordinate system," lifting OSWorld success from 11.2% to 20.6%.

The accessibility tree gives exact element identity;

pixels give visual state.

The right configuration is tree first, pixels as confirmation, zoom as fallback.

MCP-ARIA as the standardization layer.

The MCP-ARIA architecture (July 2026) uses the Model Context Protocol as a unified transport and schema layer between heterogeneous accessibility frameworks and LLM agents.

It exposes ARIA-aligned roles, labels, states, and focusable-element hierarchies through a platform-independent representation.

And its latency-optimized pipeline reduces round-trip overhead below 120 ms, compared to 1,840 ms for screenshot-based alternatives.

The contract is structured, not pixel-based, and it is the interoperability layer civilian agents need across Debian, macOS, and Windows.

Irreversibility-aware speculation.

HybridSpec-CUA (December 2026) places review boundaries by irreversibility, not by state change.

A weak model proposes tool calls;

pre-execution checks withhold only calls with explicit indicators of irreversible risk;

state-changing calls remain eligible for speculation;

periodic review assesses progress from observed outcomes.

It reduces strong-model token usage by 87.8% compared to using the strong model throughout execution.

The lesson: reversibility is the right review boundary, and it is compatible with a ticket-and-receipt discipline.

Undo is structurally under-addressed.

A 2026 paper on trustworthy computer-use agents types irreversibility explicitly: physical (deletion without backup), social (messages already read), economic (refund windows), and information-level (content that cannot be unobserved).

The HybridSpec-CUA approach avoids rollback assumptions;

Secure-CUA records possible partial effects rather than pretending to reverse them. The family's receipt ledger is a before/after evidence system — it is one step from being an undo system. The missing piece is a command that reverses a reversible action and records the reversal as a receipt.

The interaction shape is a REPL, not an app.

The fastest developer interface is a command line that can see the screen and a palette that can act on any window.

agent-cu, autocomputer, and agent-ctrl are all small, single-purpose Rust CLIs that compose.

The family's devkit-example is already this shape;

it needs to be the only shape, with MCP as a secondary interface for other agents.

What the family already has, and what it lacks
The swf-cell-runtime README and the devkit log together show the family has a working primitive set — for SWF playback, for receipts, for refusals, for before/after evidence. That is the shape the CUA essence calls for. What is missing is the CUA-specific primitives:

Essence principle	Family has	Family lacks
Accessibility-tree-first	No tree snapshotter	AT-SPI2 snapshot + MCP-ARIA JSON
MCP-ARIA schema	Loopback transport (seq 50), no schema	JSON-LD ARIA-aligned roles/labels/states
Irreversibility boundary	Scope-based gate	reversibility field on the ticket
Undo primitive	Before/after receipts (seq 44/47); withdrawn claims (seq 48)	cua undo that reverses an action and records the reversal
REPL, not app	devkit-example CLI; MCP loopback	Single cua binary with subcommands
First-hour experience	swf-cell-runtime README	README stale (30 selftests vs 120)
Gaps the audits do not name
Gap	Evidence	Current state
No accessibility-tree perception	hypruse, Agent-S, OSWorld best config	Node mineflayer body (CUA-CIVILIAN-ACCEPTANCE §10)
No MCP-ARIA schema	MCP-ARIA JSON-LD, <120 ms round-trip	Loopback transport (seq 50), no schema
No irreversibility boundary	HybridSpec-CUA, 87.8% token reduction	Scope-based gate, no reversibility field
No undo primitive	Typed irreversibility, partial-effect recording	Before/after receipts; no reversal command
No single cua binary	agent-cu, agent-ctrl, autocomputer are one CLI each	Devkit has 17 modules, no single cua entry point
No first-hour experience	CUDA sample pattern	devkit-example; README stale
Concrete next moves
Build the cua binary. Subcommands: snapshot (accessibility tree → MCP-ARIA JSON), act <ref> <verb> (single ticketed action), receipt (what happened), undo (reverse the last action), diff (what changed). This is the telescope and the primitives in one artifact.

Snapshot AT-SPI2 on Debian/WSL first.

Emit MCP-ARIA-compatible JSON-LD.

Latency target: under 200 ms per snapshot on the target machine.

This is the perception contract the audits lack.

Add reversibility to the Axis ticket.

Classify every action as reversible, state-changing-recoverable, or irreversible; only the irreversible class requires synchronous review before execution. This is the HybridSpec-CUA boundary, compatible with the existing ticket-and-receipt discipline.

Make undo first-class in the receipt ledger.

Every action that can be reversed should produce an undo receipt when reversed. The seq 44/47 before/after pattern is already undoable evidence; it needs a command.

Write the first-hour experience. cua snapshot on a clean Debian host, cua act on one element, cua receipt showing the before/after, cua undo reversing it. Under five minutes, on a clean host.

That is the CUDA sample for the family.

Cross-cutting note: All three files converge on the same two blocking items from the log: seq 32 (multi-writer revocation race) and seq 53 (unverifiable frame signatures).

The Apple way cannot ship a first run with a governance file that one session removes from under another;

the NVIDIA way cannot publish a reference architecture with receipts that a third party cannot verify;

and the CUA essence cannot build an auditable cua undo without signer identity and session-scoped revocation.

Those two fixes are the precondition for every other move above.