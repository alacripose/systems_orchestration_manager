# T-RUAN-0037 record: declared tree removal and the ala-cities-target scope

## One: work facts

| Fact | Value |
|---|---|
| Branch | `ruan/remove-declared-tree` |
| Base | `6b74c4128be528fe24dbe4749a8d3df38803fa5c` |
| Worktree | `F:/Documents/systems_orchestration_manager/lives/ruan/remove-declared-tree` |
| Author | `Ruan <ruan@family>` |
| Route | `remove-declared-tree` |
| Route record | `probes/T-RUAN-0037/remove-declared-tree.md` |
| Breach rows | `probes/T-RUAN-0037/breach-rows.md` |
| Evidence folder | `probes/T-RUAN-0037/evidence` |
| Gate folder | `probes/T-RUAN-0037/gate` |
| Build target | `lives/ruan/build/t36-build/target` |
| Built door bytes | `7571456` |
| Built door digest | `blake3:e7d20a1fb7aff681b0b09acd2096273dbd7e51344bb49c8185fde2e4057c5a1a` |
| Marker digest | `blake3:cd06fb23a6b1279881dcdd5c97c6333f31685d99824cd2a76822f8d60ff54447` |
| Scope list digest | `blake3:c42a67ad8a4eaceed114f6db3acad9b68ef4e697cd06e45b668d002980c916e4` |
| Prose gate tool digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |

I wrote the source through door `prove-write` with the worktree ticket suffix.

| Source file | Bytes | Digest |
|---|---|---|
| `main.rs` | `238181` | `blake3:b1032017c523500ee0c06514196af2905625bc7319308458507b195337ca1a90` |
| `act.rs` | `219491` | `blake3:ffe5ce37f87d2ba7cb4b031f6077375a30014f7ee455e475548e8844831d11fd` |
| `tree_remove.rs` | `13877` | `blake3:4168e8a640d94180a3d38cc951b7a50efe077e5851fefa90123ced94c69e13be` |

The branch carries the breach rows in their own commit first.

I used no Codex or Claude Code.

I worked only on the branch and never on `main`.

## Two: free bytes measured through the door

The diskfree artifact is `lives/ruan/build/diskfree/target/release/diskfree.exe`.

I called it through door `run --program` from the office root.

| Step | `available_to_caller_bytes` | Note |
|---|---|---|
| Free bytes at start of work | `477302784` | First door reading |
| After sparse worktree add | `424165376` | Worktree created with forty excludes |
| Before build | `421691392` | Scratch target ready |
| After build | `123936768` | Build held with the small profile |
| Before test removal | `125874176` | Scratch tree present |
| After test removal | `125378560` | Door receipts and logs changed the reading |
| Repeated reading after tests | `124649472` | Two fresh readings matched exactly |

The exact lines printed by the artifact were:

```text
path=F:/ available_to_caller_bytes=125874176 total_bytes=249304182784 total_free_bytes=125874176
path=F:/ available_to_caller_bytes=125378560 total_bytes=249304182784 total_free_bytes=125378560
path=F:/ available_to_caller_bytes=124649472 total_bytes=249304182784 total_free_bytes=124649472
```

## Three: build and failed-target clearing

I cleared the previous ticket target through door `remove-tree` with this ticket and a signed claim.

The route held true.

Two later failed builds also left targets.

I cleared each target through door `remove-tree` with this ticket and a signed claim.

Each clear held true before I rebuilt.

| Clear fact | Value |
|---|---|
| First clear files | `388` |
| First clear digest | `blake3:7dd16089241d724531244643e354e4b9539c36ed49ba7c7716c15c537188bb21` |
| Later clear files | `666` each |

The build used the family small Rust profile.

It used no full debug info, stripped symbols, no incremental data and one shared target directory.

The final build held true with cargo exit `0`.

The scratch-built door installed at the office path through `prove-write --encoding base64`.

The install held true.

I emitted the official marker through door `drift --emit`.

The marker check held true.

The source tree passed the full door selftest.

| Build fact | Value |
|---|---|
| Final cargo exit | `0` |
| Installed door bytes | `7571456` |
| Installed door digest | `blake3:e7d20a1fb7aff681b0b09acd2096273dbd7e51344bb49c8185fde2e4057c5a1a` |
| Selftest | `445/445` held |
| Marker parent | `69a5253a6161fb3c8a7354060e257bfee931b082` |
| Marker source digest | `blake3:2d957e70259c575e19865b6e5b8fe6308af4fda5079a9fa00cb6eb571b6d321e` |

The new rows also held.

