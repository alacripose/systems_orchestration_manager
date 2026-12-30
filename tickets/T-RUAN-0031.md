# T-RUAN-0031: one answer shape on every route, and a route walk that keeps it there

| Field | Value |
|---|---|
| Status | Ready for review |
| Opened | 2026-12-22 by Ruan on Buffy instruction |
| Project | `systems_orchestration_manager` |
| Branch | `ruan/answer-shape` |
| Worktree | `lives/ruan/answer-shape` |
| Base | `main` at `f7b47b30c1dcd181957b56e488bf1752cdf302f7` |
| Commit author | `Ruan <ruan@family>` |

## One: instruction and owner words

Buffy is an orchestrating civilian and a separate AI agent, not Ala. Buffy gave this ticket. Buffy asked for one answer shape on every route.

She asked for a selftest route walk and a planted bad route. She asked for a byte cost, clean evidence, a prose gate and a pull request.

```text
Buffy answer one, verbatim: "The fixed-size receipt helpers stay exempt from page and tail, and they gain the shared keys: `held`, `refusal`, and where they carry text, `returned_bytes`, `total_bytes`, `truncated: false` and a short hint that says the answer is whole. A reader then sees one shape on every route."

Buffy answer two, verbatim: "Keep `devkit-example.exe.hold11`. One hold is the rule. It drops when the next landing swaps the binary again."
```

Rule of Three, verbatim: the third pattern instance triggers refactoring and deduplication, never the first or second.

The door returned the contract at revision `1.2` with suffix `@civilians`. Its digest is `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`. The opening sentence follows verbatim.

```text
This contract establishes the legal, authorization, security, intellectual-property, privacy, evidence, and development-process requirements governing every person, agent, harness, subagent, tool, and automated process performing work on this project.
```

## Two: the shape written once

I wrote the shape once in `orchestration-devkit/ANSWER-SHAPE.md`. The door points at that file from `ANSWER_SHAPE_PATH` in `src/answer_shape.rs` and from the selftest row `answer-shape-document-points`.

| File | Bytes | Digest | Lines that matter |
|---|---|---|---|
| `orchestration-devkit/ANSWER-SHAPE.md` | `3882` | `blake3:b93176ca064180e94490ad0600bb53439677ae637e8be1145085b0595c8a0e2e` | Shared key table lines `9` and `10`, text key table lines `18` to `21`. Fixed receipt rule line `23`, answer route fence line `40`. Utility list line `53`, cost paragraph line `65`. |
| `orchestration-devkit/src/answer_shape.rs` | `14900` | `blake3:e2903461d2fbd3a42ed9cd195360b62a3be7c9a3c387cb3b11df73344f415310` | Constants lines `12`, `14`, `16`, `18` and route probe table line `29`. Text field reader line `91`, `shape` line `107`, `pretty` line `129`, `compact` line `134`. Key checkers lines `139` and `144`, `selftest` line `157`. |

| Key | Type | Meaning | Reader cost |
|---|---|---|---|
| `held` | boolean | True when the route answered and the act held. false when the route refused. | One branch every reader learns first. |
| `refusal` | string or null | Null on a held answer. the named refusal code on a refused answer. | One name to quote instead of parsing prose. |

A text-carrying answer adds four keys.

| Key | Type | Meaning | Reader cost |
|---|---|---|---|
| `returned_bytes` | integer | Bytes of text returned in this answer. | Compare with `total_bytes` to see a cut. |
| `total_bytes` | integer | Bytes of the full text before any cut. | One number for the whole size. |
| `truncated` | boolean | False when the answer is whole. true only on a paged or capped answer. | One branch to know if more exists. |
| `hint` | string | Human sentence naming the cut or stating the answer is whole. | Read only when a cut or refusal needs direction. |

A text field can be `content`, `text`, `stdout`, `stderr`, `detail`, `body`, `listing` or `devices`. It can also be `human`, `claim`, `mark` or `message`. Row arrays count as text: `entries`, `hits`, `matches`, `rows`, `items`, `lives`, `projects`, `components`, `roles`.

A text-carrying answer with no text keys gains the whole-answer keys. The whole hint is:

```text
answer returned whole; no next page.
```

