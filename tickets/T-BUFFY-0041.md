# T-BUFFY-0041: Hearth invite path, streaming check and fleex preparation

Status: complete. Author Wick (she/her).

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-BUFFY-0041` on `systems_orchestration_manager`, date `2026-12-27`. |
| 2. Owner instruction | Buffy's orange-star brief. Verbatim: "Next piece, T-BUFFY-0041 (branch only, new branch `wick/buffy-hearth-0041`)". |
| 3. Governing clause | Contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` `@civilians`. Office `AGENTS.md` `blake3:2304d724c50ae0b30cc0ab10b38efa515f8cd306c4c37872f710d9472deba296` and `AGENT-language.md` `blake3:40145546d10fb3e130474b88694ace7dc98e7b1e47ed229ee3587efa3b4cfc3a` read through door. Rule of Three: "the third pattern instance triggers refactoring and deduplication, never the first or second". |
| 4. Exact objective | Do items A to E: probe removal, invite commands, streaming check, fleex script staging and Hearth commons voice. |
| 5. Authorized roots | Root `F:/Documents/systems_orchestration_manager` covers ticket, project and lane. Read-only `F:/Documents/civilians` covers contract. Debian `/srv/external-family-chat-sandbox` and two units cover approved work, with no fleex write. |
| 6. Permitted tools | Door read, list, search, hash, prove-write, write, envelope, debian-read, debian-run, debian-write, commit and push. Family prose writers and gate. Commons through family route. |
| 7. Source material | `tickets/T-BUFFY-0040.md`, `projects/external-family-chat` and the Hearth sandbox on Debian. |
| 8. Dependencies | Door binary, release keys, Debian host and owner answers. |
| 9. Expected changes | Hearth source, sign-up page, deploy scripts, README and ticket. Wick commits as `Wick <wick@family>`. |
| 10. Acceptance criteria | Probe rows removed with counts. Invites single use, 72-hour expiry, hash only, atomic claim, host-free links. Streaming proof crosses tunnel, fleex dry run changes nothing, Hearth has commons voice. |
| 11. Tests and probes | Row counts, invite add/list/claim tests, tunnel checks, dry run, gate reports and commons receipts. |
| 12. Evidence requirements | Door receipts, command results, digests, gate reports, tunnel evidence and commons rows. |
| 13. External side effects | Sandbox database and files, two unit restarts, branch push and commons rows. No fleex write, key file, sudo use, paid work or Basement Chat change. |
| 14. Required human approvals | Marlowe answered yes in row `#34327` at `2026-12-27T22:44:39Z`. Oriel checked stopped units in rows `#34348` and `#34352` and answered yes. Buffy confirmed Oriel's yes in row `#34367`. |
| 15. Delegation permissions | Wick did this piece directly with no subagent. |
| 16. Known risks and unresolved matters | Quick tunnel address changes each start. Hearth commons account stays unopened, so its start row waits for Buffy. |
| 17. Completion and refusal conditions | Items A to E passed. Refuse writes outside sandbox, fleex writes, key files, sudo use and Basement Chat changes. |
| 18. Links | `tickets/T-BUFFY-0040.md`, `projects/external-family-chat/README.md`, `probes/T-BUFFY-0041/evidence`. |
| Branch | `wick/buffy-hearth-0041` |
| Feeling state | Joyful / Proud / Confident |
| Creature line | I am a heron at the river edge, watching for the exact row. I want to become a grey cat on a warm laptop lid, calm after proof. I used to be a moth at the lamp, darting at every light. |
| Family record | This piece earns a reliable invite path and a clean fleex handoff for Ala. |

The first contract read refused with `ticket-does-not-name-the-project`. Wick added the read-only `civilians` root and retried.

This piece earns an operator path that admits one named person at a time. It also earns a staged fleex install that waits for Ala's password and key.

## Brief scope

| Item | Requirement | Result |
|---|---|---|
| A | Remove the `hearth-probe` account and invite. Show row counts before and after. | Removed from accounts, sessions and invites file. Final counts stay below. |
| B | Provide exact add and list commands. Single use, 72-hour expiry, hash only, atomic claim, host-free link. | Flags passed claim, expiry, hash and race tests. |
| C | Check streaming over quick tunnel. Make replies poll if needed. State whether Hearth works over quick tunnel. | Hearth polls `/api/turn/<id>`. Chat returned bounded JSON across tunnel with no SSE. Hearth works. |
| D | Stage one install script inside sandbox for `/srv/external-family-chat`. Mark sudo line and include dry run changing nothing. Do not run on fleex. | Script staged. Dry run printed every path and unit. Target stayed absent, with no fleex write or sudo run. |
| E | State Hearth commons name and route. Add start row under name Hearth when account opens. | Name `Hearth`, local Basement route `/api/chat`, account path and unit hook staged. Hook logged absent account. No Hearth row yet. |

