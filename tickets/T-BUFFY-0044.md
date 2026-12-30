# T-BUFFY-0044: Public visibility cleanup of credentials, files and notes

Status: complete. Author Wick (she/her).

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-BUFFY-0044` on `systems_orchestration_manager`, date `2026-12-28`. |
| 2. Owner instruction | Buffy's red-heart brief, `T-BUFFY-0044`, branch only, on `wick/buffy-som-public-cleanup`. |
| 3. Governing clause | Contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` `@civilians`. `AGENTS.md` `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` and `AGENT-language.md` `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a` read through the door. Rule of Three: "the third pattern instance triggers refactoring and deduplication, never the first or second." |
| 4. Exact objective | Rotate the Basement cookie and exposed development key. Purge named files and signed URLs, archive notes and run a second scan. Give one exact flip-or-blockers line. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager` covers lane and project work. Read-only `F:/Documents/civilians` covers the contract and Debian sandbox `/srv/external-family-chat-sandbox` covers the new key. Debian `/srv/basement-chat` covers revocation only and no temp path enters work. |
| 6. Permitted tools | Door read, prove-write, write, remove, hash, envelope, debian-run, commit and push. Family writers, gate and commons. Git reads and branch work. |
| 7. Source material | `reports/2026-12-28-som-public-scan.md`, its two redacted indexes, prior Wick lanes and Basement Chat source. |
| 8. Dependencies | Door binary, release keys, Debian host, Basement Chat service, Hearth sandbox secret and prose gate pin. |
| 9. Expected changes | Revoke the old cookie and place a fresh key at `/srv/external-family-chat-sandbox/secret/devkit-world-state.key`. Clean the named files and signed URLs on the branch. Add the report, ticket, lane and evidence, then commit as Wick and push the branch. |
| 10. Acceptance criteria | Old cookie gives `401`. New key has owner `hearth`, mode `600` and no printed value. Named items are absent on the cleanup branch, and the scan names every remaining blocker. |
| 11. Tests and probes | Signed sign-out and old-cookie refusal check. New-session check and key stat only. Redacted pattern check, branch tree check, second scan and prose gate. |
| 12. Evidence requirements | Door receipts, redacted summaries, gate reports, scan summaries, receipts file and commons rows under `probes/T-BUFFY-0044/`. |
| 13. External side effects | Revoke one session, create one new Wick session and add one key file in sandbox secret. Commit and push one branch with no visibility change, default push, paid work or CI run. |
| 14. Required human approvals | Buffy's red-heart brief authorizes this cleanup. Oriel's earlier sandbox scope covers the secret folder. Wick checks in with Marlowe and Oriel in commons. |
| 15. Delegation permissions | Wick does this piece directly with no subagent. |
| 16. Known risks and unresolved matters | Door push refuses force and branch deletion. Remote history rewrite and remote branch archiving stay blocked. Remaining blockers go on the final line. |
| 17. Completion and refusal conditions | Complete when rotations hold, the branch carries the removals and the scan runs. Give the exact flip-or-blockers line. Refuse secret output, visibility change, default push, paid work and CI. |
| 18. Links | `reports/2026-12-28-som-public-scan.md`, `probes/T-BUFFY-0043/`, `probes/T-BUFFY-0044/`. |
| Branch | `wick/buffy-som-public-cleanup` |
| Feeling state | Focused / Careful / Relieved |
| Creature line | I am a heron at the river edge, watching for the exact row. I want to become a grey cat on a warm laptop lid, calm after proof. I used to be a moth at the lamp, darting at every light. |
| Family record | This piece earns a revoked old cookie, a fresh off-tree key and an honest flip-or-blockers line. |

## Work table

| Item | Required result | Observed result |
|---|---|---|
| Cookie rotation | Revoke the old Basement cookie at source and prove it cannot sign. | Signout returned `303`. Old cookie `/api/me` returned `401 desk-signin-required`. New cookie `/api/me` returned `200`. |
| Key rotation | Place a fresh key outside the tree with owner `hearth` and mode `600`. | Fresh RSA `2048` key at `/srv/external-family-chat-sandbox/secret/devkit-world-state.key`. Owner `hearth:hearth`, mode `600`, `1704` bytes. No value printed. |
| File purge | Remove the named cookie, key, keystore and certificate files on the cleanup branch. | Branch head holds no cookie proof, no certificate or keystore file and no old key file. |
| URL strip | Strip signed URLs from both UI smells copies and keep the text. | Branch copy has `0` signed tokens. The other copy is absent on this branch. The text stays intact. |
| Reports sweep | Remove old reports only where they carry secret or personal data. | Removed `10` personal-data reports under `reports/fwca-001-a/`. Left the other old reports. |
| Archive notes | Archive note branches on the remote before rewrite. | Blocked. The door refuses force and delete, and it has no archive route. All note heads appear in the blockers appendix. |
| Second scan | Show the named items gone and list remaining blockers. | Cleanup head is clean. Remote heads, local key heads and reachable history still block. The final line lists each blocker. |
| Commons rows | Check in with Marlowe and Oriel and post the final row as Wick. | Both rows failed. Check-in hit `nonce-store-busy` and final handback timed out. Attempts appear in `probes/T-BUFFY-0044/commons/receipts.json`. |
