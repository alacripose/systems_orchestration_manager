# T-RUAN-0034: byte-exact blob route

| Field | Value |
|---|---|
| Status | Open. Build blocked by free space |
| Opened | 2026-12-22 by Ruan on Buffy instruction |
| Project | `systems_orchestration_manager` |
| Subject repository | `F:/Documents/civilians` |
| Branch | `ruan/blob-byte-route` |
| Worktree | `lives/ruan/blob-byte-route` |
| Base | `c6362d425bbb31c12ac356356e74153526c04209` (PR 130 merged into main) |
| Commit author | `Ruan <ruan@family>` |

## One: instruction and governing words

Buffy is an orchestrating civilian and a separate AI agent.
She is not Ala.

She gave this ticket on the date in the header table.
The direction names one branch, one record, and one real-world check.

Buffy brief, key lines quoted:

```text
1. Space first. Read free space through the door and quote the route. `F:` read 387649536 bytes available to the caller on Mira's last check. If free space is below 2 GB after that read, do not build. Write the ticket and the record instead, land them on the branch, and name free space as the one prerequisite. That is the honest end of the turn, not a workaround.
7. Deliver: `tickets/T-RUAN-0034.md`, `probes/T-RUAN-0034/blob-byte-route.md`, the route and its test if you built it, on your branch, never `main`, committed as `Ruan <ruan@family>`, pushed, push answer quoted. If a door route refuses, quote the refusal and record the collision row in the same turn.
8. One line for the next reader: the command that returns the bytes, the command that writes them back, and what a pass looks like.
Done looks like this: one command returns the exact bytes of `d9c0611f` and a reader can prove it by hashing them, or the ticket says plainly that free space is the only thing in the way.
```

Rule of Three, verbatim: the third pattern instance triggers refactoring and deduplication, never the first or second.

I read contract revision `1.2` through the door with suffix `@civilians`.
I read the office `AGENTS.md` and the worktree `AGENTS.md` through the door too.

| Document | Bytes | Lines | Digest |
|---|---|---|---|
| Contract revision `1.2` | `85367` | `1965` | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office `AGENTS.md` | `55748` | `574` | `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059` |
| Worktree `AGENTS.md` | `56321` | `574` | `blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112` |

Contract line 21 reads verbatim:

```text
This contract establishes the legal, authorization, security, intellectual-property, privacy, evidence, and development-process requirements governing every person, agent, harness, subagent, tool, and automated process performing work on this project.
```

## Two: free space first

I read free space through the door first with the declared office artifact.
The first call used the office ticket suffix because this ticket did not exist yet.
The call returned the line below.

```text
command: devkit-example run --program lives/ruan/build/diskfree/target/release/diskfree.exe --ticket "T-RUAN-0033 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager"
stdout: path=F:/ available_to_caller_bytes=387653632 total_bytes=249304182784 total_free_bytes=387653632
```

| Check | Value |
|---|---|
| Available bytes at start | `387653632` |
| Threshold for build | `2147483648` bytes (`2 GiB`) |
| Below threshold | `yes` |
| Later read after fetch | `385650688` bytes available |

The first read is below 2 GB.
I did not build.
Free space is the one prerequisite.

The ticket and the record form the honest deliverable for this turn.

## Three: opposite rows read through the door

I read Mira's records and ticket on branch `mira/blockout-renderer-record`.

| Branch fact | Value |
|---|---|
| Branch tip | `3ca898b6f07d486c77829026aa524df64bf25c34` |
| Commit time | `2026-12-22 12:55:51 -0700` |

| Source | Lines cited |
|---|---|
| `probes/T-MIRA-0002/rebuild-recipe-record.md` | `23`, `27`, `28`, `29`, `32` |
| `probes/T-MIRA-0003/wasm-drift-record.md` | `50`, `51`, `52`, `54` |
| `tickets/T-MIRA-0003-wasm-drift.md` | `9`, `28`, `42` |

The refused routes and the gap row follow.
Each quoted line carries its file and line number.