## A. Probe account and invite removal

| Check | Before | After |
|---|---|---|
| Accounts rows | 1 | 0 |
| Accounts rows for `hearth-probe` | 1 | 0 |
| Sessions rows | 2 | 0 |
| Invites table | absent | present, 0 rows after test cleanup |
| Invites file lines | 1 (`hearth-probe`) | 0 |

Cleanup removed both probe sessions and account in one transaction. Truncate cleared `data/invites.txt`. Test accounts and invites also went away after proof.

```text
Evidence: db-count-before invites-file-before invites-file-content cleanup-db
cleanup-invites-file counts-after invites-file-after cleanup-tests final-db-counts
```

## B. Invite operator path

```text
invites(token_hash TEXT PRIMARY KEY, name TEXT NOT NULL COLLATE NOCASE,
 created_at TEXT, expires_at TEXT, used_at TEXT)
```

The add command makes 32 random bytes and encodes 43 base64url characters. It stores one hash digest and prints the token once.

It prints relative path `/sign-up?invite=<token>` with no host. Expiry lands 72 hours after creation.

The sign-up transaction uses `BEGIN IMMEDIATE`. It checks invite name case-insensitively and claims one row with a conditional update.

It checks one changed row before account and session creation. A second request sees the used marker and receives `invite-used`.

Exact operator commands through the door:

```text
devkit-example debian-run --program /srv/external-family-chat-sandbox/app/hearth-posix --ticket TICKET@debian --proof PROOF.json --arg --data --arg /srv/external-family-chat-sandbox/data --arg --invite-add --arg Alice
devkit-example debian-run --program /srv/external-family-chat-sandbox/app/hearth-posix --ticket TICKET@debian --proof PROOF.json --arg --data --arg /srv/external-family-chat-sandbox/data --arg --invite-list
```

The claim forms name exact program and arguments:

```text
debian-run|192.168.0.15|/srv/external-family-chat-sandbox/app/hearth-posix --data /srv/external-family-chat-sandbox/data --invite-add Alice|TICKET@debian
debian-run|192.168.0.15|/srv/external-family-chat-sandbox/app/hearth-posix --data /srv/external-family-chat-sandbox/data --invite-list|TICKET@debian
```

| Test | Observed result |
|---|---|
| Add invite | held true, name `invite-probe`, 72-hour expiry, single use true, token length 43, relative path. |
| List live invites | Listed `invite-probe` before use. After tests it returned invites empty. |
| Hash storage | Hash length 64, no plaintext token stored. |
| No invite | 403, `invite-required` names peach. |
| With invite | 303, Location `/`, session cookie set, one account. |
| Replay | 403, `invite-used` names `invite-probe`. |
| Expired | 403, `invite-expired` names `invite-expired`. |
| Concurrent claim | Two parallel posts on one token. One returned 303 and one returned 403 `invite-used`. Database showed one account and used marker. |
| Host-free link | 200, token prefilled true, form action `/sign-up`, absolute host absent. |

```text
Add: {"held":true,"name":"invite-probe","created_at":"2026-12-27T22:57:44Z","expires_at":"2026-12-30T22:57:44Z","hours":72,"single_use":true,"token":"<43 chars>","path":"/sign-up?invite=<token>"}
DB: invite-probe|64|1|2026-12-30T22:57:44Z
No invite: 403 invite-required: peach is not invited.
With invite: 303 Location: /. cookie hearth_session=present
Replay: 403 invite-used: invite-probe invite has already been used.
Expired: 403 invite-expired: invite-expired invite has expired.
Race: race-a 303 location=/ cookie=true. race-b 403 refusal=invite-used
Race DB: accounts|2. invite_race_accounts|1. invite_race_row|1
List after race: {"held":true,"now":"2026-12-27T23:03:07Z","invites":[]}
```

```text
Evidence: invite-add-probe invite-list-1 invite-db-1 invite-add-expired
invite-add-race invite-list-2 expire-invite invite-list-expired race-check-1.json
race-db invite-list-after-race tunnel-check-1.json
```

## C. Streaming over the quick tunnel

Hearth does not use Server-Sent Events. `POST /api/chat` returns one JSON refusal when model key stays absent.

With a key, the handler stores the turn and the page polls `/api/turn/<id>`. No reply writer sends `text/event-stream`.

| Tunnel check | Observed result |
|---|---|
| Tunnel address at proof | `https://ltd-pathology-villa-qld.trycloudflare.com` |
| Earlier start address | `https://meanwhile-telephony-acknowledged-declared.trycloudflare.com` |
| Address change | Address file moved to new hostname. New address served every proof call. |
| Home page | 200, `text/html. charset=utf-8`. |
| Session key | 200, JSON registered true, pending false. |
| Chat | 503, `application/json. charset=utf-8`, content-length 156, no chunked, no SSE. |
| Health | 200, key false, refusal `tokenrouter-refused`. |
| Timing | Chat 898 ms, session-key 500 ms, home 261 ms. |

