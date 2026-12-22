# T-RUAN-0029: visible run output cut and reachable tail

Makes every `run` stdout cut visible. The answer carries `truncated`, `returned_bytes`, `total_bytes`, `offset_bytes`, `page_bytes` and a tail. It also carries a plain hint naming the next offset input.

Byte paging uses `--stdout-offset` and `--stdout-limit`. An offset past the end refuses by name as `run-offset-outside`.

Adds three selftest rows on real office tree `git ls-files` output. The rows cover the cut answer, the whole answer and the past-end refusal.

Records the `.log` convention for raw probe and machine output in the ticket and probe folder.

## Checks

| Check | Result |
|---|---|
| Selftest before | `337/341 held, 4 refused` |
| Selftest after | `340/344 held, 4 refused` |
| New run rows | Cut, whole and past-end rows hold on real `git ls-files` output |
| Real office cut | `233764` total bytes, `100000` returned, `truncated` true, hint names `--stdout-offset 100000` |
| Real office pages | Offsets `0`, `100000`, `200000` join to the whole 233764-byte output |
| Real office whole | `truncated` false, `returned_bytes` `233764` |
| Real office past end | Refused `run-offset-outside` at offset `233765` |
| Prose gate | `0` findings at pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Lifestream post | Held over TLS as Ruan |

The build stayed in the worktree. One office binary swap and marker re-emit run at the end of the work. The worktree `devkit-marker.json` stays stale and is not hand-edited.

Evidence sits in the ticket file and the probe folder.

```text
tickets/T-RUAN-0029.md
probes/2026-12-21-ruan-run-cut-visible/evidence.jsonl
probes/2026-12-21-ruan-run-cut-visible/real-checks.log
```