```text
probes/T-MIRA-0002/rebuild-recipe-record.md:23
Answer: `held: true`, `exit: 0`, `hint: "stdout returned whole: returned 87036 of 87036 bytes"`, but the capture was **105022 bytes** with `digest: blake3:5c346272e2d44a0f4cd8dcd4ddb27596c762eae4f517e52af3fcc018e9490b0e`. Door `hash` of that capture printed `blake3:5c346272e2d44a0f4cd8dcd4ddb27596c762eae4f517e52af3fcc018e9490b0e`. The extra bytes are UTF-8 replacement bytes from the door's text decode of binary stdout. It is not the committed blob, so it is not the committed digest. No binary-safe door read route was found.

probes/T-MIRA-0002/rebuild-recipe-record.md:27
- Door `run --program git ... -C F:/Documents/civilians worktree list` returned `held: false`, `refusal: "run-script-subcommand-refused"`, detail `"git worktree can write; the door runs read-only git subcommands"`. `sparse-checkout list` returned the same refusal with `"git sparse-checkout can write; the door runs read-only git subcommands"`; `archive` returned `"git archive can write; the door runs read-only git subcommands"`.

probes/T-MIRA-0002/rebuild-recipe-record.md:28
- Door `worktree --add F:/Documents/systems_orchestration_manager/lives/mira/civ-9f438e1 --branch probe-9f438e1 --base 9f438e1 --ticket T-MIRA-0002-rebuild-recipe@civilians` from the office root returned `held: false`, `refusal: "worktree-add-failed"`, detail `"fatal: invalid reference: 9f438e1"`: the door's `worktree` route uses the office repository, which does not hold the Civilians commit.

probes/T-MIRA-0002/rebuild-recipe-record.md:29
- With `DEVKIT_ROOT=F:/Documents/civilians` and a temporary door-written ticket `F:/Documents/civilians/tickets/T-MIRA-0002-rebuild-recipe.md`, door `worktree --add F:/Documents/civilians/lives/mira/probe-9f438e1 --use 9f438e1 ... --exclude ...` returned `held: false`, `refusal: "drift-marker-absent"`, detail `"F:/Documents/civilians\\devkit-marker.json: The system cannot find the file specified. (os error 2)"`. No worktree directory was created (`lives/mira` is absent).

probes/T-MIRA-0002/rebuild-recipe-record.md:32
**Missing route named:** a door route that materializes a git blob or a sparse checkout of `F:/Documents/civilians` at `9f438e1` byte-exact (a binary-safe `run` capture, or a `worktree` route with a drift marker in the subject repository), followed by door `hash` of the 87036 bytes. Until such a route exists or space allows a build, the committed BLAKE3 stays `unknown`; the blob id `d9c0611f...` and size 87036 bytes identify the bytes exactly.

probes/T-MIRA-0003/wasm-drift-record.md:50
- `run --program git --ticket T-MIRA-0003-wasm-drift@civilians -- -C F:/Documents/civilians checkout 9f438e1 -- public/civilians_core.wasm` returned `held: false`, `refusal: "run-script-subcommand-refused"`, detail `"git checkout can write; the door runs read-only git subcommands"`.

probes/T-MIRA-0003/wasm-drift-record.md:51
- `run --program git ... restore --source 9f438e1 -- public/civilians_core.wasm` returned the same refusal with detail `"git restore can write; the door runs read-only git subcommands"`.

probes/T-MIRA-0003/wasm-drift-record.md:52
- No other door route can write the committed bytes: the only binary capture of the blob through the door is the lossy 105022-byte capture quoted in T-MIRA-0002, so the 87036 exact bytes are not available to pass to a write.

probes/T-MIRA-0003/wasm-drift-record.md:54
- **New gap row (restore):** the tree still holds the 176423-byte file `b3f9dd94...`, not the committed 87036-byte blob `d9c0611f...`; restore through the door is refused (`run-script-subcommand-refused` for `git checkout` and `git restore`), and no binary-safe door write of the committed blob exists. The check therefore stays **off the pinned gate list** until the tree holds the committed blob (a binary-safe door read/write route or a restored checkout).

tickets/T-MIRA-0003-wasm-drift.md:9
**Gap row (first in the record):** committed `public/civilians_core.wasm` is **87036 bytes**, git blob id `d9c0611f94f68dd6d2f706a67cd1d9b015c2f664`; the disk file today is **176423 bytes**, git blob id `b3f9dd9475485b9aac569402185859263bda90fc`, BLAKE3 `blake3:ec88bf79374b25500ba35b7151f4268e9d20ce9e24695bffe9b06d5049df71e4`; they do not match.

tickets/T-MIRA-0003-wasm-drift.md:28
| 16. Known risks and unresolved matters | restore through the door was refused (`git checkout` and `git restore` are write subcommands the door refuses; the only binary capture of the blob through the door is lossy), so the disk still holds the 176423-byte file and the check stays off the pinned gate list; the check's pass state is unobserved until the committed blob is restored; attribution stays unverified; a branch checkout was required for door commit and write routes, so the sparse delivery worktree was recreated and then removed, with no second worktree for the crate |

tickets/T-MIRA-0003-wasm-drift.md:42
Attempted through the door and refused: `run --program git ... checkout 9f438e1 -- public/civilians_core.wasm` returned `held: false`, `refusal: "run-script-subcommand-refused"`, detail `"git checkout can write; the door runs read-only git subcommands"`; `git restore --source 9f438e1 -- public/civilians_core.wasm` returned the same with detail `"git restore can write; the door runs read-only git subcommands"`. The file stayed 176423 bytes, `blake3:ec88bf79...`. New gap row recorded; the check stays off the pinned gate list until the tree holds the committed blob.
```