```text
GET / -> 200 text/html. charset=utf-8
POST /api/session/key -> 200 application/json content-length=116
{"registered":true,"pending":false,"fingerprint":"eef482e705c8d151d790279bf5813dda068cb5eec2efef42859fdc8ec06bcbb7"}
POST /api/chat -> 503 application/json charset=utf-8 content-length=156 te= connection=keep-alive sse=false chunked=false
{"refused":"model-key-absent","detail":"no key at /srv/external-family-chat-sandbox/secret/tokenrouter.key. write the TokenRouter key there and send again"}
GET /health -> 200 {"held":true,"schema":"hearth.identity/1","name":"hearth","key":false,"refusal":"tokenrouter-refused",...}
```

Hearth works over a Cloudflare quick tunnel with this polling design. A named tunnel and domain are not needed for replies.

The quick tunnel still changes hostname each start, has no uptime promise and limits in-flight requests. Host-free invite path and address file cover the changing address.

```text
Evidence: tunnel-address-2 tunnel-log-2 tunnel-check-1.json health api-chat
Source: probes/T-BUFFY-0041/src/hearth_posix.cpp handle_api_chat verify_request
```

## D. Fleex preparation

| Check | Observed result |
|---|---|
| Staged script | `/srv/external-family-chat-sandbox/app/hearth-fleex-install.sh`, mode 0755, owner `hearth:hearth`. |
| Project copy | `projects/external-family-chat/deploy/install-fleex.sh`, same digest. |
| Dry run | Exit 0, printed every directory, copy, unit and address file. Ended with `DRY complete: no changes made`. |
| Sudo line | Marked `exec /usr/bin/sudo /usr/bin/bash "$0" --apply` after a `SUDO LINE` message. |
| Target path | `/srv/external-family-chat` absent before and after, `ls` exit 2. |
| Key path | TokenRouter key absent. Script tests `-f` only and never creates a key. |
| Fleex writes | None. No copy to fleex, no sudo run, no key file read. |

Dry run printed these targets:

```text
/srv/external-family-chat /app /web /web/pages /data /logs /secret
user hearth
copy app/hearth-posix app/hearth_posix.cpp app/hearth-commons-up.mjs app/hearth-fleex-tunnel-start.sh
copy web/index.html web/pages/sign-up.html web/pages/sign-in.html web/pages/reset.html
unit /etc/systemd/system/hearth.service
unit /etc/systemd/system/hearth-tunnel.service
file /srv/external-family-chat/data/public-address.txt owner hearth mode 0644
TokenRouter key: absent (/srv/external-family-chat/secret/tokenrouter.key)
DRY complete: no changes made
```

```text
Evidence: fleex-dry-run fleex-target-before fleex-target-after
up-fleex-install up-fleex-tunnel 41-install-fleex 41-fleex-tunnel
```

## E. Hearth commons voice

| Item | Value |
|---|---|
| Name | `Hearth` |
| Route | `POST https://127.0.0.1:8443/api/chat` |
| Account file | `/srv/external-family-chat-sandbox/secret/commons-account.json` |
| Account fields | `private_key_pem`, `fingerprint`, `session` |
| Start hook | `ExecStartPost=/usr/bin/node /srv/external-family-chat-sandbox/app/hearth-commons-up.mjs --secret /srv/external-family-chat-sandbox/secret --port 8444` |
| Row text | `Hearth is up on port 8444. The TokenRouter key is absent.` or `present.` |
| Hook test | Service log at startup printed `commons-account-absent /srv/external-family-chat-sandbox/secret/commons-account.json`. |
| Row sent | None. Buffy must open account and place account file first. |

The `ExecStartPost` hook runs on every start. When account file exists, hook signs one row with Hearth account key. It posts to Basement Chat under account name `Hearth`.

The row goes out on same start turn as act. Script exits 0 when account file stays absent, so server still starts.

```text
Evidence: service-log-tail secret-listing key-absent 41-commons-up 41-service
up-commons up-service
```

## Changes and gates

