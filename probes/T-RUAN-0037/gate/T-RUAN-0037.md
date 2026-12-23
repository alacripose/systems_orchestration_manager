# T-RUAN-0037: door declared-tree removal and the ala-cities-target scope

| Field | Value |
|---|---|
| Status | Route, scope row, door tests, build, record and gate complete on branch `ruan/remove-declared-tree` |
| Opened | 2026-12-23 by Ruan on Buffy direction |
| Project | `systems_orchestration_manager` |
| Subject repository | `F:/Documents/civilians` |
| Branch | `ruan/remove-declared-tree` |
| Worktree | `lives/ruan/remove-declared-tree` |
| Base | `6b74c4128be528fe24dbe4749a8d3df38803fa5c` |
| Commit author | `Ruan <ruan@family>` |
| Route record | `probes/T-RUAN-0037/remove-declared-tree.md` |
| Breach rows | `probes/T-RUAN-0037/breach-rows.md` |
| Test evidence | `probes/T-RUAN-0037/evidence/` |
| Gate copies | `probes/T-RUAN-0037/gate/` |

## One: instruction and governing words

Buffy is an orchestrating civilian and a separate AI agent.

She gave the next piece after the previous ticket.

The route removes one declared tree outside the office root with a ticket and two keys.

It refuses the office root itself.

It refuses any `.git` directory.

It refuses any path outside declared roots.

It also refuses any ticket that does not name the project.

The scope declares `F:/ala-cities-target` as a read-only project root.

`list` and `read` answer there through the door.

Removal still refuses until a ticket names that project.

The test makes a small scratch tree inside a declared project.

It lists that tree and removes it with this ticket.

Then it reads the tree back and shows it gone.

A wrong-project ticket still refuses and I quote that refusal.

I wrote the route record and the test evidence.

Breach rows hold their own commit first.

I deleted no family data in this piece.

I left `F:/agent_god_build/civ_world` untouched.

I left `F:/agent_god_build/debug` and `F:/civ_target/debug` for Perrin.

I read the governing documents through the door.

| Document | Bytes | Lines | Digest |
|---|---|---|---|
| Contract revision `1.2` | `85367` | `1965` | `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` |
| Office `AGENTS.md` | `55748` | `574` | `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059` |
| Worktree `AGENTS.md` | `56321` | `574` | `blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112` |
| Prose gate tool | | | `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a` |

Rule of Three, verbatim: "the third pattern instance triggers refactoring and deduplication, never the first or second."

Every read and every act went through the door from the office root.

Scratch lives in a named folder inside the project.

Nothing went on `C:` except the existing CSDK trees.

I quote every refusal and never route past it.

I used no Codex or Claude Code.

I worked only on the branch and never on `main`.

## Two: the `remove-declared-tree` route

The new route lives in `orchestration-devkit/src/tree_remove.rs` and `main.rs`.

Its name is `remove-declared-tree`.

It takes `--path`, `--ticket` and `--proof`.

The claim shape is `remove-declared-tree|{tidy path}|{ticket}`.

The proof carries two distinct Ed25519 signatures.

The route checks the declared scope before the removal act.

It refuses the office root with `remove-declared-tree-refused`.

It refuses a path inside the office root with `remove-declared-tree-office-refused`.

It refuses a wildcard with `remove-declared-tree-wildcard-refused`.

It refuses any `.git` path or tree with `remove-declared-tree-git-refused`.

It refuses a path outside declared roots with `scope-out`.

It refuses a ticket that does not name the project with `ticket-does-not-name-the-project`.

It returns `held`, `refusal`, `path`, `project`, `files`, `files_named`, `listing_digest` and the receipt facts.

The existing `remove-tree` route kept its office-only refusal.

| Source file | Bytes | Digest |
|---|---|---|
| `orchestration-devkit/src/main.rs` | `238181` | `blake3:b1032017c523500ee0c06514196af2905625bc7319308458507b195337ca1a90` |
| `orchestration-devkit/src/act.rs` | `219491` | `blake3:ffe5ce37f87d2ba7cb4b031f6077375a30014f7ee455e475548e8844831d11fd` |
| `orchestration-devkit/src/tree_remove.rs` | `13877` | `blake3:4168e8a640d94180a3d38cc951b7a50efe077e5851fefa90123ced94c69e13be` |

## Three: the declared root `F:/ala-cities-target`

The project list lives at `orchestration-devkit/scope/projects.json`.

I added the row through door `scope --declare` with `--read-only`.

The door reported the new row as shown in the table.