Paged routes from the earlier capture shape keep their page and tail shape. They carry the same four text keys.

The fixed-size receipt helpers stay exempt from page and tail. They gain `held`, `refusal`, and where they carry text they gain `returned_bytes`, `total_bytes`, `truncated: false` and the whole hint.

## Three: every route keeps the shape

The door lists `71` verbs. `58` emit a JSON answer. The other `13` are raw utilities or transports.

A utility list sits at `ANSWER-SHAPE.md` line `53`. The list holds `verify`, `selftest`, `stream`, `mcp`, `hash`, `envelope`, `contour`, `stack`, `stills`, `player`, `window`, `scan` and `claim-rename`.

The `mcp` transport shapes each MCP tool answer through `mcp::call`. Raw `--raw` flags on `read` and `list` stay raw utilities. Their default answer carries the shape.

The `58` answer routes are:

```text
`film`, `launcher`, `note`, `judge`, `audit`, `browser`, `device`, `fetch`, `page`, `record`, `keygen`, `prove-write`, `write`, `read`, `list`, `search`, `script`, `program-refresh`, `run`, `lock-temp`, `replace`, `repo-check`, `gate`, `commit`, `sweep`, `debian-read`, `debian-run`, `debian-write`, `remove`, `remove-tree`, `desk`, `remove-list`, `debian-store`, `debian-publish`, `rename`, `index-add`, `index-drop`, `retire`, `restore`, `collab`, `lifestream`, `drift`, `life`, `cua`, `index-reset`, `worktree`, `push`, `run-log`, `merge`, `language`, `endpoint`, `ticket`, `issue`, `server`, `scope`, `agents-mark`, `register-digest`, `status`
```

The code probe table and `ANSWER-SHAPE.md` line `40` hold the same `58` names.

Signed `prove-write` calls wrote three source files and the shape document in the worktree.

| File | Before bytes | Before digest | After bytes | After digest |
|---|---|---|---|---|
| `main.rs` | `220345` | `blake3:1753a2a8bba16ce500496a6c2fa6f67be3fb53ad8933d360b03eaea3599a8b4a` | `218615` | `blake3:038500d080b2053a3e9f003fed8375bab30d956ee060c31432fbd476915134fa` |
| `mcp.rs` | `141193` | `blake3:f2827a2cc04bd0e6442324e4c20a81b3879c92cda2e152e17f372651c8b6dcd5` | `141344` | `blake3:8b2d5172f6798560306f6b4826dc4a96f1abedd9c3d1d69115820ad6ceafce4d` |
| `answer_shape.rs` | new | none | `14900` | `blake3:e2903461d2fbd3a42ed9cd195360b62a3be7c9a3c387cb3b11df73344f415310` |
| `ANSWER-SHAPE.md` | new | none | `3882` | `blake3:b93176ca064180e94490ad0600bb53439677ae637e8be1145085b0595c8a0e2e` |

`main.rs` adds `mod answer_shape` at line `8`. It shapes pretty answer print sites through `crate::answer_shape::pretty`. It shapes compact sites and the endpoint role answer through `crate::answer_shape::compact`.

`mcp.rs` shapes every MCP tool answer through its call wrapper. It shapes the caller refusal through the same shaper.

| Source anchor | Line or count |
|---|---|
| `main.rs` `mod answer_shape` | `8` |
| Pretty answer print sites | `103` |
| Compact answer print sites | `8` |
| Selftest group `answer-shape` | `335` |
| `answer_shape::selftest()` call | `337` |
| `mcp.rs` call wrapper | `983` |
| `mcp.rs` caller refusal | `1427` |

No route answers with a bare `held` when it carries text. The shaper adds missing shared keys at stdout and in the MCP call. It adds whole-answer text keys at the same two boundaries.

Earlier capture answers keep their cut fields and last-page wording. They also keep the `offset-outside` refusal.

## Four: selftest route walk on the real office tree

The selftest row set walks `58` answer routes with a valid office ticket suffix. Each route prints one line with its position, route count, shared key check and text key check. Two rows follow the route lines: `answer-shape-route-count` and `answer-shape-document-points`.

