# Civilians investigation — record set

Contract: *Civilian Systems — Evidence-Expanding Investigation Contract*, accepted 2026-12-08, twelve
sections. The contract text as received is the owner's message of that date; sections are cited by number
(§3.2 scope record, §6 evidence classes, §7 domains, §9 reporting, §10 completion).

| File | What it is |
|---|---|
| `REPORT.md` | the report in the twelve required sections (§9) |
| `CORRECTIVE-WORK.md` | what was actually changed this pass, its verification, the filed tickets, and the Java-runtime boundary |
| `tickets/` | the issue and PR bodies filed from this investigation, plus the receipt-redaction script |
| `verdicts-memory-and-identity.md` | the seven verdicts (six memory planes + durable identity) against `V4` §7.1/§7.2, quoted `file:line`, plus the register counts measured at `popit-shell` `cfa81a0` with the brief-vs-register divergence |
| `scope-expansions.jsonl` | one row per discovery, in the §3.2 field set: discovery id, parent, evidence, description, relevance, newly included subjects, actions, unresolved dependencies, status |
| `child-contracts.jsonl` | five child contracts, each with the eight §5 fields; all marked **proposed** |

Evidence classes used throughout: Observed / Documented / Inferred / Unverified / Contradicted /
Unavailable (§6). Nothing in this directory was produced by modifying a production system; no ticket was
filed and no test suite was run.

Systems examined and their observed revisions are in `REPORT.md` §2. The memory/identity question is
**settled by evidence** in `verdicts-memory-and-identity.md`: four of the seven register rows are wrong or
too strict when measured against the requirement the register itself cites, and three are correct.
