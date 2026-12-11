# The family session archive read, 2026-12-11

**Agent:** Buffy, a civilian orchestrating agent. Ala is the owner and is not in this chat.
**Delegation:** another agent, Buffy, on the owner's standing instruction: "you need to use the family
session archive tools to make planning tickets for everything in the family."

```
owner_verbatim (relayed, provenance relayed-by-buffy):
"you need to use the family session archive tools to make planning tickets for everything in the family."
```

## 1. The archive, read with the family's own tools

The archive is the Freebuff desktop store set. The family names it in two places:

| Tool | File and line | What it states |
|---|---|---|
| store probe | `probes/freebuff_store_probe.py` line 3 | `base = ~/.config/freebuff-desktop/projects` |
| transcript probe | `probes/buffy_transcript.py` line 40 | `APP_DB`, the same folder |
| transcript probe | `probes/buffy_transcript.py` line 65 | copy `desktop-v2.db` with `-wal` and `-shm`, then open the copy |

Python is not an execution surface in this office, so the read is `probes/session_archive/src/main.rs`.
Line 45 names the same root. Line 112 always makes a fresh copy of the three files, because a
read-only open of the main file does not replay the write-ahead log. Line 415 censuses by role,
`origin` and `steering`.

One run read every store. There is one batch, not a sample.

| Measure | Number |
|---|---|
| stores | 20 |
| sessions (threads) | 70 |
| messages | 3,782 |
| messages with role user | 1,889 |
| typed turns, `origin` empty | 1,435 |
| typed turns that carry text | 1,397 |
| program-sent turns, `origin` mission | 454 |
| first message | 2026-10-06T11:00:08Z |
| last message | 2026-12-02T22:28:17Z |

The origin field is the rule, not my reading of the prose. The 453 program turns are slash commands
(`/research`, `/review`, `/audit`); the 1,397 typed turns are sentences. A turn with no text part is
counted as typed but gets no row, because there are no words to keep.

**A limit that matters here.** The office's own store
(`systems_orchestration_manager-1bae...`) holds 17 threads and **0** messages. This chat is not in
the archive in message form. Its 2.8 MB write-ahead log carries thread state, not turns.

## 2. Rows and tickets

One row and one planning ticket per typed turn with text.

| Product | Count |
|---|---|
| authority rows | 1,397 |
| planning tickets | 1,397 |
| ticket writes refused | 0 |

The rows are one register, `logs/authority/2026-12-11-session-archive-owner-turns.jsonl`, 2,481,225
bytes, `blake3:61dfb1cd8ded2c8a80af0770851360f8af9366208d098f4642309f41acccc414`.
Each row carries `owner_verbatim` (the turn's text part, decoded byte for byte), `at` (the turn's
timestamp), `session` (the thread id), `turn` (`seq N`), `source` with the store, `ticket`, `clause`
(3, 16, 17, 41, 45), `what_i_did` in my words, and two Ed25519 signatures over the claim digest.
The claim is the row with sorted keys and no signature fields; the first row was re-parsed and
re-signed as a round-trip check, and both the digest and the first signature were reproduced.

Tickets are in `tickets/archive/`, one markdown file per turn, each with the seven clause 17 items.
By project:

| Project code | Tickets |
|---|---|
| SHPLOINGUS | 612 |
| OPENLOCK | 481 |
| ALACIVBOTSPROTOTYPE | 114 |
| ALAPACKAGEDESIGNER | 57 |
| PLANET | 53 |
| AGENTGODFILES | 41 |
| 35302103 | 28 |
| PORTALSHELL | 10 |
| TESTPORT1 | 1 |

Every ticket was written through the door before its row, as clause 16 requires.

## 3. The three statements at risk

The last audit named three. I searched the archive for each one's words: **no turn in the 20 stores
holds any of them**. So each is recovered from its own surface bytes, and the surface decides what
the row may call it.

**Statement 1.** Not owner speech. The line is one of six example bullets under "1.7 Steering
instruction" in a contract:

```
Don't implement that approach; inspect the existing source first.
```