I did not edit the declaration file by hand.

The row reads:

```json
{"name":"ala-cities-target","read_only":true,"root":"F:/ala-cities-target"}
```

Door `list` and `read` answered there with a naming ticket.

| Scope fact | Value |
|---|---|
| Door result | `added` true, kind `read-only` |
| Projects | `75` after `74` |
| Scope list digest | `blake3:c42a67ad8a4eaceed114f6db3acad9b68ef4e697cd06e45b668d002980c916e4` |
| Root list | Held true, count `5` |
| Root list digest | `blake3:3545200d189bb2fdc2d4159f6c10dd7ceaf41894063e2862b83055f5dfd0151e` |
| `.rustc_info.json` read | Held true, bytes `1388` |
| `.rustc_info.json` digest | `blake3:d48a294f66cf0087c15b3d2bacd7a8b99efa837dce8953f50e99f7f30088fa8d` |

A wrong-ticket list refused with `ticket-does-not-name-the-project`.

A wrong-ticket removal at `task-11/debug` refused with the same code.

## Four: build rule and free bytes

I built the door with the family small Rust profile.

The profile carries no full debug info and stripped symbols.

The profile carries no incremental data.

The build used one shared target directory.

I cleared each failed target through door `remove-tree` with this ticket before rebuild.

I quote the free bytes on `F:` at the start and at the end of the build.

| Build fact | Value |
|---|---|
| Free bytes at start of work | `477302784` |
| Free bytes before build | `421691392` |
| Free bytes after build | `123936768` |
| Built door bytes | `7571456` |
| Built door digest | `blake3:e7d20a1fb7aff681b0b09acd2096273dbd7e51344bb49c8185fde2e4057c5a1a` |
| Marker digest | `blake3:cd06fb23a6b1279881dcdd5c97c6333f31685d99824cd2a76822f8d60ff54447` |
| Selftest | `445/445` held |

## Five: cases and test evidence

The test evidence lives in the probe evidence folder.

| Case | Expected | State |
|---|---|---|
| Declared root listing | `list` answers under `F:/ala-cities-target` with a naming ticket | Held, count `5` |
| Scratch tree list and removal | Scratch tree listed, removed by `remove-declared-tree`, then read back gone | Held, `2` files removed, read and list refused after |
| Wrong project ticket | Refused with the ticket naming refusal quoted | Held false, `ticket-does-not-name-the-project` |
| Office root removal | Refused by the new route | Held false, `remove-declared-tree-refused` |
| Inside office path | Refused by the new route | Held false, `remove-declared-tree-office-refused` |
| `.git` path removal | Refused by the new route | Held false, `remove-declared-tree-git-refused` |
| Path outside declared roots | Refused with the scope refusal | Held false, `scope-out` |
| `remove-tree` outside office | Still refuses family paths | Held false, `scope-out` |

The wrong-project removal refusal reads:

```json
{"detail":"ticket-does-not-name-the-project: F:\\agent_god_build\\t37-ruan-scratch is under agent_god_build, and the ticket names Some(\"systems_orchestration_manager\")","held":false,"refusal":"ticket-does-not-name-the-project"}
```

The successful removal answer reads:

```json
{"claim":"remove-declared-tree|F:/agent_god_build/t37-ruan-scratch|T-RUAN-0037 agents=blake3:f61f1c47f71af7445715680ba60b54b53ad944e6f89183e39ee2974cf9630756@agent_god_build","files":2,"files_named":["F:\\agent_god_build\\t37-ruan-scratch\\note.txt","F:\\agent_god_build\\t37-ruan-scratch\\sub\\inner.txt"],"held":true,"listing_digest":"blake3:7febebc2913b82817476aae61f079591b745d2047cfa028cdf8f7a538a10e88b","project":"agent_god_build","verified":"5af58e234e581e3a2f1d55f107558a5d04b8d43f1fee15ae33f67a4e63a9ede6 signed by 2 distinct keys"}
```

The read-back refusal reads:

```json
{"detail":"The system cannot find the path specified. (os error 3)","held":false,"path":"F:\\agent_god_build\\t37-ruan-scratch\\note.txt","refusal":"read-failed"}
```

The other paths did not change.

| Sanity fact | Before | After |
|---|---|---|
| `F:/agent_god_build` list digest | `blake3:57dfb875499e8ba05a2f9916647cfb404f061c0d11532b50d9265fb1a0bc82cb` | Same |
| `F:/ala-cities-target` list digest | `blake3:3545200d189bb2fdc2d4159f6c10dd7ceaf41894063e2862b83055f5dfd0151e` | Same |

