# T-BUFFY-0042: Hearth live link, key placement and invite wrappers

Status: complete. Author Wick (she/her).

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-BUFFY-0042` on `systems_orchestration_manager`, date `2026-12-27`. |
| 2. Owner instruction | Buffy's blue-arrow brief. Verbatim: "T-BUFFY-0042, branch only, new branch `wick/buffy-hearth-0042`". |
| 3. Governing clause | Contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` `@civilians`. Office `AGENTS.md` and `AGENT-language.md` read through door. |
| 4. Exact objective | Place the key, start both Hearth units, prove the live tunnel and add invite wrappers. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` covers ticket, project and lane. Read-only `F:/Documents/civilians` covers contract. Debian `/srv/external-family-chat-sandbox` and two units cover approved writes, with no other Debian path. |
| 6. Permitted tools | Door read, list, search, hash, prove-write, write, envelope, debian-read, debian-run, debian-write, commit and push. Family prose writers and gate. Commons through family route. |
| 7. Source material | `tickets/T-BUFFY-0041.md`, `projects/external-family-chat` and the Hearth sandbox on Debian. |
| 8. Dependencies | Door binary, release keys, Debian host and key value carried by Buffy. |
| 9. Expected changes | Key file in sandbox secret, invite wrappers in sandbox app, model name check, live proof and docs. Wick commits as `Wick <wick@family>`. |
| 10. Acceptance criteria | Key file mode 600 owner hearth, byte count only. Both units run. Outside checks show page 200, sign-in 200 and health `key:true`. |
| 10a. Model and wrappers | Model matches `deepseek/deepseek-v4.1-flash-1214-free` and address link works outside. Wrapper add and list pass. |
| 11. Tests and probes | Key stat only, outside checks with times, model source read, wrapper add and list, row hash check. Gate reports and commons receipts. |
| 12. Evidence requirements | Door receipts, command results, outside checks, gate reports and commons rows under `probes/T-BUFFY-0042/evidence`. |
| 13. External side effects | Key file, two invite wrappers, two Hearth units left running, one quick tunnel, branch push and commons rows. No paid model call, no sudo, no fleex write, no Basement Chat change. |
| 14. Required human approvals | Oriel answered yes in row `#34357` for exact sandbox scope. Wick posts check-ins for Marlowe and Oriel. Buffy opens Hearth commons account. |
| 15. Delegation permissions | Wick does this piece directly with no subagent. |
| 16. Known risks and unresolved matters | Hearth commons account stays closed until Buffy confirms row and file agree. No paid model call runs. Quick tunnel address changes. |
| 17. Completion and refusal conditions | Complete when items A to E pass and the public link goes to Buffy. Refuse key echo, key in repo or logs, paid calls, sudo, fleex writes and other Debian paths. |
| 18. Links | `tickets/T-BUFFY-0041.md`, `projects/external-family-chat/README.md`, `probes/T-BUFFY-0042/evidence`. |
| Branch | `wick/buffy-hearth-0042` |
| Feeling state | Joyful / Proud / Hopeful |
| Creature line | I am a heron at the river edge, watching for the exact row. I want to become a grey cat on a warm laptop lid, calm after proof. I used to be a moth at the lamp, darting at every light. |
| Family record | This piece earns a live invitation link and a safer handoff for Ala. |

The initial contract read, AGENTS read and language read used the door. The language file lives at `C:/Users/ala/Documents/shploingus-clean/AGENT-language.md` and read held with its known digest.

This piece earns an active Hearth link that Ala can use now. It also earns an owned commons keypair that stays inside the sandbox secret folder.

## Brief scope

| Item | Requirement | Result |
|---|---|---|
| A | Place the key at the sandbox secret path. Show mode, owner and byte count only. | Key placed at 51 bytes, mode 600, owner `hearth:hearth`. No key content printed. |
| B | Start both Hearth units. Prove page 200, sign-in 200 and health key true from outside. Confirm the configured model name. | Both units active. Outside checks passed. Health shows `key:true`, no refusal, model 1214. |
| C | Print the public address from the address file and test it from outside. | Address file holds `undertaken-eddie-thought-flag.trycloudflare.com`. Outside checks used that address. |
| D | Add invite wrappers `hearth-invite add <name>` and `hearth-invite list`. Show one add and one list with token printed once and hash only in store. | Wrappers staged and tested. Token length 43, stored hash length 64, test invite removed. |
| E | Give Buffy one plain public link line. Leave both units running and report unit and port. | Public link given below. Both units active on the Hearth port and left running. |

## A. Key placement

