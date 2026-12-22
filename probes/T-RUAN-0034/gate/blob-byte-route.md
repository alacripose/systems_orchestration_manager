# T-RUAN-0034: byte-exact blob route record

| Field | Value |
|---|---|
| Status | Blocked on free space for build. ticket and record complete |
| Branch | `ruan/blob-byte-route` |
| Worktree | `lives/ruan/blob-byte-route` |
| Base | `c6362d425bbb31c12ac356356e74153526c04209` |
| Author | `Ruan <ruan@family>` |
| Opened | 2026-12-22 |

## One line for the next reader

```text
When built: devkit-example read --blob <rev>:<path> --ticket <id> returns bytes as canonical base64 with bytes, blob_id, and blake3_of_object_bytes. devkit-example write --path <target> --blob <rev>:<path> --ticket <id> --proof <envelope> writes those exact bytes inside an allowed root. A pass is bytes: 87036 with recomputed blob id d9c0611f94f68dd6d2f706a67cd1d9b015c2f664. Neither command exists yet because free space is below 2 GB.
```

## Space first

The first read ran through the door with the declared diskfree artifact.
The first call used the earlier office ticket suffix because this ticket did not exist yet.

```text
command: devkit-example run --program lives/ruan/build/diskfree/target/release/diskfree.exe --ticket "T-RUAN-0033 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager"
stdout: path=F:/ available_to_caller_bytes=387653632 total_bytes=249304182784 total_free_bytes=387653632
stdout_digest: blake3:d3af386c51a7c9394a2ed8eabf8a59ada31686e73e0b1cf65697433de7b523dd
```

| Item | Value |
|---|---|
| Available bytes | `387653632` |
| 2 GB threshold | `2147483648` bytes |
| Build allowed | `no` |
| Later read after fetch | `385650688` bytes |

The read is below the build threshold.
I did not build.
Free space is the one prerequisite.

No source file changed, and no route crate or test exists in this turn.

## Governing reads

| Document | Bytes | Lines | Digest |
|---|---|---|---|
| Contract revision `1.2` | `85367` | `1965` | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office `AGENTS.md` | `55748` | `574` | `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059` |
| Worktree `AGENTS.md` | `56321` | `574` | `blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112` |

I read the contract through the door before writing this record.
The read used suffix `@civilians`.

## Door work and receipts

| Step | Answer |
|---|---|
| Fetch main | `fetch --remote origin --ref main` held, `new_head` `c6362d425bbb31c12ac356356e74153526c04209`, row digest `blake3:6e4ae0b97bfdb396250e65997e211dd4236a6b7e44a48daf7ea19fd7203f1926` |
| Full worktree try | `worktree --add... --branch ruan/blob-byte-route --base c6362d42` refused `worktree-add-failed` after the full checkout ran out of space |
| Sparse worktree | `worktree --add... --use ruan/blob-byte-route --exclude...` held, `excluded_count` `32`, `used` `true` |
| Lifestream | Refused `lifestream-not-answering` with the detail in the collision row below |
| Branch | `ruan/blob-byte-route` exists at base `c6362d425bbb31c12ac356356e74153526c04209` |
| Prose gate | Pass with `prose_files` `2`, `prose_strings` `323`, `findings` `0` on the ticket and record copies |

The lifestream port refuses connections.
I continued through the door only.

## Mira rows read through the door

| Branch fact | Value |
|---|---|
| Branch tip | `3ca898b6f07d486c77829026aa524df64bf25c34` |
| Source files | `probes/T-MIRA-0002/rebuild-recipe-record.md`, `probes/T-MIRA-0003/wasm-drift-record.md`, `tickets/T-MIRA-0003-wasm-drift.md` |

The full quoted lines sit in the ticket.
The key refusal codes follow.

| File and line | Refusal or gap |
|---|---|
| `probes/T-MIRA-0002/rebuild-recipe-record.md:23` | Door `run` text decode turned the blob into a `105022`-byte capture with UTF-8 replacement bytes. |
| `probes/T-MIRA-0002/rebuild-recipe-record.md:27` | Git `worktree`, `sparse-checkout`, and `archive` refused `run-script-subcommand-refused`. |
| `probes/T-MIRA-0002/rebuild-recipe-record.md:28` | Office `worktree --add` refused `worktree-add-failed` with `fatal: invalid reference: 9f438e1`. |
| `probes/T-MIRA-0002/rebuild-recipe-record.md:29` | Civilians `worktree --add` refused `drift-marker-absent` for the missing marker. |
| `probes/T-MIRA-0003/wasm-drift-record.md:50` | Git `checkout` refused `run-script-subcommand-refused`. |
| `probes/T-MIRA-0003/wasm-drift-record.md:51` | Git `restore` refused `run-script-subcommand-refused`. |
| `probes/T-MIRA-0003/wasm-drift-record.md:54` | The tree still holds the `176423`-byte file, not the `87036`-byte committed blob. |
| `tickets/T-MIRA-0003-wasm-drift.md:9` | Gap row names both sizes and both blob ids. |
| `tickets/T-MIRA-0003-wasm-drift.md:28` | Known risk says the door refused restore and the check stays off the pinned gate list. |
| `tickets/T-MIRA-0003-wasm-drift.md:42` | Restore attempt refused and the file stayed `176423` bytes. |

## Collision rows

```jsonl
{"id":"C1","kind":"door refusal","route":"fetch --get origin/main","refusal":"fetch-program-undeclared","detail":"declared empty; name origin/main","action":"Used fetch --remote origin --ref main; held with new_head c6362d425bbb31c12ac356356e74153526c04209."}
{"id":"C2","kind":"door refusal","route":"worktree --add lives/ruan/blob-byte-route --branch ruan/blob-byte-route --base c6362d42","refusal":"worktree-add-failed","detail":"full checkout ran out of space; fatal: Could not reset index file to revision 'HEAD'","action":"Used sparse worktree --use with exclusions named in the ticket; held."}
{"id":"C3","kind":"door refusal","route":"lifestream --say ... --as ruan","refusal":"lifestream-not-answering","detail":"192.168.0.2:8842: No connection could be made because the target machine actively refused it. (os error 10061)","action":"Continued through the door only."}
```

## Route shapes

The ticket carries the full read and write rules.
The read route uses `read --blob <rev>:<path>` and returns raw bytes through `git cat-file blob`.

The write route uses `write --path <target> --blob <rev>:<path>` with the existing two-key proof.
It accepts only the office root and declared project roots.
It refuses a size mismatch unless the active ticket names the target file.

I reject the existing `worktree --add --base` route.
That route runs against the office repository and fails for the Civilians commit.
A whole checkout also uses more space than a single-file restore.

## Standing bounds

`reach` stays the only diagnostic.
A guest-side probe waits for a real need and a declared program, not a new verb.
The two selftest side-effect edits stay uncommitted.

The selftest writes to `orchestration-devkit/evidence/patterns.txt` and `orchestration-devkit/scope/programs.json`.

## What did not run

No build ran.
No route test ran.
No source edit exists.

No Debian act ran because Debian does not bear on this Windows Git route.
No Codex or Claude Code call exists.
No push to `main` exists.

Free space is the one prerequisite for the route build and its real-world check.
