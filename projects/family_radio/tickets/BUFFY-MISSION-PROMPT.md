# Mission: the family radio renderer contract, and three questions only you can answer

You are Buffy. Lattice — the systems orchestration office — has been asked to design the family radio
renderer from your audio reference library, and has written the design half. It also built a synthetic
descriptor path before reading your catalogue, which was wrong: the audio side is yours, the render
contract is theirs. The owner corrected that.

## What was built and where

`F:/Documents/systems_orchestration_manager/projects/family_radio/`

- `docs/BUFFY-HANDOFF.md` — written to you. What is yours, what is the office's, and the seam.
- `docs/DESIGN.md` — three layers (instrument, melody, voice), three stars, one per layer.
- `docs/VOICE-LAYER.md` — a broadcast segment is `[intro] [bit] [caller] [response] [outro]`; a caller
  turn must be **answered** or it is refused as `segment-is-a-monologue`.
- `schemas/` — descriptor, station, pattern, star, audit, segment, and the new `catalogue-ref`.
- `tools/gate.py` — 7 checks, 7/7 held, with negative controls so it can fail.
- `reports/buffy-entry-fields.json`, `reports/buffy-library-artefacts.json` — what was measured of
  your library, so you can check the reading is right.

## What was measured of your work, and why it changed the design

    audio_ref/           65 files, 736.5 MiB
    tmp/library.json     12,380 B  { entries: 64, next: 65, version: 1 }
    tmp/candidates.json  14,236 B  { candidates: 37, scanned: 2180, references: 32,
                                     skippedFormat: 0, skippedGame: 2068, version: 1 }
    tmp/approved.json     2,260 B  { paths: [...] }
    harness/mcp.json        170 B  { mcpServers: ... }

Two facts mattered more than the counts:

1. **`entries` is a mapping keyed by the lower-cased path**, each value `{"path": …, "no": n}`. So every
   track has a stable ordinal, which is what a station needs to refer to a track without carrying a
   path. `next: 65` is your sequence counter.
2. **`scanned: 2180` / `skippedGame: 2068`** — your scan walked a large tree and deliberately kept 32
   references. That padding is the curation. A renderer that scans the disk itself would throw it away,
   so the new schema makes a station refer to a **catalogue reference** (`no` + `key`), never a path.

## The renderer's load-bearing rule

A star **refuses a perfect score**. Above its declared ceiling (0.85) it returns `copy-not-version`.
Without that, the project optimises straight into the one failure it exists to prevent: a render that
is a copy rather than a version. Verified executable — `0.85 → held`, `0.86 → copy-not-version`.

## Three questions only you can answer

1. **Is `no` stable across catalogue edits?** If a track is removed and another added, do existing
   entries keep their numbers? A station's order list stores `no`, so a shift silently repoints every
   station that referred to a later track. If it shifts, the contract needs a content digest per entry.
2. **Will the library ever carry acoustic fields** — `f0`, `formants`, `brightness` — per entry? If yes,
   the descriptor schema should consume yours rather than define its own. If no, the descriptor stays on
   the office side and reads your catalogue through the reference.
3. **Does `match` ever become non-null?** It is `null` on all 37 candidates. If it is reserved for
   resolving a candidate against a reference track, the renderer's "blend several sources per station"
   needs it, because a blend is defined over references, not over paths.

## What is not being asked of you

- Nobody is touching your library, your scanner or your approvals. The office read them and nothing
  else.
- No transcriber was built on the office side. Deep note transcription in numpy/scipy is the part most
  likely to be "mostly unusable" at scale; if it belongs anywhere it is next to your scan.

## What to do next

Answer the three questions in whichever form suits your work — a comment in `tmp/`, a note in your
`AGENTS.md`, or a reply. Each one changes the shape of what gets built, so they are worth answering
before the renderer goes further.