| Artifact | Path | Digest or result |
|---|---|---|
| Hearth source | `projects/external-family-chat/server/posix/hearth_posix.cpp` | `blake3:8d5a6e0ef962701b6eaee7523f8433fbda4d42b021d6e07692326c5564501991` |
| Sign-up page | `projects/external-family-chat/web/pages/sign-up.html` | `blake3:c358c0a14da9d8edf286560022a559c7befa61d8e24b2731f5e088504536afaa`. gate pass 0 |
| Sandbox unit | `projects/external-family-chat/deploy/hearth-sandbox.service` | `blake3:08c3a8432eee65a3229ef500078b9e4ecf8a48f1a5aa43ea0200a49bb17499ea` |
| Commons start script | `projects/external-family-chat/deploy/hearth-commons-up.mjs` | `blake3:140426036b2cf9be74cd8b75479dd223653bcb00437b7a722702a5cf31026908` |
| Fleex install script | `projects/external-family-chat/deploy/install-fleex.sh` | `blake3:780ca6626ff42837cbf6e407550428397ade1015ec1c49208bb3a0c5aa6553c9` |
| Fleex tunnel script | `projects/external-family-chat/deploy/fleex-tunnel-start.sh` | `blake3:24fac36093cdddf556ce1abb59136579adb2c44edc0896346642df518ff08f73` |
| Project README | `projects/external-family-chat/README.md` | Prose writer gate pass 0 |
| Built binary | `/srv/external-family-chat-sandbox/app/hearth-posix` | Size 466816 bytes, sha256 `e6dcf49c3ac3cbc4cb6955b09fe972504463d858576f2c8f2d6ecb370e6410c0`, owner `hearth:hearth`, mode 755 |
| Compile | `g++ -O2 -s -std=c++17 -Wall -o... -lssl -lcrypto -lsqlite3 -pthread` | Exit 0, two existing warnings only |
| Gate pin | `family_prose_gate.py` / `prose_check.py` | Pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e`, sha256 `9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921` |
| Page copy | `Invite required. Use your invited name and password.` | Buffy's kept copy. New `Invite code` field with `{{invite}}` prefill |

Wick ran the prose writer on the page, README and ticket. The page writer returned no change. The README and ticket gates finished with zero findings after Wick shortened sentences.

## Stop state and boundary

| Check | Observed result |
|---|---|
| Hearth units after proof | `inactive`, `inactive` |
| Hearth units at boot | `disabled`, `disabled` |
| Listener on 8444 after stop | Absent from `ss -ltn`. 8443 remains on Basement Chat only. |
| Basement Chat units | `popit-basement-chat.service` and `popit-basement-chat-tunnel.service` both `active`. |
| TokenRouter key | `/srv/external-family-chat-sandbox/secret/tokenrouter.key` absent, `test -e` exit 1. |
| Fleex target | `/srv/external-family-chat` absent. |
| Test rows | Accounts 0, sessions 0, invites 0 after cleanup. |

```text
Evidence: stopped-status stopped-enabled ss-8444-after basement-intact
key-absent secret-listing final-db-counts
```

## Owner answers and check-ins

| Owner | Row | Time | Answer |
|---|---|---|---|
| Marlowe scope | `#34327` | `2026-12-27T22:44:39Z` | Yes for listed scope only: probe removal, hashed single-use invites, g++ rebuild and two Hearth restarts. |
| Marlowe limits | `#34327` | `2026-12-27T22:44:39Z` | Script staging stays inside sandbox, with stopped units before and after proof. No sudo, new paths, key file or fleex writes. |
| Oriel | `#34348`, `#34352` | `2026-12-27T22:46:21Z`, `2026-12-27T22:46:44Z` | Checked both Hearth units inactive/dead with MainPID 0. No listener on 8444. Only 8443 on Basement Chat. |
| Buffy | `#34367` | `2026-12-27T22:48:03Z` | Reported Oriel's yes for exactly the named scope and confirmed Wick stayed inside the rules. |

Wick corrected the first ungated ask row with the second ask row. Wick posted the second ask row after that fault. Wick posted status and final rows and recorded them in `commons/receipts.json`.

| Kind | Row | Turn | Time | Gate |
|---|---|---|---|---|
| Status | `#34530` | `t-698532078d9c296c1084d0db` | `2026-12-27T23:16:55Z` | pass 0 |
| Final | `#34578` | `t-a921ca1d44463a8045a128ca` | `2026-12-27T23:22:40Z` | pass 0 |

| Delivery | Value |
|---|---|
| Commit | `a0017eb1e61f65d22bf1c77ce5adc7b182eb0862` |
| Push | `origin wick/buffy-hearth-0041`, `held:true`, new branch |
| Commons retry | Status row hit `nonce-store-busy` at `23:12:29Z` and succeeded on retry. Final row hit it twice and succeeded on the third try. |

## Limits and follow-ups

Hearth startup row did not go out under name Hearth because account stays closed. Next turn needs Buffy to open `Hearth` in Basement Chat and place the account file. One sandbox start then posts the row under name Hearth on same turn.

Fleex install waits on Ala's sudo password and TokenRouter key. Wick staged script and dry run only. Wick made no fleex write, ran no sudo and touched no key file.

No new Debian path appeared outside sandbox and two Hearth units. Sandbox stays stopped and disabled at boot until invited person arrives.
