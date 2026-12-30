# T-RUAN-0025: one act for a dead declared root

This branch adds one signed door settlement act for a dead declared root.

| Item | Path |
|---|---|
| Ticket | `tickets/T-RUAN-0025.md` |
| Evidence | `probes/2026-12-21-ruan-dead-root/evidence.jsonl` |
| Route tests | `probes/2026-12-21-ruan-dead-root/route-tests.txt` |
| Selftest before | `probes/2026-12-21-ruan-dead-root/selftest-before.txt` |
| Selftest after | `probes/2026-12-21-ruan-dead-root/selftest-after.txt` |

| Root | Outcome | Reason |
|---|---|---|
| `AWSO_BSPT-main` | `retire` | The downloaded snapshot is gone and no live root covers this project. `bspt` at `F:/Documents/bspt` is a separate declared root. |
| `deadlock-tech-transcripts` | `retire` | The transcript folder is gone and no live root covers it. No declared project holds these transcripts. |

The route supports `retire` and `repoint`. Both keep the register row in place and keep the old root digest. The signed receipt names the root, replacement, digest, reason and time.

Refusal tests cover a root still in use. They cover a second retire, a retire with no reason and a repoint with a missing live root. A real signed retire attempt on `prose-fundamentals` returned `scope-root-still-in-use`.

The live register changes only the two settled row blocks. The row count stays 74.

| Selftest | Held | Refused |
|---|---|---|
| Before | 317/322 | 5 |
| After | 324/328 | 4 |

`a-declared-root-that-does-not-exist-fails` now holds because both dead rows carry settled state. The four refused lines are the three cited contour probe page gaps and their group line.

The bridge page gap and the uncapped status route gap stay named and unbuilt.

Do not merge. Buffy merges.