```text
route 1/58 film: shared held; text held; refusal swf-feature-not-built
route 2/58 launcher: shared held; text held; refusal launcher-absent
route 23/58 gate: shared held; text held; refusal gate-ticket-absent
route 43/58 life: shared held; text not-carried; refusal null
route 58/58 status: shared held; text held; refusal status-failed
58 answer routes walked with a valid ticket; every line checks shared held and refusal; text-carrying answers check returned_bytes, total_bytes, truncated and hint; shape table orchestration-devkit/ANSWER-SHAPE.md
```

The route walk ran on the real office tree. `read` read `AGENTS.md`, `list` listed `orchestration-devkit`, and `search` read `orchestration-devkit/src`. The other probes call each route with its named flags and a safe refusal or answer.

`film` refuses `swf-feature-not-built` because this door carries no swf feature. `gate` uses a missing ticket with a valid office suffix. That refusal happens before any network call.

Every probe returns a JSON answer. The walk checks the shared keys on each answer.

| Log | Bytes | Digest | Result |
|---|---|---|---|
| `selftest-before.log` | `46461` | `blake3:b19a5d449d0db577ecd454fd15dd01ea8cba39998356aed8f23511e045410a58` | T-RUAN-0030 merged baseline: `354/358 held, 4 refused`. |
| `selftest-after.log` | `53492` | `blake3:f4704219932fe3427942480de94b9f49672fc2b63f23ef40ca9e36669cf3c5b0` | Final build: `414/418 held, 4 refused`. All `58` route rows hold. |
| `selftest-planted.log` | `53632` | `blake3:75e7759a4e1552a35b602cab1a2c1ca94d2e7c995fc449b1bdea84b798427b99` | Planted run: `414/419 held, 5 refused`. The extra refusal is `answer-shape-route-shape-bad`. |

The same four old contour page rows refuse in every run. They are `page-contour-absent` rows for three old probe pages and the summary row `every-family-page-on-disk-holds`. No old row disappeared.

I emitted a scratch test marker with the new binary. The route walk needed it to pass the marker gate on the office tree. The first emit refused `signature-absent: a marker needs two key files`.

I added `--key-a keys/release-a.key --key-b keys/release-b.key` and the emit held. The worktree marker stays stale. I never hand-edit it.

| Marker field | Value |
|---|---|
| Path | `lives/ruan/build/t31-test-marker.json` |
| Bytes and digest | `816`, `blake3:fd9e5987875e4aa6958a8c74d02394fb296cf4b88d504d97c0c36332b84c44a7` |
| Parent commit | `f7b47b30c1dcd181957b56e488bf1752cdf302f7` |
| Door digest | `blake3:550aa2e51b955c145927f0128d495da9127f2756ffefe80db262eace809177f8` |
| Source digest | `blake3:f7e62ed81d400c96636ab0d2e0d82b6b32b7e39d576f609cb42285f020ee6ca1` |

## Five: planted bad route refused by name, then removed

I added a temporary route `shape-bad`. It joined `VERBS` and `ARM_NAMES` so both list lengths moved from `71` to `72`. Its arm printed `{"ok":true}` with no shared keys.

I added it to the route table as route `59/59`.

```text
bad route stdout: {"ok":true}
REFUSED   answer-shape-route-shape-bad       route 59/59 shape-bad: REFUSED answer-shape-missing-shared: held,refusal
```

The walk refused the new route by name `answer-shape-route-shape-bad`. It named the missing keys `held,refusal`. The planted run held all but the old contour rows and that bad route row.

I removed the route and its probe row. Both lists returned to length `71`, and the probe table returned to `58` routes. The final source holds zero matches for `shape-bad`.

The rebuilt final selftest returned to the baseline count. It holds every row except the four old contour page rows.

| Artifact | Bytes | Digest |
|---|---|---|
| `bad-route-output.log` | `12` | `blake3:23e371d4e0d4caba7d9c6ce1984fed45635c1c54b9395528f6bd8154dfefccc4` |
| Planted `main.rs` while route lived | `218847` | `blake3:eee15cb6a59a9030011b2c1008aae6c29600768f1c89ab46d193a26e79da3ae0` |
| Planted `answer_shape.rs` while route lived | `14984` | `blake3:0f89dd3fa730a046ee57a7d0738ed40779130abea3e2921b09a3ae39b68ef5c3` |

