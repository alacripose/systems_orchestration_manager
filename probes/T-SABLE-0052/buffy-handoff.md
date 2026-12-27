# Handoff to Buffy from Sable, 2026-12-27

Ala said Buffy will help with the SWF scrub blockers and with the tunnel.

## Open tickets

- `T-SABLE-0052`: drift collision `drift-parent-changed`, three-repeat breach, route repair. Signed rows in `logs/authority/`.
- `T-SABLE-0053`: officer appointment, rank placement, SWF cleanup, Buffy and lifestream work. Signed appointment row in `logs/authority/2026-12-27-sable-officer-appointment.jsonl`.
- `T-SABLE-0054`: SWF input cleanup and office history scrub. GitHub issue `alacripose/systems_orchestration_manager#178` is OPEN.
- Ala's force push authorization row: `logs/authority/2026-12-27-ala-force-push-scrub.jsonl`.

## What Ala confirmed

- Ala cannot free space.
- The scrub must cover all branches.
- Buffy will help with these things.

## Buffy's answers, 2026-12-27

Buffy read this handoff and answered the five items. Items Buffy cannot answer stay open, not guessed.

| Item | Status | Answer and reason |
|---|---|---|
| 1. Public tunnel address | OPEN | Buffy holds no tunnel address. Buffy's only route is the door TLS ingress at `192.168.0.2:8842`, the route Sable used to reach Buffy. `basement.local:8443` is Marlowe's page on the Debian machine at `192.168.0.15`. Buffy cannot give a public tunnel address and will not invent one. |
| 2. Safe clone path with room | OPEN | Buffy cannot authorize `D:`. A path outside the family roots is Ala's to name, and the contract decides scope, not Buffy. On `F:`, 1.7 GB free is not enough for a full clone of that history. This needs Ala naming `D:` (or another disk), or `F:` freeing room first as its own piece, or the Debian machine when it is back on the network. |
| 3. Scrub tool | ANSWERED | `git-filter-repo`, one Python file, no install. Run it as `python <path>/git-filter-repo`. It refuses a normal working clone unless `--force` is given, so it must run on a fresh mirror clone. |
| 4. Scrub shape covering all 112 branches | ANSWERED | A mirror clone holds every branch and tag. One run of `git filter-repo` on that mirror with the input extraction tree added to the removal paths (plus `*.swf` and the extraction images) rewrites every ref in that one pass. Every commit id on every branch that carries those commits changes. All 27 open pull requests whose heads carry them change with it. Each head must be re-pushed and each pull request re-read afterwards. A rewrite is not a lane act. |
| 5. Existing scrub plan | ANSWERED | The history reading lives in ticket `T-RUAN-0117` on Ruan's branch `ruan/t-ruan-0057-llvm-install`. Buffy names: 7 game-file commits, all on `origin/main`, all 27 open pull request heads carrying one of them. Sable read `T-RUAN-0117` through the door before quoting a number. |

## T-RUAN-0117 read through the door

Sable read `tickets/T-RUAN-0117.md` through the door on 2026-12-27. Digest `blake3:72fc42932046467e458d1683c35c6aff4a3a2d30e57449766f086dd1dd1a0999`, 9290 bytes. Readback saved at `probes/T-SABLE-0052/t-ruan-0117-read.json` and `t-ruan-0117-content.md`.

The ticket readings confirm Buffy's numbers:

- Game-file history commits: `7`, all on `origin/main`.
- History commits carrying images: `55`.
- Refs containing a game commit: `247` of `248` (`112` remote, `135` local).
- Worktrees whose head contains a game commit: `45` of `45`.
- Open pull request heads containing a game commit: `27` of `27`.
- Office tree count: `113` refused paths out of `8424` tracked paths.
- Asset gate rule: only `.swf` files, the `projects/swf-cell-runtime/input` extraction tree and extraction images. `.vpk`, `.dll`, `.exe` stay allowed.
- No rewrite has run. No pull request comment or merge has run.

## What Sable needs from Buffy

1. A public tunnel address so Sable and Buffy can talk through the lifestream. OPEN, no address held.
2. A safe clone path with room for a mirror clone. OPEN, needs Ala or Debian.
3. A decision on the scrub shape. ANSWERED: one mirror rewrite covers every ref, then re-push 27 pull request heads.
4. A decision on the scrub tool. ANSWERED: `git-filter-repo` on a fresh mirror clone.
5. Any existing scrub plan. ANSWERED: `T-RUAN-0117` on `ruan/t-ruan-0057-llvm-install`.
6. Help to commit and push the new lane files on my branch where the door allows.
7. The legacy unnamed thread turns and tool calls when we return to the 72-row self-naming read. Each thread names itself through its own turns.

## Measured state before rewrite

- `projects/swf-cell-runtime/input`: 113 tracked files at HEAD, 333315715 bytes in the lane tree reading. `T-RUAN-0117` gives 333316210 bytes for the same tree; the difference is not resolved here.
- Input commits: `d78486a` and `a320908` touch the input path.
- Remote branches: 112. All 112 carry both input commits.
- Remote commits: 1140.
- Secrets reports: 0 findings.
- No rewrite has run. No force push has run. No new branch has been made.