| New selftest row | Result |
|---|---|
| `a-declared-tree-claim-names-path-and-ticket` | Held |
| `a-declared-tree-route-refuses-the-office-root` | Held |
| `a-declared-tree-scan-finds-no-git-in-an-ordinary-tree` | Held |

## Four: route and read-only scope

The new route is `remove-declared-tree` in `tree_remove.rs` and `main.rs`.

It takes `--path`, `--ticket` and `--proof`.

The claim shape is `remove-declared-tree|{tidy path}|{ticket}`.

The route calls the declared-scope check before the removal act.

It refuses the office root with `remove-declared-tree-refused`.

It refuses a path inside the office root with `remove-declared-tree-office-refused`.

It refuses a wildcard with `remove-declared-tree-wildcard-refused`.

It refuses any `.git` path or tree with `remove-declared-tree-git-refused`.

It refuses an absent path or non-directory with `remove-declared-tree-absent` or `remove-declared-tree-not-a-directory`.

It lists each removed file and returns `files`, `files_named` and `listing_digest`.

The existing `remove-tree` route kept its office-only check.

The scope route `scope --declare` now takes `--read-only`.

The projects list carries the new row.

I added the row through the door and did not edit the file by hand.

| Scope fact | Value |
|---|---|
| Declaration route | `scope --declare ala-cities-target --root F:/ala-cities-target --read-only` |
| Added | `true` |
| Kind | `read-only` |
| Projects before | `74` |
| Projects after | `75` |
| Row digest | `blake3:c42a67ad8a4eaceed114f6db3acad9b68ef4e697cd06e45b668d002980c916e4` |

The row reads:

```json
{"name":"ala-cities-target","read_only":true,"root":"F:/ala-cities-target"}
```

Door `list` answered at `F:/ala-cities-target` with a naming ticket.

| Read check | Value |
|---|---|
| Root list | Held true, count `5`, digest `blake3:3545200d189bb2fdc2d4159f6c10dd7ceaf41894063e2862b83055f5dfd0151e` |
| `task-11` list | Held true, count `3` |
| `.rustc_info.json` read | Held true, bytes `1388`, digest `blake3:d48a294f66cf0087c15b3d2bacd7a8b99efa837dce8953f50e99f7f30088fa8d` |
| Wrong-ticket list | Held false, refusal `ticket-does-not-name-the-project` |

## Five: door test evidence

I created a two-file scratch tree at `F:/agent_god_build/t37-ruan-scratch` through door `prove-write`.

It held one file at the root and one nested file under `sub`.

The answer files live in the probe evidence folder.

| Test | Answer file | Result |
|---|---|---|
| Scratch tree list before removal | `evidence/t37-test-list-before.json` | Held true, count `2`, digest `blake3:7127d7e333a68aa0b0b9f3b56f00a28a5a0903c596aac6281d8ea2c3d8404e20` |
| Note read before removal | `evidence/t37-test-read-before.json` | Held true, bytes `57` |
| Wrong-project ticket removal | `evidence/t37-test-wrong-ticket.json` | Held false, `ticket-does-not-name-the-project` |
| Office root removal | `evidence/t37-test-office-root.json` | Held false, `remove-declared-tree-refused` |
| Path inside office root | `evidence/t37-test-inside-office.json` | Held false, `remove-declared-tree-office-refused` |
| `.git` path removal | `evidence/t37-test-git-path.json` | Held false, `remove-declared-tree-git-refused` |
| Undeclared path removal | `evidence/t37-test-undeclared.json` | Held false, `scope-out` |
| `remove-tree` outside office | `evidence/t37-test-remove-tree-outside.json` | Held false, `scope-out` |
| Declared tree removal with naming ticket | `evidence/t37-test-remove-ok.json` | Held true, `2` files removed |
| Read back after removal | `evidence/t37-test-read-after.json` | Held false, `read-failed`, os error `3` |
| List back after removal | `evidence/t37-test-list-after.json` | Held false, `list-failed` |
| Ala path removal with office ticket | `evidence/t37-test-ala-removal-refused.json` | Held false, `ticket-does-not-name-the-project` |

The wrong-project refusal reads:

```json
{"detail":"ticket-does-not-name-the-project: F:\\agent_god_build\\t37-ruan-scratch is under agent_god_build, and the ticket names Some(\"systems_orchestration_manager\")","held":false,"refusal":"ticket-does-not-name-the-project"}
```

The ala path removal refusal reads:

```json
{"detail":"ticket-does-not-name-the-project: F:\\ala-cities-target\\task-11\\debug is under ala-cities-target, and the ticket names Some(\"systems_orchestration_manager\")","held":false,"refusal":"ticket-does-not-name-the-project"}
```

