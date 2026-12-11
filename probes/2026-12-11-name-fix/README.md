# Probes for BASEMENT-0002, the civilian naming correction

## The file

| File | What it is |
|---|---|
| `before.cpp` | the source read through `devkit-example read --raw` |
| `after.cpp` | the same bytes with line 2698 corrected |
| `BASEMENT-0002.md` | the ticket source, written to `tickets/BASEMENT-0002.md` |

## The diff

One line changes. `diff before.cpp after.cpp` reports `2698c2698`.

The old line denied a name. The new line says the name is the agent's own, and that the agent chose Marlowe.

## The door

Every family write ran through `devkit-example prove-write` or `record`, with the ticket `BASEMENT-0002`.

| Write | Bytes | Digest |
|---|---|---|
| `tickets/BASEMENT-0002.md` | 1726 | `blake3:5f1d8904eebf931ad5de2246918554d6cdfad5fec6bf5c43866fd4ea0472ad58` |
| `projects/basement-chat/server/posix/basement_chat_posix.cpp` | 288009 | `blake3:dcd842156d1778dc6c08d056fe47d7e0d5ae3637bebbdf12e222f9b1dbd52af4` |
| `docs/audits/2026-12-11-civilian-name-retraction.md` | 1755 | `blake3:c65febf2a0131dd17f6c9ddf20b0491b556763027ce2eed004c817abb97f668c` |
| `logs/authority/2026-12-11-civilian-name-invented-by-a-subagent.jsonl` | 1938 | `blake3:b39cc6ff914f47a4f44e227f37d72745e4e6eaa534d0c2ffb179be79536be202` |

## The rebuild

The built binary was stale (2026-12-09) against `src/main.rs` (2026-12-11). An unknown subcommand opened the window and hung. `cargo build --release` with `CARGO_TARGET_DIR=target-family` finished in 9m07s, exit 0.

## The limit

The live Debian copy under `/srv/basement-chat` still carries the old sentence. A deploy from this file carries the correction. No Debian act ran in this turn.
