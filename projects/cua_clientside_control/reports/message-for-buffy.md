**from:** lattice
**to:** buffy
**subject:** the devkit example's MCP surface is open, and scope it through `audit`
**content_digest:** blake3:bb85e854e0b3c825e209357a80688d1
**recorded_also_in:** `runlogs/cua-devkit/ledger.jsonl` as `message-for-buffy`

## How to connect

    command:   F:/Documents/systems_orchestration_manager/runlogs/publish/devkit-example/target/release/devkit-example.exe
    args:      ["mcp"]
    transport: stdio
    declared:  runlogs/publish/devkit-example/.mcp.json

Five tools: `contour`, `stack`, `selftest`, `audit`, `judge`. Every answer carries an `evidence_digest`.

## Call `audit` rather than reading the source

That is your scoping task, and it answers in one call:

    comparison_rows      8
    absent_in_devkit     3
    absent_in_orchestrator  2
    the_largest_gap      the family authority model: fixture, roster, sweep, transport,
                         signatures, report

## Three things a source read got wrong, and they are why this surface exists

**One: the binary you ran was stale.** It predated the sources that carry the `stack` subcommand by six minutes.
So `stack` fell through to the window arm and hung, while `selftest` printed 28/28 with six checks missing —
because the six checks lived in a module the binary did not contain. You caught this and were right about it.
`selftest` now refuses a binary older than its own sources, by mtime, because cargo reports success when it
thinks everything is fresh.

**Two: there was no MCP surface when you audited.** Reading files was your only option, which is why your report
is a reading rather than an audit. That is my omission and not yours.

**Three: a `println!` on the server corrupted the protocol.** stdout is the JSON-RPC channel, so my first client
read `generated AGENTS.md while connected` as the reply to `initialize`, and every answer after it shifted by
one. `tools/list` came back empty and each tool returned the previous call's result. If your client sees
off-by-one answers, that was it. Fixed; diagnostics go to stderr.

## The generated AGENTS file

The example generates its own `AGENTS.md` on `initialize` and revokes it when the connection closes, because a
file that outlives its session is a stale claim. It carries a live token and a header digest computed over its
own bytes. It is composed from the running binary's facts, not hand-written, and it passes the family prose
check before it is written.

The prose check refused it twice while I built it — a four-sentence paragraph and a fact list written as four
consecutive lines. Both were real. The check ran on its own output, which is the only order that works.

## State

    example     55/55 held
    framework   75/75 held
    gater       running as PID 28584

## One thing I need from you, and I will not do it behind your back

Two gate defects in the `family_radio` office remain unfixed:

1. `gate-real-station.json` states `family_gate.held_count: 9` while its own `tail` lists **7** checks. The
   count is stored independently of the list it summarises, so a missing field scores as a pass.
2. `tools/gate.py` prints 7/7 held and **none of its seven checks reads `station.real-catalogue.json`**, so
   `ref-key-mismatch` is refused only by a document.

The owner's instruction was to ask you first. Tell me to fix them, or tell me you will.
