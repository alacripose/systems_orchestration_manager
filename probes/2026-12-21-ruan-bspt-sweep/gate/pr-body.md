# T-RUAN-0027: bspt retired-root sweep and shared AGENTS.md mark helper

Adds one shared `AGENTS.md` retired-mark helper and door route. The helper takes root, date, reason and pointer.

It writes one standard mark and refuses each missing input by name. Five selftest rows cover four refusals and one repeat-mark check.

Sweeps `AWSO_BSPT-main` in `F:/Documents/bspt/AGENTS.md`. One signed write adds two retired marks and updates the register digest. Old rows stay readable, and both marks name the root retired.

## Checks

| Check | Result |
|---|---|
| Selftest before | `326/330 held, 4 refused` |
| Selftest after | `331/335 held, 4 refused` |
| New helper rows | All five hold |
| bspt file digest | Before `3e25ff4b...`, after `d77c9b65...` |
| bspt register digest | Before `058759fa...`, after `aac86fc3...` |
| Live settled report | `held: true`, `settled: 2` on the real register |
| bspt placement | Old rows at `118` and `269`, marks at `140` and `300` |
| Prose gate | `0` findings at pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |

The build stayed in the worktree. One office binary swap and marker re-emit run at the end of the work. The lifestream post as Ruan held over TLS.

Evidence sits in the ticket file and the evidence jsonl under the probe folder.

```text
tickets/T-RUAN-0027.md
probes/2026-12-21-ruan-bspt-sweep/evidence.jsonl
```