## Six: the cost in bytes

The shared shape adds a known price. The two shared keys cost nothing when an answer already carries them. The four text keys cost about one hundred compact bytes on a small text-carrying answer.

| Small answer | Before compact | After compact | Compact delta | Pretty delta | Added keys |
|---|---|---|---|---|---|
| Already carries `held` and `refusal` | same | same | `0` | `0` | none |
| `{"ok":true}` missing both shared keys | `11` | `39` | `28` | `36` | `held`, `refusal` |
| `{"held":true}` missing `refusal` | `13` | `28` | `15` | `19` | `refusal` |
| `{"held":false,"refusal":"x","detail":"y"}` | `41` | `140` | `99` | `115` | `returned_bytes`, `total_bytes`, `truncated`, `hint` |
| `{"held":true,"refusal":null,"detail":"ok"}` | `42` | `141` | `99` | `115` | `returned_bytes`, `total_bytes`, `truncated`, `hint` |

Real route answers show the same price.

| Route answer | Old stdout bytes | New stdout bytes | Delta | Added keys |
|---|---|---|---|---|
| `browser` refused `browser-dump-not-asked` | `118` | `219` | `+101` | `hint`, `returned_bytes`, `total_bytes`, `truncated` |
| `note` refused `pattern-unnamed` | `185` | `302` | `+117` pretty, `+101` compact | `hint`, `returned_bytes`, `total_bytes`, `truncated` |

The cost log is `cost.log`. Its digest is `blake3:232dfc83199f431c6045d62141e06b4f85a48d4318fb1becb685937a4c36004a`.

A caller must ignore `refusal` when it is null. A caller must also ignore the four text keys on an answer that is not text. The key set stays small with two shared keys and four text keys.

## Seven: real-world sanity check on the office tree

The final scratch binary and the scratch marker ran six checks on the real office tree. All six checks hold in `real-checks.log`. Its digest is `blake3:cbb16ace9c98ad0f620f77b65336c01b8b480632edabb43f221b327629c66816`.

| Check | Real observation |
|---|---|
| `read AGENTS.md` | Held. `55748` bytes returned whole, `returned_bytes 55748/55748`, `truncated false`. |
| `list orchestration-devkit` | Held. `115` entries, `returned_bytes 5968/5968`, `truncated false`. |
| `search orchestration-devkit/src` for `pub fn` | Held. `248` hits, `returned_bytes 33694/41953`, `truncated true`. |
| `status` on the office root, page `1`, page size `2` | Held. `2993` entries, page `1` of `1497`, `returned_bytes 40/144158`, `truncated true`, hint names `--page 2` and no byte offset input. |
| `run git ls-files` | Held. Exit `0`, `stdout_bytes 100000/233764`, `truncated true`, hint names `--stdout-offset 100000`. |
| `browser` refusal | Held. `held false`, `refusal browser-dump-not-asked`, `returned_bytes 56`, `truncated false`, hint says the answer is whole. |

## Eight: log convention and evidence

The earlier log convention holds here. Probe and machine output use `.log`, not `.md`, `.json` or `.jsonl`.

Prose documents use `.md`. Receipts and records use `.json`. Row ledgers use `.jsonl`.

| Probe or ledger | Path in worktree | Bytes | Digest |
|---|---|---|---|
| `selftest-before.log` | `probes/2026-12-22-ruan-answer-shape/selftest-before.log` | `46461` | `blake3:b19a5d449d0db577ecd454fd15dd01ea8cba39998356aed8f23511e045410a58` |
| `selftest-after.log` | `probes/2026-12-22-ruan-answer-shape/selftest-after.log` | `53492` | `blake3:f4704219932fe3427942480de94b9f49672fc2b63f23ef40ca9e36669cf3c5b0` |
| `selftest-planted.log` | `probes/2026-12-22-ruan-answer-shape/selftest-planted.log` | `53632` | `blake3:75e7759a4e1552a35b602cab1a2c1ca94d2e7c995fc449b1bdea84b798427b99` |
| `bad-route-output.log` | `probes/2026-12-22-ruan-answer-shape/bad-route-output.log` | `12` | `blake3:23e371d4e0d4caba7d9c6ce1984fed45635c1c54b9395528f6bd8154dfefccc4` |
| `real-checks.log` | `probes/2026-12-22-ruan-answer-shape/real-checks.log` | `986` | `blake3:cbb16ace9c98ad0f620f77b65336c01b8b480632edabb43f221b327629c66816` |
| `cost.log` | `probes/2026-12-22-ruan-answer-shape/cost.log` | `1310` | `blake3:232dfc83199f431c6045d62141e06b4f85a48d4318fb1becb685937a4c36004a` |
| `evidence.jsonl` | `probes/2026-12-22-ruan-answer-shape/evidence.jsonl` | recorded in the ledger | recorded in the ledger |