The successful removal answer reads:

```json
{"claim":"remove-declared-tree|F:/agent_god_build/t37-ruan-scratch|T-RUAN-0037 agents=blake3:f61f1c47f71af7445715680ba60b54b53ad944e6f89183e39ee2974cf9630756@agent_god_build","files":2,"files_named":["F:\\agent_god_build\\t37-ruan-scratch\\note.txt","F:\\agent_god_build\\t37-ruan-scratch\\sub\\inner.txt"],"held":true,"listing_digest":"blake3:7febebc2913b82817476aae61f079591b745d2047cfa028cdf8f7a538a10e88b","project":"agent_god_build","verified":"5af58e234e581e3a2f1d55f107558a5d04b8d43f1fee15ae33f67a4e63a9ede6 signed by 2 distinct keys"}
```

The read-back refusal reads:

```json
{"detail":"The system cannot find the path specified. (os error 3)","held":false,"path":"F:\\agent_god_build\\t37-ruan-scratch\\note.txt","refusal":"read-failed"}
```

I ran a fresh `list` and `read` after removal and both refused.

The other paths did not change.

| Sanity fact | Before | After |
|---|---|---|
| `F:/agent_god_build` list digest | `blake3:57dfb875499e8ba05a2f9916647cfb404f061c0d11532b50d9265fb1a0bc82cb` | Same |
| `F:/agent_god_build` count | `7` | `7` |
| `F:/ala-cities-target` list digest | `blake3:3545200d189bb2fdc2d4159f6c10dd7ceaf41894063e2862b83055f5dfd0151e` | Same |
| `F:/ala-cities-target` count | `5` | `5` |

The lifestream attempt refused with `lifestream-not-answering`.

The detail named the stream address and os error in the evidence file.

Debian answered through door `debian-read` with `Debian GNU/Linux 13 (trixie)`.

Debian did not bear on the route question.

## Six: collision rows

```jsonl
{"id":"C1","kind":"disk wall","route":"initial full worktree add","refusal":"timeout with F: near full","detail":"The first worktree add timed out and left the disk close to full.","action":"Removed the worktree and added it sparse with forty excludes."}
{"id":"C2","kind":"compile failure","route":"cargo build in shared scratch target","refusal":"rustc error on an over-escaped backslash and a shadowed refusal variable","detail":"Two builds failed on source errors.","action":"Cleared each target through door remove-tree with this ticket before the next build."}
{"id":"C3","kind":"door refusal","route":"prove-write to the running office door path","refusal":"write-short","detail":"Access is denied. (os error 5): nothing was written, the old record stands, and the partial file is removed","action":"Quoted the refusal and installed the scratch-built door with its own prove-write and a temporary marker."}
{"id":"C4","kind":"prose gate refusal","route":"pinned gate on the first gate copies","refusal":"prose-refused","detail":"24 findings across 4 files with 518 prose strings","action":"Split long sentences and moved numbers and paths into tables or fences."}
{"id":"C5","kind":"prose gate refusal","route":"pinned gate on the second gate copies","refusal":"prose-refused","detail":"4 findings in the ticket clause 17 table","action":"Shortened four table cells and reran the gate."}
```

## Seven: breach rows and prose gate

The breach rows live in the probe folder.

They hold their own commit before the route delivery.

I ran the family prose writer over each draft through the door stream.

I ran the pinned gate on the gate folder through the door stream.

| Gate fact | Value |
|---|---|
| Tool | `F:/Documents/prose-fundamentals/tools/family_prose_gate.py` |
| Tool digest | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |
| Result | Pass with zero findings at floor one |
| Gate copies | `probes/T-RUAN-0037/gate/T-RUAN-0037.md`, `remove-declared-tree.md`, `breach-rows.md` and `docs-checks.md` |
| Gate root | `lives/ruan/remove-declared-tree/probes/T-RUAN-0037/gate` |

## Eight: delivery and next reader

I committed the breach rows first in their own commit.

I committed the source, ticket, record, evidence and gate copies after the gate pass.

The work stayed on branch `ruan/remove-declared-tree` and never on `main`.

I did not delete family data in this piece.

`F:/agent_god_build/civ_world` stayed untouched.

`F:/agent_god_build/debug` and `F:/civ_target/debug` stayed untouched for Perrin.

Next reader line:

```text
Perrin can remove the approved trees with remove-declared-tree, a naming ticket and a signed claim; keep F:/agent_god_build/civ_world untouched.
```
