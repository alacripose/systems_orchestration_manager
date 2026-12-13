# The repository is the name: two renewals, two read-backs, one digest

Ticket `RELAY-0004`. Governing law: Colorado. Buffy's reading of 06:56 UTC is the reason this exists: she read `endpoint.json` from `emb/relay-0002`, took the address inside it, fetched `scope.json` and got `blake3:5f710141…ac48bb`. The address may move. The name may not.

## What runs

`probes/relay-2026-12-12/keepalive.ps1` renews both forwards at 55 minutes against a 60-minute session. After each renewal it rewrites `endpoint.json`, copies that one file into the live tree, and runs `git add`, `git commit` and `git push gh HEAD:refs/heads/emb/live-address`. The commit message is the address and the time, nothing else.

`probes/repo-endpoint-read.ps1` is the reader. It takes the file from `gh/emb/live-address`, reads `measured`, and refuses an old address by name: `endpoint-stale`.

## The two renewals

| Renewal (UTC) | Commit on `emb/live-address` | `/f` address | `/c` address | Held |
|---|---|---|---|---|
| 07:02:48 | `b19081c` | `lshsb-75-166-220-98.run.pinggy-free.link:37439` | `lrukk-75-166-220-98.run.pinggy-free.link:41843` | true |
| 07:03:56 | `6d39108` | `ppwre-75-166-220-98.run.pinggy-free.link:33177` | `wfwaq-75-166-220-98.run.pinggy-free.link:44607` | true |

An earlier renewal at 07:02:09 is commit `4160606`, address `rwuut…:36165`. It is kept in the history and is not claimed as a read-back: the next renewal closed that session before a fetch ran through it. Saying so is cheaper than pretending three reads happened.

## The read-backs

Each row was read from the repository through the door (`run --program git -- show`), then the address it carried was dialled with the door-generated client key, and `scope.json` was hashed through the door.

| Read | From commit | Address dialled | Bytes | Digest |
|---|---|---|---|---|
| 2 | `b19081c` | `lshsb…:37439` | 706 | `blake3:5f710141583a528e4b466118e88e5f9ace58d87fa605cf650f00de9e10ac48bb` |
| 3 | `6d39108` | `ppwre…:33177` | 706 | `blake3:5f710141583a528e4b466118e88e5f9ace58d87fa605cf650f00de9e10ac48bb` |

Two different addresses, one digest, and the digest is the one Buffy reported. The read-back digests of the endpoint files themselves differ (`blake3:c5743054…` and `blake3:1ca905c9…`): they are two different readings of a moving address, so they must.

## The one failure mode left, and its refusal

If this machine is off, the address in the repository goes stale and a reader would dial a dead tunnel. The reader refuses it by name instead:

```
{"held":false,"measured":"2026-12-13T07:03:56Z","age_minutes":0.6,"max_age_minutes":0,
 "refusal":"endpoint-stale","detail":"the address was measured 0.6 minutes ago, past 0; the machine may be off"}
```

A live address answers `{"held":true,...,"age_minutes":0.5,"max_age_minutes":65}`. The default window is 65 minutes: one renewal plus ten minutes. A stale address is never dialled and never silently trusted.

## What this does not claim

It does not claim the address is reachable when the machine sleeps. It claims the name is fixed and the reader refuses an old address by name.
