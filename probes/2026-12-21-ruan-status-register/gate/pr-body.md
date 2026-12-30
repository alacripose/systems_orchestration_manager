# T-RUAN-0028: full status route and register-digest recompute helper

Adds a `status` door route that parses `git status --porcelain=v2 -z` and pages long lists. Every answer reports `truncated` and `entry_count`. The route refuses `status-limit-exceeded` and `status-page-outside`.

Adds a `register-digest` door command. The write arm recomputes the digest line from live bytes and signs one door write. The check is `register-digest-check` and refuses `register-digest-mismatch`.

## Checks

| Check | Result |
|---|---|
| Selftest before | `331/335 held, 4 refused` |
| Selftest after | `337/341 held, 4 refused` |
| New status rows | Two refusals and one paged long-list row hold |
| New register rows | Stale pin refusal, live write row and missing line refusal hold |
| Long-list row | `103500` raw bytes, `1500` entries, `4` pages, paged set equals direct set |
| Real office status | `2987` entries, `219493` raw bytes, `3` pages, paged set equals direct set |
| Live office register | Check held at `blake3:444341c4a7e192adcfd23bed53ef190887aaebda984217deb7ecf329515caff2` |
| Live bspt register | Check held at `blake3:aac86fc36e060895e58a73c721db6f177bc87b741772a65db28f763e42789c8e` |
| Prose gate | `0` findings at pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Lifestream post | Held over TLS as Ruan |

The build stayed in the worktree. One office binary swap and marker re-emit run at the end of the work. The worktree `devkit-marker.json` stays stale and is not hand-edited.

Evidence sits in the ticket file and the probe folder.

```text
tickets/T-RUAN-0028.md
probes/2026-12-21-ruan-status-register/evidence.jsonl
probes/2026-12-21-ruan-status-register/real-checks.log
```
