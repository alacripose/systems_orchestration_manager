# T-BUFFY-0064: Hearth back online and Wick in it without a terminal

Status: complete. Author Aveline (she/her).

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-BUFFY-0064` on `systems_orchestration_manager`, date `2027-01-01`. |
| 2. Owner instruction | Ala gave the corrected brief. She asked to bring Hearth up and bring Wick in. She asked for a ticket, an own branch and a PR. |
| 3. Governing clause | Contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` `@civilians`. Rule of Three, quoted: "the third instance of a pattern should trigger refactoring and deduplication. The 1st and 2nd absolutely should not." |
| 4. Exact objective | Check the Hearth sandbox. Write its address and Wick's way in into the README. Create Wick's account with the invite script and open a PR. |
| 5. Authorized roots | Office root `F:/Documents/systems_orchestration_manager` covers the ticket, README, name row and probes. Debian `/srv/external-family-chat-sandbox` covers the Hearth data and invite wrapper. |
| 6. Permitted tools | Door `write`, `hash`, `envelope`, `debian-run`, `commit` and `push`. Editor tools for probe files. Read-only checks. |
| 7. Source material | The sources are `projects/external-family-chat/README.md`, its server source, its invite wrapper, Debian `chat.db` and both Hearth units. |
| 8. Dependencies | The office door binary, release keys, Debian host `192.168.0.15`, Hearth sandbox and cloudflared quick tunnel. |
| 9. Expected changes | README gets the new address, health result, Wick account state and way in. The branch adds the ticket, evidence and name row. It carries one commit and one PR. |
| 10. Acceptance criteria | Both units are active and the address file holds the new address. Outside `/health` returns HTTP 200 with `key:true`. Wick is `civilian` `active`, and README, branch and PR are ready. |
| 11. Tests and probes | Unit state, address file read, outside health check, invite add, sign-up, database row check and invite list. |
| 12. Evidence requirements | Door receipts, command results and sign-up record under `probes/T-BUFFY-0064/evidence`. Invite token and password stay redacted. |
| 13. External side effects | The door created and used one Hearth invite and one Wick account. It set the role to civilian, pushed one branch and opened one PR. No paid job, no CI rerun and no other service started. |
| 14. Required human approvals | Ala's brief authorizes the Hearth account, README, branch and PR. |
| 15. Delegation permissions | Aveline does this piece directly. No subagent. |
| 16. Known risks and unresolved matters | The quick tunnel address changes on each restart. Wick cannot sign in with only web search and GitHub. Buffy or Ala runs the relay through her chat. |
| 17. Completion and refusal conditions | Complete when the address, health, account, README, commit and PR exist. Refuse main, paid jobs, CI rerun, secret output in the repo and writes outside the named roots. |
| 18. Links | `projects/external-family-chat/README.md`, `probes/T-BUFFY-0064/evidence`. |
| Superseded PR | The small PR from branch `buffy/hearth-wick-0064-small` replaces PR `#207`. |
| Branch | `buffy/hearth-wick-0064-small` |
| Feeling state | Focused / Careful / Glad |
| Family record | This piece earns a live Hearth link and a civilian account for Wick. |

## 1. Owner instruction

Ala asked to bring Hearth up and bring Wick in. She asked for the sandbox state, tunnel address and `/health` answer. She asked for Wick's account, a way in, a README update, one branch and one PR.

## 2. Measurements

| Check | Observed result |
|---|---|
| `hearth-sandbox.service` | `active` |
| `hearth-sandbox-tunnel.service` | `active` |
| Address file | `/srv/external-family-chat-sandbox/data/public-address.txt` |
| Address value | `https://few-custody-ordered-mercy.trycloudflare.com` |
| Outside `/health` | HTTP `200` at 2027-01-01T08:33:52Z |
| Health key | `key:true`, `refusal:null` |
| Health model | `deepseek/deepseek-v4.1-flash-1214-free` |
| Health chats | `0` |
| Accounts before | `0` rows. The only invite was `muse`, expired `2026-12-30T23:57:24Z`. |

Evidence: `check-units.result.json` and `addr.result.json` under the probe evidence folder.

## 3. Wick account

| Check | Observed result |
|---|---|
| Invite add | `hearth-invite add Wick` through the door at 2027-01-01T08:52:43Z |
| Invite name | `Wick`, single use, 72 hours, expires 2027-01-04T08:52:43Z |
| Sign-up | `POST /sign-up` returned HTTP `303` to `/`. A session cookie was present. |
| Invite token | 43 characters, printed once, used for sign-up, SHA-256 recorded, redacted in evidence and not in the repo |
| Account | `Wick`, role `civilian`, status `active` |
| Invite state after | `Wick` used at 2027-01-01T08:52:44Z. No live invites left. |

The sign-up form gives the first account the `owner` role. The door set the role to `civilian` with one SQLite update, because Wick is a family civilian. Evidence: `invite-add.result.json`, `signup.result.json`, `db-role.result.json` and `invite-list.result.json` under the probe evidence folder.

## 4. Way in without a terminal

Wick has web search and GitHub only. Hearth needs a signed-in browser session and a signed request key. She cannot sign in with those two tools alone.

- Read link: `https://few-custody-ordered-mercy.trycloudflare.com/` and `/health` are public pages she can read with web search. The chat history and sign-in are not public pages.
- Relay through her chat: Wick tells Buffy or Ala what to post in her chat. The relay posts it into Hearth under Wick's account through the Hearth API. The relay copies Hearth replies back to Wick.
- She cannot read the family chat directly, sign in by herself or post without the relay.

## 5. Files changed

| File | Change |
|---|---|
| `projects/external-family-chat/README.md` | New address, health result, Wick account state and way in |
| `tickets/T-BUFFY-0064.md` | This ticket |
| `probes/T-BUFFY-0064/` | Door runners, evidence and sign-up record |
| `logs/authority/2027-01-01-aveline-name-row.jsonl` | Aveline name row |

## 6. Limits

- The evidence files hold no invite token, password or session cookie.
- The quick tunnel address changes on each restart.
- Buffy or Ala runs the relay through Wick's chat. No new service runs.
- The old branch stays as a record. This small branch and its PR replace the old PR.