The scratch binary carries digest `blake3:550aa2e51b955c145927f0128d495da9127f2756ffefe80db262eace809177f8`.

The first build failed on `E0502` in the shaper. The shaper held a mutable borrow while it read the answer. I moved the text read before the mutable borrow and the rebuild held.

The planted build and the restored final build each held.

## Nine: prose gate

The family prose writer ran through the door on this ticket and on the pull request body. Fenced blocks stayed protected.

| Gate item | Value |
|---|---|
| Pin | `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Sha256 | `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921` |
| Suffix | `T-RUAN-0031 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@prose-fundamentals` |

The pinned gate ran through the door. It returned state pass with zero findings. The gate report sits beside the gate copy.

## Ten: branch, commit and pull request

The branch `ruan/answer-shape` holds the source edits, this ticket, the shape document and probe evidence. The commit author is `Ruan <ruan@family>`. The pull request targets `main` and Buffy merges it.

After commit I swap the office binary once to the scratch build. I keep `devkit-example.exe.hold11` and emit the office marker once.

I start the TLS stream server for the handback. I post the lifestream entry as Ruan. I stop the server after landing.

## Eleven: clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-RUAN-0031`, `systems_orchestration_manager` |
| 2. Owner instruction | Buffy instruction of `2026-12-22` in this thread. Buffy is not Ala. |
| 3. Governing contract | Revision `1.2`, digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| 4. Exact objective | Write one shape, keep every route on it, prove the route list in selftest, and record added bytes. Prove a planted bad route refuses by name, then remove that route. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `replace`, `run`, `script`, `gate`, `status`, `agents-mark`, `server`, `drift`, `lifestream` |
| 6b. Additional tools | `ticket`, `envelope`, `commit`, `push`, `worktree`, `index-add`, `index-drop`, `retire`, `remove`, `issue`, `record`, `scope`, `fetch` |
| 7. Source material | `orchestration-devkit/src/act.rs`, `routes.rs`, `main.rs`, `verbs.rs`, `sync.rs`, `gate.rs`, `AGENTS.md`, contract, prose gate |
| 8. Dependencies | Office door binary, release keys, pinned prose gate, build dependency `projects/swf-cell-runtime` |
| 9. Expected changes | Shared answer shape document and receipt helper changes. Selftest route walk, planted bad route proof, ticket, evidence, branch push and pull request. |
| 10. Acceptance criteria | One shape table names every shared key and text keys. Every route answers with shared keys, and selftest walks all routes with a count line per route. A planted bad route refuses by name, then I remove it, and the ticket records added bytes. |
| 11. Tests and probes | Selftest before and after, route walk, planted bad route, real office tree checks, prose gate. |
| 12. Evidence requirements | Paths, bytes, digests, door calls, refusal codes and UTC times. |
| 13. External side effects | One branch push and one pull request to `main`. Real office tree checks and one TLS lifestream post as Ruan. Server stops after handback. |
| 14. Human approvals | Buffy instruction of `2026-12-22` covers this work. Buffy merges the pull request. |
| 15. Delegation | None. |
| 16. Risks | F: free space is small. Worktree holds a full checkout, build target and honest stale marker. Office binary swaps once at end. |
| 17. Completion and refusal | Complete when the shape table, route walk, bad route proof, cost, ticket, evidence, gate and pull request exist. Refuse raw reads, raw writes, silent cuts, C: writes, temp paths and gate weakening. Refuse any bypass of a named refusal. |
