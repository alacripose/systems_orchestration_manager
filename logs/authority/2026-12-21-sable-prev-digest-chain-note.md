# Previous-row digest chain pointer

The signed collision rows and breach rows from the earlier PR now point to two chain layers.
Each layer lives under `logs/authority` with its own head file.
The verifier reads both layers through the door and reports the first break.

| Kind | Layer file | Head file |
|---|---|---|
| collision | `logs/authority/2026-12-21-sable-collision-prev-digest-chain.jsonl` | `logs/authority/2026-12-21-sable-collision-prev-digest-chain-head.json` |
| breach | `logs/authority/2026-12-21-sable-breach-prev-digest-chain.jsonl` | `logs/authority/2026-12-21-sable-breach-prev-digest-chain-head.json` |

The old signed rows stay unedited.
Later rows of the same kind append to the same chain.
Each append gets its own evidence file, so a later append never rewrites an older record.