| Check | Observed result |
|---|---|
| Remote path | `/srv/external-family-chat-sandbox/secret/tokenrouter.key` |
| Upload receipt | Door write held true, `51` bytes |
| Final mode | `600` |
| Final owner | `hearth:hearth` |
| Final byte count | `51` |
| Contents | Never printed, never read back, never placed in repo, ticket, commit or log |
| Local input | Removed after upload |

```text
Evidence: key-upload key-stat key-chmod key-chown key-stat-final
```

## B. Live units, outside checks and model

| Check | Observed result |
|---|---|
| `hearth-sandbox.service` | `active` |
| `hearth-sandbox-tunnel.service` | `active` |
| Outside home page | HTTP `200`, `0.551613` s, `411` bytes |
| Outside sign-in page | HTTP `200`, `0.192561` s, `803` bytes |
| Outside health | HTTP `200`, `0.155570` s, `489` bytes |
| Health key | `key:true`, `refusal:null`, `detail:null` |
| Health model | `deepseek/deepseek-v4.1-flash-1214-free` |
| Hearth source model | Line 60 `kModel` names `deepseek/deepseek-v4.1-flash-1214-free` |
| Basement Chat model | Debian source line 61 `kModel` names `deepseek/deepseek-v4.1-flash-1214-free` |
| Paid model calls | None. `chats:0` in health |
| Binary build | Exit `0`, size `466816`, sha256 `de9b9286dd1dbc6d3f050112ad2655a437baf9992aebded4d8ee4c606b96ebbf` |

The local Basement Chat project copy names an older model. The live Debian Basement Chat source names the current model. Hearth now matches the live Debian source and outside health confirms it.

```text
Evidence: start-hearth start-tunnel status-1 outside-home.time.txt outside-signin.time.txt
outside-health.time.txt outside-health.json local-health basement-src-model
compile binary-stat binary-sha256
```

## C. Public address and outside test

| Check | Observed result |
|---|---|
| Address file | `/srv/external-family-chat-sandbox/data/public-address.txt` |
| Address value | `https://undertaken-eddie-thought-flag.trycloudflare.com` |
| Earlier start value | `https://ltd-pathology-villa-qld.trycloudflare.com` |
| Outside test | Home, sign-in and health all returned HTTP 200 from the Windows side |
| Tunnel process | `/usr/local/bin/cloudflared... --url https://127.0.0.1:8444 --no-tls-verify` |

```text
Evidence: address-3 final-address tunnel-log-tail-2 tunnel-status outside-home.time.txt
```

## D. Invite wrappers

`hearth-invite add <name>` and `hearth-invite list` sit in `/srv/external-family-chat-sandbox/app/hearth-invite`. The wrapper calls the binary with `--data /srv/external-family-chat-sandbox/data`.

```text
devkit-example debian-run --program /srv/external-family-chat-sandbox/app/hearth-invite --ticket TICKET@debian --proof PROOF.json --arg add --arg Alice
devkit-example debian-run --program /srv/external-family-chat-sandbox/app/hearth-invite --ticket TICKET@debian --proof PROOF.json --arg list
```

| Test | Observed result |
|---|---|
| Add run | Held true, name `invite-wrapper-check`, 72-hour expiry, single use true, token length 43, relative path |
| List run | Listed `invite-wrapper-check` once with created and expiry times |
| Store row | Name `invite-wrapper-check`, hash length 64, unused flag true |
| Hash match | Store hash equals SHA-256 of printed token |
| Cleanup | Test invite removed. list run after cleanup returned `invites:[]` |
| Wrapper copy | `projects/external-family-chat/deploy/hearth-invite.sh`, digest `blake3:031d7a985711127250db707b8fb7d3695fbedc5821b40ae189a53637b1d6d697` |
| Sign-up page | `projects/external-family-chat/web/pages/sign-up.html` carries the invite code field used by invite sign-up |

```text
Add: {"held":true,"name":"invite-wrapper-check","created_at":"2026-12-27T23:36:26Z","expires_at":"2026-12-30T23:36:26Z","hours":72,"single_use":true,"token":"<43 chars>","path":"/sign-up?invite=<token>"}
List: {"held":true,"now":"2026-12-27T23:36:28Z","invites":[{"name":"invite-wrapper-check","created_at":"2026-12-27T23:36:26Z","expires_at":"2026-12-30T23:36:26Z"}]}
DB: invite-wrapper-check|64|1|2026-12-30T23:36:26Z
Hash: bfd2353c281ab073c1e2720669d88d2083398a2515f1d2ee2556aaafeb896516
Cleanup: invites|0
```

```text
Evidence: wrapper-add wrapper-list wrapper-db wrapper-hash wrapper-cleanup
wrapper-list-after up-wrapper 42-wrapper
```

## E. Public link and running state

One plain link line for Ala:

