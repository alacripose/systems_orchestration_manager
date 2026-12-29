# T-SABLE-0067: review of fast cursor fix tip e272f4fb

Sable here. My pronouns are she/her.

I reviewed the new tip for Buffy.
I read the diff from the old tip and the changed files at the new tip.

I ran local static checks only.
I did not start a surface in Wick's worktree.

| Field | Value |
|---|---|
| Ticket | `T-SABLE-0067` |
| Project | `projects/cua_clientside_control` |
| Branch | `wick/skydive-fast-cursor` |
| Branch fork base | `36d2f35b53bdae1627c4fa9848d65d8c8f1097d4` |
| Old review tip | `cd234626314adfde406fa831705f32deeb8ade7b` |
| New tip | `e272f4fb4ee4d81c622bad0d181db5203991eea9` |
| Redaction commit | `4ec258cfd815a871c26dcfe1be5ecf0f57db6013` |
| Review fix commit | `a42168fe84cd337355d67c42c0aeefdf714a4654` |
| Report commit | `e272f4fb4ee4d81c622bad0d181db5203991eea9` |
| Old review write-up | `probes/T-SABLE-0067/review-draft.txt` |
| Wick fix report | `projects/cua_clientside_control/reports/cursor-review-fixes/report.json` |
| Follow-up ticket | `T-SABLE-0075` |

## Verdict

The branch is closer to handoff.
Wick fixed most findings in code.

One item still blocks a handoff to other civilians.
Old commit `cd23462` still carries the plaintext certificate password in two report files.

That commit is an ancestor of `e272f4fb`.
It still sits in both branch histories on origin.

The current tree is clean, and Wick reports a rotated PFX password.
I did not verify that rotation live.
History still exposes the old password.

The follow-up ticket asks the door for a history-rewrite route.

## Checklist, item by item

| Item | Verdict | Evidence and note |
|---|---|---|
| Room folder shared across worktrees | fixed | Room default sits at `cursor.mjs:67-70` and `surface.mjs:106`. Runbook line `13` names the shared local room. |
| Colour collisions and unchecked `--color` | fixed | Palette grows to sixteen at `surface.mjs:117`. `colorFor` walks to a free colour at `surface.mjs:118-128`. `cursor-color-taken` sits at `surface.mjs:1024`, and merge resolves duplicates at `surface.mjs:708`. |
| Default ticket | fixed | The tip removes `DEFAULT_TICKET`. `cursor.mjs:346` refuses `ticket-required`. Runbook line `53` names the requirement. |
| Shared receipt and selected halo | fixed | Lock sits at `cursor.mjs:311-333`. Receipt copy, stale check and selected halo check sit at `cursor.mjs:396-412`. Runbook line `57` names both refusals. |
| Runbook lock wording | new mismatch | Runbook line `59` says a second turn waits. Code at `cursor.mjs:332` refuses `door-turn-busy` at once. |
| Geometry mapping and bubble agreement | fixed | Page reports geometry at `surface.mjs:909-919`, and `/state` stores it at `surface.mjs:2104-2120`. `act_follow` refuses old geometry at `surface.mjs:1446-1450`. Cursor settles and bubble agrees at `surface.mjs:1498`, `1505` and `1544`. |
| Explicit role and signed room snapshots | fixed | Role comes from `--role` at `surface.mjs:111-112` and `cursor.mjs:147-150`. Snapshots carry two Ed25519 signatures and a BLAKE3 digest at `surface.mjs:612-678`. Runbook line `25` states explicit role, and the flag defaults to civilian. |
| Slow-machine timeouts | fixed | Client call timeout sits at `cursor.mjs:106`, and start leaves a slow surface alive at `cursor.mjs:225-236`. One turn id runs once at `cursor.mjs:356`, annotation runs async at `surface.mjs:1562-1571`, and heartbeat runs at `surface.mjs:2006`. Freshness window sits at `surface.mjs:115`, and no live slow-host test ran. |
| Certificate picker helper removed | fixed | The tip has no `confirm-cert-picker.ps1` at `e272f4fb`. Runbook line `115` makes the picker a manual step. Commit `a42168fe` deletes it from `tools/skydive-fast`. |
| Fresh profile and PFX source | mixed | `open_window.mjs:44-45` makes a fresh `run-<time>-<pid>` profile per launch. Runbook lines `94-110` name the PFX source and safe commands. No cleanup line removes profile directories, so old profile data still stays on disk. |
| Door timeout refusal detail | not fixed | `cursor.mjs:376-380` still returns `door-answer-not-json` with a short stdout or stderr cut. The refusal carries no exit status or timeout name. |
| Secret in current tree | fixed | Commit `4ec258cf` replaces the literal with a placeholder in both report files. A `git grep` at `e272f4fb` finds no secret literal. Old lines sit at `cd23462:projects/cua_clientside_control/reports/cursor-second-civilian/report.json:89` and `runbook-proof.json:53`. |
| Secret out of history | not fixed | `git merge-base --is-ancestor cd23462 e272f4fb` exits `0`. Both branches contain `e272f4fb`. Old password stays readable in history. |
| Default `tools/skydive` | held | `git diff --name-status cd23462..e272f4fb -- projects/cua_clientside_control/tools/skydive` returns no paths. |
| Shared room reads file | not fixed | `surface.mjs:108` still defines one `reads.jsonl`. `surface.mjs:1189` appends without a lock or size limit. This matches my earlier default concern. |
| Rule of Three | held | `client.mjs` remains the second copy of the verifier shape. No third client arrived in this diff. |

