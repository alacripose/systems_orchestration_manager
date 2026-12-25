# T-SABLE-0051: door route to read one old turn by thread and turn id

This issue tracks the missing door route for old turns. The door has no chat or turn reader. Six legacy rows stay unread until the door returns their words.

Ala words, verbatim, from her routine of 2026-12-16 (year 2026):

> "there's plenty of old work left over that needs tickets"

## Two door refusals

| Route | Refusal |
|---|---|
| `chat --id 8b49385a` | `REFUSED unknown-subcommand` |
| `read --path ... --chat 8b49385a` | `REFUSED flag-not-taken` |

The refusals have a signed receipt in the lane probe folder.

## Six rows blocked

Every row uses the same `unread_reason`: `door has no turn or chat reader`.

| Row | Ticket | Issue | Turns | `owner_verbatim` | `unread_reason` |
|---|---|---|---|---|---|
| 1 | `T-SABLE-0002` | `alacripose/systems_orchestration_manager#106` | `15273dfd`, `67ea7c0c`, `1c3228f9` | `unread` | `door has no turn or chat reader` |
| 2 | `T-SABLE-0003` | `alacripose/civilian-restore#1` | `c0fdc0c6`, `b0ba84fb`, `9365b038` | `unread` | `door has no turn or chat reader` |
| 3 | `T-SABLE-0004` | `alacripose/basement-chat#2` | `304e28ae`, `3451E078` | `unread` | `door has no turn or chat reader` |
| 4 | `T-SABLE-0005` | `alacripose/civilians#14` | `4bcf8fa7`, `619f6b37`, `5cd8d51d` | `unread` | `door has no turn or chat reader` |
| 5 | `T-SABLE-0006` | `alacripose/civilians#15` | `7271c37f`, `f93cdc81`, `f56de7ea` | `unread` | `door has no turn or chat reader` |
| 6 | `T-SABLE-0050` | `alacripose/civilians#16` | `8b49385a` | `unread` | `door has no turn or chat reader` |

## Done looks like

The door reads one old turn by thread and turn id. The route returns its text for `owner_verbatim`. A signed read of turn `f56de7ea` returns its text for all six rows.

## Links

| Artifact | Path |
|---|---|
| Ticket | `tickets/T-SABLE-0051.md` |
| Lane ticket | `tickets/T-SABLE-0049.md` |
| Branch | `sable/digest-chain-followup` |
| Refusal receipt | `probes/T-SABLE-0049/turn-read-refusal.json` |
