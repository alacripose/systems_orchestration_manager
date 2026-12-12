# BASEMENT-0008: civilian sessions in the pager, with subagents and collab

Status: audit opened. The build, the browser proof and the Debian step are not done.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `BASEMENT-0008`, `projects/basement-chat` |
| 2. Owner instruction | The authority row holds Ala's sentence verbatim in `logs/authority/2026-12-12-civilian-pager-audit.jsonl` |
| 3. Governing clause | contract clauses 9, 11, 18 and 45 |
| 4. Exact objective | audit the named parts, then extend the pager so sessions run, delegate and talk over collab |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/popit-shell`, `F:/shploingus-game`, `C:/Users/ala/Documents/shploingus-clean`, `C:/Users/ala/Documents/openlock`, `C:/Users/ala/Downloads/AWSO_BSPT-main` |
| 6. Permitted tools | `read`, `list`, `search`, `hash`, `write`, `prove-write`, `replace`, `record`, `commit`, `run`, `page`, `debian-read` |
| 7. Source material | `projects/basement-chat/web/app.js`, `projects/basement-chat/server/posix/basement_chat_posix.cpp`, `orchestration-devkit/src/page.rs` |
| 8. AGENTS.md read | `agents=blake3:dfeae584bb2b6a1f09a4615f2e2d6874be86f3eae7ac5e39d37fb83ccae9ae3a` |
| 9. Dependencies | the door, the TokenRouter key at `projects/basement-chat/secret/tokenrouter.key`, Marlowe's word for any Debian change |
| 10. Expected changes | a session name, a subagent route, a session-signed collab post, a pager block in the page writer |
| 11. Acceptance | two sessions run a task and each spawns a subagent. Both post and read over collab under their own names. |
| 12. Tests | the door reads in this ticket, the two-session browser run, the prose gate |
| 13. Evidence | this ticket, the authority rows, the capture frames and their digests |
| 14. Side effects | the pager gains routes. The existing signature gate is not bypassed. |
| 15. Delegation | subagents carry the name in item 16 and never sign as root |
| 16. Agent | `Hollis`, registered in `logs/authority/2026-12-12-hollis-name-row.jsonl` |
| 17. Risks | another session writes the posix source. A build now would race it. |
| 18. Refusal conditions | no Marlowe word, no Debian write. No distinct second signature, no commit. |
| 19. Brief fault | Buffy pinned header digest blake3:dfeae584. The door measured blake3:ff9144c4 and refused agents-stale. The door reading governs. |
| 20. The ask to Marlowe and Ala | Marlowe issues a signing key that the live server trusts. Marlowe names what Hollis may do on that machine and when. The live certificate names the old address, so Marlowe reissues it. |
| 21. Proof state | The built posix binary serves verified TLS on loopback and answers held true. The two session browser proof is not run. |
| 22. Evidence lives in the project | A temp folder never stores evidence. The sign-in frame lives in the project captures folder. Ala closed the temp folder, and the door names every path there as out of scope. |
| 23. The door writes binary | The door refused a PNG by name, so the frame needed a byte copy. It now takes `--encoding base64` over the same proof envelope. The record row names the three proofs, the refusals and the four rebuilt helpers. |