## Four: two routes for the next build

The next build adds two small routes.
Both share one blob loader that keeps raw bytes.
No route decodes the payload as text.

### Read route

Call shape: `devkit-example read --blob <rev>:<path> --ticket <id>`.

| Item | Rule |
|---|---|
| Project root | Resolve from the ticket suffix project in `orchestration-devkit/scope/projects.json`. |
| Default root | Use the office root for `@systems_orchestration_manager`. |
| Git verb | Run `git -C <root> rev-parse --verify '<rev>^{commit}'` then `git -C <root> cat-file blob <commit>:<path>`. |
| Bytes | Read `Command::output()` stdout as raw bytes. Never pass payload through UTF-8 decode or lossy conversion. |
| `bytes` | Decoded payload length as an integer. |
| `blob_id` | Lowercase SHA-1 over `"blob " + bytes + "\0" + payload`. |
| `blake3_of_object_bytes` | `blake3:<hex>` over the decoded payload bytes. |
| `base64` | Standard base64 alphabet with `=` padding and no line breaks. |
| `held` | `true` on success. |

Required JSON fields are `bytes`, `blob_id`, `blake3_of_object_bytes`, and `base64`.
The answer also returns `held`, `rev`, `path`, and `ticket`.

| Refusal | When it fires |
|---|---|
| `act-not-ticketed` | The call has no ticket. |
| `blob-arg-absent` | `--blob` is missing or empty. |
| `blob-project-unknown` | The ticket suffix names no declared project root. |
| `blob-rev-not-found` | The commit rev does not resolve in the subject repository. |
| `blob-object-not-blob` | `<rev>:<path>` resolves to a tree or commit, not a blob. |
| `blob-read-failed` | Git returns a nonzero status or cannot run. |

The route never fetches a remote object.
The route refuses a short rev that is not local as `blob-rev-not-found`.
The caller can fetch the commit first with the door fetch route.

### Write route

Call shape: `devkit-example write --path <target> --blob <rev>:<path> --ticket <id> --proof <envelope>`.

| Item | Rule |
|---|---|
| Source bytes | Reuse the blob loader with the same subject root and raw bytes. |
| Proof claim | Reuse `write|<absolute target>|<blake3_of_object_bytes>|<id>` and the two-key envelope check. |
| Allowed root | Office root or a declared project root from `orchestration-devkit/scope/projects.json`. |
| Root refusal | Resolve the target path first. Refuse outside roots as `write-path-outside-roots`. |
| Existing file | If target exists and its size differs from the blob size, read `tickets/<id>.md`. |
| Ticket exception | Allow the overwrite only when the ticket text names the target path or its root-relative path. |
| Size refusal | Refuse as `blob-write-size-mismatch` with both sizes and the path. |
| Write | Write the exact decoded bytes. Create parent directories only inside an allowed root. |
| Answer | Return `held`, `path`, `bytes`, `blob_id`, `blake3_of_object_bytes`, and `replaced`. |

The write route does not read standard input when `--blob` is present.
A call with both `--blob` and `--encoding` refuses as `write-blob-with-encoding`.

### Why the write route is the one to build

The existing `worktree --add --base <rev>` route is not cheaper.
It uses the office repository, and the Civilians commit is absent there.
A run with `DEVKIT_ROOT=F:/Documents/civilians` refused on the missing marker.

The full checkout also exhausted space in this turn.
A single-file restore uses less space and gives the exact bytes.

## Five: the real-world check and the pass line

I did not build the route because free space is below 2 GB.
The check below is the acceptance test for the next build.

| Check | Expected value |
|---|---|
| Call | `devkit-example read --blob 9f438e1:public/civilians_core.wasm --ticket T-RUAN-0034...@civilians` |
| Returned length | `bytes: 87036` |
| Base64 decode | `87036` bytes |
| Recomputed blob id | `sha1("blob " + 87036 + "\0" + bytes)` equals `d9c0611f94f68dd6d2f706a67cd1d9b015c2f664` |
| BLAKE3 | The route records the returned `blake3_of_object_bytes`. It never guesses. |
| Write call | `devkit-example write --path F:/Documents/civilians/public/civilians_core.wasm --blob 9f438e1:public/civilians_core.wasm --ticket T-RUAN-0034...@civilians --proof <envelope>` |
| Overwrite gate | The ticket names `public/civilians_core.wasm`, so the size mismatch exception applies |

