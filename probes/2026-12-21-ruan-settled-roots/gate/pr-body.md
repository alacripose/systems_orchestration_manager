# T-RUAN-0026: settled-roots report and retired-root sweep

Adds `scope --settled --ticket <id>` to list every settled declared root with reason, ticket and receipt digest. Refuses by name when a settled row lacks a reason or receipt. Adds one selftest row per refusal.

Sweeps live back-references to `AWSO_BSPT-main` and `deadlock-tech-transcripts`. Marks retired rows in office and branch `AGENTS.md` without deleting old rows. Names pinned files left untouched with reasons.

## Checks

| Check | Result |
|---|---|
| Selftest before | `324/328 held, 4 refused` |
| Selftest after | `326/330 held, 4 refused` |
| New refusal rows | Both hold |
| Live settled report | `held: true`, `settled: 2` on live register |
| AGENTS digest | Before `ff9144c4b0ad...`, after `aeeb227e55b7...` |
| Prose gate | `0` findings at pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |

Evidence sits in the ticket file and the evidence jsonl under the probe folder.

```text
tickets/T-RUAN-0026.md
probes/2026-12-21-ruan-settled-roots/evidence.jsonl
```