`blake3:08a6cbb9…` line 75, document FWCA-001-B, "mid-work steering contract". The ten lines above it
read "Examples:" and list five more instruction-shaped sentences. The last audit counted it as a clear
owner directive. The bytes say it is an example in a contract. Row:
`logs/authority/2026-12-11-session-archive-recovered.jsonl` line 3, `authority: contract-text`,
`state: refused-owner-field`.

**Statement 2.** Not owner speech, and not a title. The line is a reference entry in a design
document:

```
Resident Evil Village: pacing and story format, tension and relief, exploration, progression.
Structural only. Not its plot, characters, places or encounter order.
```

`blake3:0fe1d2eb…` line 30, under "2.2 References are distinct and never interchangeable or copied
whole." Row: same register, line 4, `authority: design-reference`.

**Statement 3.** Owner speech, and the surface says so:

```
buffy also needs a mission prompt for connecting to the call like you have with mcp and staying
connected so you me buffy and qwen can all work together.
```

`prompts/2026-12-01-buffy-commons-mission.md`, `blake3:32875643…`, line 3: "Owner instruction,
verbatim". Row: same register, line 1, `authority: owner`, `source.kind: prompt-file`. Its provenance
is `relayed-in-prompt`, which is weaker than a session turn and stronger than a paraphrase.

So the count of statements at risk is **one**, not three. Two were never owner speech. That is a
correction of the last audit, made from the bytes rather than from its summary.

## 4. The fixture change, as an owner row

Row: same register, line 2, code `fixture-manual-lines-and-removal`.

| Field | Value |
|---|---|
| `owner_verbatim` | "I manually added those lines to the permanent fixture. The removal is correct for authority. Model reasoning is not owner text. The block at HEAD is the registered version. The missing step was the digest recomputation." |
| commit | `e6f8b5b`, 2026-12-08T20:56:48-07:00 |
| artifact after | `AGENTS.md`, `blake3:79b7a9e1…`, 53,735 bytes |
| block after | `blake3:b212e425…`, 14,003 bytes |
| removed lines | the nine-line "An example of a system message is here" passage, kept in `artifact_change` |

The provenance is `relayed-by-buffy`. The row says so and does not claim the words came from a turn.

## 5. The 169 rows the last audit could not trace

This read could not reproduce the number 169. It found **61** rows that carry owner words in a
top-level field, across 43 registers. It traced **0** to the archive.

The reason is mechanical. The last audit's reader, `probes/registry_sweep/src/main.rs` line 426,
takes `owner_verbatim` by scanning the line's text. This read parses each line as JSON and requires a
top-level string field. A text scan also matches a key inside a quoted blob. The archive also holds
138 lines that contain a `"verbatim"` key, and most of those are not owner rows.

The reason the traces are zero is different, and it is not a search failure. The same search finds a
known archive turn:

```
store 35302103-…  seq 7  role user  2026-10-30T09:28:52Z
"everything needs to live in a project folder in my documents"
```

The 61 rows quote owner words from the office chat, and the office chat is not in the archive
(section 1). Each of the 61 is listed in `evidence/2026-12-11-owner-row-trace.json` with its opening
words and the search that found nothing. None is marked traced. That is a red result with a named
cause, not a zero.

## 6. Numbers

| Measure | Number |
|---|---|
| archive sessions read | 70 |
| owner turns read | 1,397 |
| batches | 1 |
| rows created | 1,401 (1,397 turns, 4 recovered) |
| tickets created | 1,397 |
| rows traced | 0 |
| rows still untraced | 61 |
| statements at risk | 1 (was 3) |
| registers written | 2 |
| ticket writes refused | 0 |

## 7. Limits

1. Eleven of the 20 stores hold no typed turn. One of them is this office, with 17 threads and 0
   messages.
2. The 38 typed turns with no text part carry no row. They are counted, not dropped silently.
3. The office chat is not in the archive, so the 61 readable owner rows cannot be traced to a turn by
   this read. The searches are recorded.
4. Ticket ids are derived from the store name. The store named only by a UUID gets the code
   `35302103`.
5. The ratcheter is not built in this turn, as instructed.