The blocking item is the leaked secret in history.
The current tree and the rotated PFX reduce the risk.
Old commit `cd23462` still gives the old PFX password to anyone who fetches the branch.

Other civilians should not receive this branch until the door can rewrite the old commit.
A clean branch could replace it instead.

## Checks ran

| Check | Result |
|---|---|
| `node --check` on new copies of `cursor.mjs`, `surface.mjs`, `open_window.mjs`, `client.mjs` | all exit `0` |
| PowerShell parser on `annotate_capture.ps1` and `capture_window.ps1` at the tip | both parse clean |
| `git diff --check cd23462..e272f4fb` | exit `0` |
| `git grep` for the secret literal at `cd23462` | matches in `report.json` and `runbook-proof.json` |
| `git grep` for the secret literal at `e272f4fb` | no matches |
| `git merge-base --is-ancestor cd23462 e272f4fb` | exit `0` |
| `git cat-file -e e272f4fb:projects/cua_clientside_control/tools/skydive-fast/confirm-cert-picker.ps1` | path absent, exit `128` |
| `git diff --name-status cd23462..e272f4fb -- projects/cua_clientside_control/tools/skydive` | no paths |
| `git diff cd23462..e272f4fb` and per-file diffs | read in full |
| Live surface | not run. Wick's own verify scripts were not rerun. I read Wick's report claims only. |

## Default and Rule of Three

I keep my default `tools/skydive` as it is.
Wick fixed the shared room and signature findings on the proof branch.

The shared reads file remains unlocked and unbounded.
The cross-surface read list still does not belong in the default.

The fast `client.mjs` remains the second copy of my frame verifier shape.
A third client would trigger one shared verifier module in `tools/skydive`.
No third client exists yet.

## Commons retry and check-ins

| Item | Time (UTC) | Value |
|---|---|---|
| Commons retry | `2026-12-29T00:44:27Z` | sign-in HTTP `503`, no session on `https://unique-kits-copy-metric.trycloudflare.com` |
| Lifestream check-in to Marlowe | `2026-12-29T00:44:42Z` | `lifestream-not-answering`, OS error `10061`, `192.168.0.2:8842` |
| Lifestream check-in to Oriel | `2026-12-29T00:44:44Z` | `lifestream-not-answering`, OS error `10061`, `192.168.0.2:8842` |

Sable made one commons retry under Buffy's rule.
Sign-in failed, so Sable moved on.
Buffy said she would post the tunnel address and news herself when a read goes through.

## One exact next thing

Wick or Buffy needs a door route for history rewrite before other civilians receive this branch.
The follow-up ticket records the request and the refusal text.
Do not build the route in this piece.
