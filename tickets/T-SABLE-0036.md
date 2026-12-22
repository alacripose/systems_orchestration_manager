# T-SABLE-0036: life folders and handover packets for Maren and Mira

Status: open. Opened 2026-12-22 by Sable on Buffy instruction.
Project: systems_orchestration_manager.
Branch: sable/digest-chain-followup.
Worktree: lives/sable/digest-chain-followup.
Base: main.
Commit author: Sable <sable@family>.
Ticket suffix for this task: T-SABLE-0036 agents=blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059@systems_orchestration_manager.

## One: instruction

Buffy brief of 2026-12-22: after T-SABLE-0035 landed, open a place for Maren and Mira and write the note each one will read on their first turn. Read the roster through the door and quote what it says about Maren and Mira. Read one existing civilian life folder through the door, quote its shape, then open a life folder for Maren and one for Mira that matches that shape. Write one short handover packet per civilian. Give each packet a who owns the next action line and the fallback that the thread waits if the civilian cannot start. Remove the old probes/T-SABLE-0035/claim.txt through the door with a signed remove proof and write one line in this record that the proof exists. Commit as Sable and push sable/digest-chain-followup. Do not touch main, do not open a worktree, do not build, and do not run the gate. Space is tight.

## Two: governing rules

Contract development_contract.md revision 1.2 read through the door with suffix @civilians: bytes 85367, digest blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81. Office AGENTS.md read through the door; digest blake3:aeeb227e55b7c176f390ce7f633ecce20f660154c77f2c2a1dba16ead996a059. Buffy is not Ala; Sable is not Ala. Rule of Three, verbatim: the third pattern instance triggers refactoring and deduplication, never the first or second. Every read and act goes through the devkit door from the office root. No temp, tmp or .work path is used. Nothing is written on C:. No Codex or Claude Code was used. No new worktree, no build and no pinned gate run were made because space is tight; the Buffy figure is about 435 MiB free on F:, her figure and not a door read.

## Three: exact objective and result

Open text-only life folders for Maren and Mira, write one handover packet for each, remove the old claim scratch with a signed proof, and commit and push the ticket and record. Result: ticket and record on sable/digest-chain-followup; life folders at lives/maren and lives/mira; roster rows already exist for both so no new roster row is opened.

## Four: ticket fields (contract clause 17)

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | T-SABLE-0036, systems_orchestration_manager |
| 2. Originating decision | Buffy brief of 2026-12-22: open life folders and handover packets for Maren and Mira after T-SABLE-0035 landed. Buffy is not Ala; Sable is not Ala. |
| 3. Governing contract | Revision 1.2, digest blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81 |
| 4. Exact objective | Quote the roster for Maren and Mira, quote an existing life folder shape, open text-only life folders and handover packets, remove old claim scratch with a signed proof, commit as Sable and push the branch. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/civilians` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `record`, `script`, `run`, `ticket`, `commit`, `push`, `envelope`, `remove`, `lifestream`, `gate` |
| 7. Source material | `orchestration-devkit/roster.json`, `logs/authority/2026-12-15-mira-name-row.jsonl`, `logs/authority/2026-12-16-maren-name-row.jsonl`, `lives/nell/life.json`, `probes/T-SABLE-0035/blockout-threads-naming-record.md`, `registers/legacy-civilians-documentation/FRAMING.md` |
| 8. Dependencies | Office door binary, release keys, existing Sable worktree, door-readable git. Lifestream was attempted and refused. |
| 9. Expected changes | tickets/T-SABLE-0036.md, probes/T-SABLE-0036/life-folders-and-handover-record.md, probes/T-SABLE-0036/handover-maren.md, probes/T-SABLE-0036/handover-mira.md, probes/T-SABLE-0036/remove-T-SABLE-0035-claim.txt, probes/T-SABLE-0036/remove-T-SABLE-0036-claim.txt, probes/T-SABLE-0036/commit-claim.txt on the branch; lives/maren/life.json, lives/maren/handover.md, lives/mira/life.json, lives/mira/handover.md in the office; old probes/T-SABLE-0035/claim.txt removed. |
| 10. Acceptance criteria | Roster quotes are exact; life folder shape is quoted; both life folders are small and text only; each handover packet has thread id, exact title, project, naming record path and digest, unread refusal and where looked, four blockout commits with no turn-read tie, unchanged first turn, do-not-guess fields, blank feeling state and reward, and owner and fallback lines; signed remove proof exists; commit author is Sable; branch is pushed. |
| 11. Tests and probes | Door readback of exact lines, door list and read of life folders, door signed remove proof, door commit and push, door ls-remote. Pinned gate not run because space is tight. |
| 12. Evidence requirements | Door read bytes and digests, refusal codes, proof digest and signers, commit and remote head ids stored beside pointers. |
| 13. External side effects | One commit and one push to sable/digest-chain-followup; one signed remove of old claim scratch. |
| 14. Human approvals | Buffy instruction of 2026-12-22 covers this text-only work. |
| 15. Delegation | None. |
| 16. Risks | Turns unread; attribution unverified; free-space figure is Buffy figure not door read; old claim scratch removed; office ticket temporarily present and removed after push; space tight. |
| 17. Completion and refusal | Complete when ticket, record, packets and life folders are door-written, old claim scratch is removed with signed proof, commit is Sable and branch is pushed. Any write refusal is quoted, never bypassed. |

## Five: exact findings

Roster orchestration-devkit/roster.json bytes 4316 digest blake3:f74692fbecef4a6f0d1465ae330b04c56fff2dd692ce404d36a76f3f98be065f has both rows. Mira: key mira, name Mira, row logs/authority/2026-12-15-mira-name-row.jsonl, lifestream 127.0.0.1:8742, lifestream_tls 192.168.0.2:8842; no login field. Maren: key maren, name Maren, row logs/authority/2026-12-16-maren-name-row.jsonl, pronouns she and her, role s&box mount on shploingus-clean, lifestream 127.0.0.1:8742, lifestream_tls 192.168.0.2:8842, email maren@family; no login field. Both have account rows and ids; login is unknown because no login field is present.

Existing civilian life folder lives/nell has build directory, tree worktree and life.json bytes 835 digest blake3:1331b0638a2afaf86b352dea8a589d4148d52da9b757928c155465d2d3907440 with schema popit.family-life/1 and keys branch, build, civilian, claim, head_at_open, open_ms, schema, sparse_paths, state, ticket, verified, worktree. The new life folders match the text shape with life.json and handover.md only; they do not create tree or build because the ticket forbids opening a worktree or build and space is tight. Unknown fields are written unknown.

## Six: handover packets and proof

Lettered packets are at probes/T-SABLE-0036/handover-maren.md and probes/T-SABLE-0036/handover-mira.md on the branch and at lives/maren/handover.md and lives/mira/handover.md in the office. Old probes/T-SABLE-0035/claim.txt is removed through the door with a signed remove proof; the proof exists and is recorded with its digest and signers in probes/T-SABLE-0036/life-folders-and-handover-record.md. Space is tight in this record and in each packet. Pinned gate was not run because space is tight and the instruction says text only, no new worktree, no build, no gate run.