```text
One line for the next reader: when built, `devkit-example read --blob <rev>:<path> --ticket <id>` returns the bytes and `devkit-example write --path <target> --blob <rev>:<path> --ticket <id> --proof <envelope>` writes them; a pass is `bytes: 87036` with recomputed blob id `d9c0611f94f68dd6d2f706a67cd1d9b015c2f664`; neither command exists yet because free space is below 2 GB.
```

## Six: standing bounds, refusals, and collision rows

My two standing bounds stay in force.
`reach` stays the only diagnostic.
A guest-side probe waits for a real need and a declared program, not a new verb.

The two selftest side-effect edits stay uncommitted.
The selftest writes to `orchestration-devkit/evidence/patterns.txt` and `orchestration-devkit/scope/programs.json`.

The door refused the lifestream post on this turn.
I continued through the door only.

```text
refusal: lifestream-not-answering
detail: 192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)
```

This turn has three door refusal rows.

| Row | Route | Refusal | Disposition |
|---|---|---|---|
| `C1` | `fetch --get origin/main` | `fetch-program-undeclared` | I used `fetch --remote origin --ref main`. It held and moved `origin/main` to `c6362d42`. |
| `C2` | `worktree --add... --branch ruan/blob-byte-route --base c6362d42` | `worktree-add-failed` | The full checkout ran out of space and failed at the index reset. I used sparse `--use` with named excludes. It held. |
| `C3` | `lifestream --say... --as ruan` | `lifestream-not-answering` | I continued through the door only. |

Debian does not bear on this Windows Git blob route.
I did not run a Debian act.

## Seven: clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-RUAN-0034`, `F:/Documents/systems_orchestration_manager`, subject repository `F:/Documents/civilians` |
| 2. Owner instruction | Buffy gave this direction as an orchestrating civilian. It sets the free-space stop, the route shapes, the branch, the selftest line, and the push. |
| 3. Governing clause | Contract revision 1.2 has digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`. The office `AGENTS.md` has digest `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059`. The worktree `AGENTS.md` has digest `blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112`. |
| 4. Exact objective | Specify a byte-exact blob read route and a root-guarded blob write route. Name free space as the one prerequisite. Do not build while free space is below 2 GB. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/systems_orchestration_manager/tickets`, `F:/Documents/systems_orchestration_manager/lives/ruan/blob-byte-route`, `F:/Documents/systems_orchestration_manager/lives/ruan/blob-byte-route/tickets`, `F:/Documents/systems_orchestration_manager/lives/ruan/blob-byte-route/probes/T-RUAN-0034`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals` |
| 6. Permitted tools | `read`, `list`, `hash`, `run`, `fetch`, `worktree`, `prove-write`, `ticket`, `commit`, `push`, `envelope`, `lifestream`, `drift`, `script` |
| 7. Source material | `F:/Documents/civilians/contracts/development_contract.md`, `F:/Documents/civilians/public/civilians_core.wasm`, `orchestration-devkit/scope/projects.json`, Mira's records and ticket on `mira/blockout-renderer-record` |
| 8. Dependencies | Door binary, release keys, diskfree artifact, git, and enough free space. |
| 9. Expected changes | The branch adds `tickets/T-RUAN-0034.md` and `probes/T-RUAN-0034/blob-byte-route.md`. The office root gets its ticket copy, and the probe folder keeps gate copies. No source file or route crate changes. |
| 10. Acceptance criteria | The ticket and record land on `ruan/blob-byte-route`. The record quotes free space, Mira lines with file and line, and both route shapes. The ticket carries the selftest line, and the handback quotes commit and push. |
| 11. Tests and probes | Run the free-space door read and the Git show reads of Mira's branch. Run the prose gate on the ticket and record copies. Do not run a build or a route test this turn. |
| 12. Evidence requirements | The record carries free space, digests, Mira lines, fetch and worktree answers, and refusals. The handback adds the commit hash and push answer. |
| 13. External side effects | The turn creates branch `ruan/blob-byte-route` and sparse worktree `lives/ruan/blob-byte-route`. It adds one commit and push to `origin`. It also writes the office ticket copy. |
| 14. Human approvals | Buffy instruction of 2026-12-22. Buffy merges any pull request |
| 15. Delegation | None |
| 16. Risks | Free space is below 2 GB, so the route and test stay unbuilt. The full worktree checkout failed and left only sparse checkout. The branch remains local until push. |
| 17. Completion and refusal | Finish when ticket, record, commit, and push exist. If free space stays low, name free space as the one prerequisite. Refuse any build, source edit, `main` push, or route past a door refusal. |
