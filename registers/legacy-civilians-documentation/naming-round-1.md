# Naming round one: two legacy Civilians threads

## What each thread did

Thread `e41589db-34eb-4f54-99a4-89c8472d7037` did the Civilians world model sweep and index work [E1].

Its record places the work in `F:\Documents\civilian-restore` [E1].

The record starts at `2026-12-09T08:00:56.704Z` [E1].

Thread `b81245ed-7f48-4f61-9eb7-00bd958b11b1` did the Civilians phase 0 work on the desktop [E2].

Its record places the work in `F:\Documents\systems_orchestration_manager` [E2].

The record starts at `2026-12-09T17:00:48.771Z` [E2].

## Evidence

| Row | Kind | Statement |
|---|---|---|
| `E1` | observed evidence | `probes/2026-12-15-ruan-doc-audit/office-db-deep.txt:120` carries the `e41589db-34eb-4f54-99a4-89c8472d7037` row, created at `1796803256704`, with file digest `blake3:b643421da8f2c6a5b92f56addc150290c048d7a2741348c1af80b125ccf9f909`. |
| `E2` | observed evidence | `probes/2026-12-15-ruan-doc-audit/office-threads.txt:31` carries the `b81245ed-7f48-4f61-9eb7-00bd958b11b1` row, created at `1796835648771`, with file digest `blake3:8d7d3f1d65cfa11c2583ea90d9430a3fa1d544c7249e8404b72606d048dce556`. |
| `E3` | observed evidence | `registers/legacy-civilians-documentation/FRAMING.md:39` says the old Civilians threads carry no civilian name row. It names both prefixes as pre-civilian and Unranked with file digest `blake3:16a7f4a3198f7e955829ea4e3f81808a5fb8057377ba8667550ca5d4ddff6ecc`. |
| `E4` | owner decision | `tickets/T-BUFFY-0020.md` carries Buffy's instruction that naming belongs to Marlowe and Ala. It also says Ruan proposes no names and holds file digest `blake3:fbb00a6effe3f9724b32ac98998d01cb6543392ba7ccc0dfd343466a5ca54919`. |
| `E5` | observed evidence | `probes/2026-12-21-ruan-legacy-naming/lifestream-receipt.json` records a verified TLS post to Marlowe at `2026-12-21T17:24:36Z`. It carries message digest `blake3:c3e88dcef9a1cf3f9e868389ac1483c541c35297fe53e39829e1298e52cec5f8` and reply frame digest `blake3:65c51d942cd46be5c299d191878e915d16c6a188217937bd5a7f052158ae5d54`. |

Both records carry names only as desktop titles [E3].

FRAMING line 39 calls both threads pre-civilian and Unranked [E3].

No civilian name row exists for either thread [E3].

## Open name question

Naming belongs to Marlowe and Ala [E4].

Ruan makes no naming decision here and proposes no names [E4].

Marlowe received the naming question on the verified TLS lifestream route at `2026-12-21T17:24:36Z` [E5].

Her reply belongs in `naming-round-1-marlowe-reply.md` with its frame digest and time [E5].