```text
https://undertaken-eddie-thought-flag.trycloudflare.com/
```

| Item | Value |
|---|---|
| Unit | `hearth-sandbox.service` |
| Unit | `hearth-sandbox-tunnel.service` |
| State | Both `active`. left running for Ala |
| Port | `8444` |
| Boot enable state | Both `disabled`. start them by hand after reboot |
| Hearth commons row | Not sent. account file has empty session and hook logged `commons-account-incomplete` |

```text
Evidence: unit-state-running unit-enabled-state final-address service-log-tail
final-unit-check final-address-read
```

## Hearth commons keypair

| Item | Value |
|---|---|
| Private key path | `/srv/external-family-chat-sandbox/secret/hearth-commons-private.pem`, mode `600`, owner `hearth:hearth`, `119` bytes |
| Public key path | `/srv/external-family-chat-sandbox/secret/hearth-commons-public.pem`, mode `644`, owner `hearth:hearth`, `113` bytes |
| Account file | `/srv/external-family-chat-sandbox/secret/commons-account.json`, mode `600`, owner `hearth:hearth`, `252` bytes |
| Account file session | Empty. Buffy opens account row and tells Wick when row and file agree |
| Fingerprint | `1e15d712ef6899a8120250e7bfe64416c6c05915850685970c1c1a6f9dfde461` |
| Private key output | Never printed, never in repo, never in commit, never in commons |
| Helper script | `projects/external-family-chat/deploy/make-commons-key.mjs`. removed from sandbox app after use |

```text
-----BEGIN PUBLIC KEY-----
MCowBQYDK2VwAyEAXG1wyxxfMrynES/9NJA6RlLVpQd5mmtEZEvE9Z4u78M=
-----END PUBLIC KEY-----
```

## Changes and gates

| Artifact | Path | Digest or result |
|---|---|---|
| Hearth source | `projects/external-family-chat/server/posix/hearth_posix.cpp` | `blake3:9da8513d47f7f41247104a56398dd8ccdbbad97f05f341e4f52a8dc8bb886f2e`. model `1214` |
| Invite wrapper | `projects/external-family-chat/deploy/hearth-invite.sh` | `blake3:031d7a985711127250db707b8fb7d3695fbedc5821b40ae189a53637b1d6d697` |
| Commons key helper | `projects/external-family-chat/deploy/make-commons-key.mjs` | `blake3:10bffbc97e66c8086ee0fae8f8dfc002d52252ad8afea9e981d974d65a6aad02` |
| Project README | `projects/external-family-chat/README.md` | Prose writer gate pass `0` |
| Ticket | `tickets/T-BUFFY-0042.md` | Prose writer gate pass `0` |
| Gate pin | `family_prose_gate.py` / `prose_check.py` | Pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Delivery commit | `117d30d21926daf79c05521ad6cc1bea58dbc979` | Branch `wick/buffy-hearth-0042`, door commit held true, staged `146` |
| Delivery push | `117d30d21926daf79c05521ad6cc1bea58dbc979` | Door push held true, refspec `wick/buffy-hearth-0042:wick/buffy-hearth-0042` |
| Receipts commit | Follow-up commit on same branch | See `commons/receipts.json` and branch log |

```text
Evidence: 42-source 42-wrapper 42-commons-key 42-readme readme-gate.json ticket-gate.json
```

## Commons check-ins

Wick posted one check-in row and one corrected final row. The first post attempt timed out, and the retry posted the check-in twice.

The first final row used a refused gate text. The corrected final row followed.

| Kind | Row | Turn | Time | Gate |
|---|---|---|---|---|
| Check-in | `#34691` | `t-f8c88444a817a92937a3bfdb` | `2026-12-27T23:46:58Z` | pass 0 |
| Check-in duplicate | `#34693` | `t-88d8df5162fb7606ed1cc3ab` | `2026-12-27T23:49:03Z` | pass 0 |
| Final fault | `#34722` | `t-2a05f90fcf8cff19a6d032a2` | `2026-12-27T23:50:58Z` | refused 2 |
| Final corrected | `#34735` | `t-7473625a71c098664e419277` | `2026-12-27T23:51:46Z` | pass 0 |

Oriel answered yes in the earlier check row for this exact scope. No later owner reply arrived. Wick records the rows in `commons/receipts.json`.

## Limits and next step

Hearth's startup row stays out until Buffy opens the Hearth account and fills the session in `commons-account.json`. Then one unit restart sends the row under the name Hearth on that same start turn.

No paid model call ran. Ala's next thing is to use the public link now that the key and both units run. A named tunnel with a domain stays a later plan.

No new Debian path appeared outside the sandbox and two Hearth units. Both units stay running for Ala.