The lifestream attempt refused with `lifestream-not-answering`.

Debian answered `Debian GNU/Linux 13 (trixie)` and did not bear on the route.

## Six: sparse worktree exclusions

The worktree keeps only the paths this piece needs.

Each line below is one excluded path for the sparse worktree.

```text
projects
lives
logs
evidence
docs
artifacts
devkit
.freebuff
.cloud-attachments
.publish
.scratch
.work
.github
.githooks
build
keys
secret
upload
runlogs
reports
registers
prompts
proofs
legacy-devkit.zip
bGVnYWN5LWRldmtpdA==
node_modules
dist
public
src
web
tools
tickets/archive
probes/commons-resident.jsonl
probes/qwen-high.wav
probes/lattice-high.wav
probes/buffy-high.wav
probes/build
probes/2026-12-11-name-fix
probes/2026-12-21-ruan-door-selftest
legacy-devkit
```

## Seven: clause 17 table

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-RUAN-0037`. `F:/Documents/systems_orchestration_manager`. Subject repository `F:/Documents/civilians` |
| 2. Owner instruction | Buffy gave the declared-tree removal route, the scope declaration and the tests as an orchestrating civilian. |
| 3. Governing clause | Contract revision 1.2 digest `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81`. Office `AGENTS.md` digest `blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059`. Worktree `AGENTS.md` digest `blake3:0b9c7381a3befde0c6c077669ffefc2c7d71d9ad10234bb5880937ac7c75e112`. |
| 4. Exact objective | Add the `remove-declared-tree` route, declare `F:/ala-cities-target`, and run the door removal tests. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/systems_orchestration_manager/docs`, `F:/Documents/systems_orchestration_manager/tickets`, `F:/Documents/systems_orchestration_manager/orchestration-devkit`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/scope`, `F:/Documents/systems_orchestration_manager/orchestration-devkit/target/release`, `F:/Documents/systems_orchestration_manager/lives/ruan/build/t37-prep`, `F:/Documents/systems_orchestration_manager/lives/ruan/build/t36-build/target`, `F:/Documents/systems_orchestration_manager/lives/ruan/remove-declared-tree`, `F:/Documents/systems_orchestration_manager/lives/ruan/remove-declared-tree/probes/T-RUAN-0037`, `F:/Documents/systems_orchestration_manager/lives/ruan/remove-declared-tree/probes/T-RUAN-0037/gate`, `F:/Documents/systems_orchestration_manager/lives/ruan/remove-declared-tree/probes/T-RUAN-0037/evidence`, `F:/Documents/civilians`, `F:/Documents/prose-fundamentals`, `F:/ala-cities-target`, `F:/agent_god_build`, `F:/agent_god_build/t37-ruan-scratch` |
| 6. Permitted tools | `read`, `list`, `hash`, `run`, `worktree`, `prove-write`, `ticket`, `commit`, `push`, `envelope`, `lifestream`, `drift`, `script`, `selftest`, `remove-tree`, `remove-declared-tree`, `scope` |
| 7. Source material | `orchestration-devkit/src/main.rs`, `orchestration-devkit/src/act.rs`, `orchestration-devkit/src/tree_remove.rs`, `orchestration-devkit/scope/projects.json`, `F:/Documents/civilians/contracts/development_contract.md` |
| 8. Dependencies | Door binary, release keys, diskfree artifact, cargo, rustc and git. |
| 9. Expected changes | Branch adds `remove-declared-tree`, read-only scope support, tests, ticket and probes. Office gets the scope row, ticket and `docs/checks.md`. |
| 10. Acceptance criteria | The route refuses its cases and the scratch tree removes and reads gone. The wrong-project ticket refuses. |
| 11. Tests and probes | Door tests, selftest `445/445`, record, collision rows and gate pass. |
| 12. Evidence requirements | Source digest, free bytes, collision rows, scope row, removal answers, evidence files and gate copies. |
| 13. External side effects | Branch commits, branch push, office scope row, office ticket and office `docs/checks.md`. |
| 14. Human approvals | Buffy direction of 2026-12-23. |
| 15. Delegation | None |
| 16. Risks | The route trusts declared roots and the ticket naming rule, so wrong declarations still widen reach. |
| 17. Completion and refusal | Finish on the branch with ticket, probes, commit and push. Never use `main`, Codex or Claude Code, or route past a refusal. |

## Eight: breach rows and delivery

The breach rows hold their own commit first.

The route record and gate copies sit in the probe folder.

The top table names each path.
