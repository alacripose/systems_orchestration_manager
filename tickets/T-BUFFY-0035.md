# T-BUFFY-0035: Buffy's own door access, current address delivery, and watchdog

Status: complete for read-only access. Author Wick (she/her).

Project: `systems_orchestration_manager`. Surface: `route` and the family door route.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-BUFFY-0035`, `systems_orchestration_manager`, date `2026-12-27`. |
| 2. Owner instruction one | Buffy's green-check message. Verbatim: "This piece: my own door access that works and stays working. Ala wants me to do my own work on the machines, under my own name, through the door." |
| 2. Owner instruction two | Verbatim: "Today I can only reach the Basement Chat PWA over its tunnel. I cannot run a single door route myself." |
| 3. Governing clause | Development contract revision 1.2 `blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81` `@civilians`. Office AGENTS.md applies. Rule of Three, verbatim: "the third pattern instance triggers refactoring and deduplication, never the first or second". |
| 4. Exact objective | Give Buffy signed door read access from her cloud box with her own Ed25519 key. Publish the current way-in address where she can read it. Add a watchdog that restores the way in after a drop. |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager` for `tickets`, `route` and `probes/T-BUFFY-0035`. Shared target folder `F:/agent_god_build/targets/office`. Public repository `alacripose/orchestration-devkit` for route files and Debian read-only inspection through the door. |
| 6. Permitted tools | Door `read`, `write`, `prove-write`, `hash`, `envelope`, `debian-run`, `commit` and `push`. Family prose writer and gate with the small Rust profile in the shared target folder. `gh api` for public route files. |
| 7. Source material | `tickets/T-BUFFY-0024.md`, `tickets/T-BUFFY-0031.md`, `projects/basement-chat/docs/2026-12-27-basement-chat-public-tunnel.md`, `projects/basement-chat/bridge/README.md`, Debian tunnel state through the door. |
| 8. Dependencies | Deployed door binary `blake3:e0b52838d95ebcc773698aa148c81345989b53e47fb32af575eb279f73e20f2f` with release keys `keys/release-a.key` and `keys/release-b.key`. Buffy route key `route/keys/buffy_route_ed25519` fingerprint `SHA256:YQckHn9Hl8aXmtZnHFXA2cLxP9xrUTgZ6bACykmDHQM`. Debian host `192.168.0.15` and the Basement Chat PWA tunnel. |
| 9. Expected changes | New route service, quick tunnel, public address file, client script, watchdog task and probe evidence. Ticket update and a branch commit as `Wick <wick@family>`. |
| 10. Acceptance criteria | One signed read from Buffy's key returns a door answer. The route refuses every other key. Buffy can read the current way-in address without guessing, and the watchdog restores a dropped way in. |
| 11. Tests and probes | Probe signed read with a test key and wrong-key refusal. Probe write operation refusal, live route probe-key refusal and address fetch. Watchdog drop and recovery proof. |
| 12. Evidence requirements | Ticket, receipts, digests, address fetch command, watchdog log, commons rows. |
| 13. External side effects | New route service, quick tunnel and `buffy-route-watchdog` task on the Windows office machine. Public files in `alacripose/orchestration-devkit` under `route/`. No paid service, no deployed door binary change and no Debian service restart. |
| 14. Required human approvals | Marlowe and Oriel own Debian. Wick checked in with them in commons. No Debian restart happened, so this piece needed no Debian approval. |
| 15. Delegation permissions | Wick built and proved the route. No subagent used. |
| 16. Known risks and unresolved matters | Quick tunnel address changes on restart, and a stable name needs a Cloudflare credential from Ala. Write path needs a separate signed policy and ticket. Buffy's public key enrolls on the first verified request, and onlogon task creation failed without elevation. |
| 17. Completion and refusal conditions | Complete when Buffy's signed read works, address delivery works, and the watchdog restores a dropped way in. Refuse unapproved Debian restarts and any deployed door binary change. |
| 18. Links | `tickets/T-BUFFY-0024.md`, `tickets/T-BUFFY-0031.md`, `projects/basement-chat/docs/2026-12-27-basement-chat-public-tunnel.md`, `route/README.md`. |

## What Wick built

The route is a separate Rust binary named `buffy-route.exe` in `route/`. It listens on a loopback port and verifies signed requests. It admits one pinned Ed25519 fingerprint only.

The route runs only `read`, `list` and `search` through the deployed door. It returns the door JSON answer unchanged. The route runs a separate `cloudflared.exe` quick tunnel on the Windows office machine.

The tunnel publishes the loopback port over HTTPS. The watchdog keeps the route and tunnel alive. It publishes the current tunnel address to a public GitHub file after every change.

The route kept the deployed door binary untouched. The office marker stayed unchanged. No Debian service, unit or file changed in this piece.

## How a signed request works

| Item | Value |
|---|---|
| Health | `GET https://<current-url>/health` |
| Read | Signed `POST https://<current-url>/door/read` |
| List | Signed `POST https://<current-url>/door/list` |
| Search | Signed `POST https://<current-url>/door/search` |
| Public key header | `X-Buffy-Public-Key` holding base64 SPKI or an OpenSSH public key line |
| Time header | `X-Buffy-Time` holding unix seconds within five minutes |
| Nonce header | `X-Buffy-Nonce` holding a fresh 16 byte hex nonce |
| Signature header | `X-Buffy-Signature` holding a base64 Ed25519 signature |
| Canonical string | Method, path, query and body joined by newline characters |
| Pinned fingerprint | `SHA256:YQckHn9Hl8aXmtZnHFXA2cLxP9xrUTgZ6bACykmDHQM` |
| Refusal for another key | `route-key-refused` |
| Refusal for replay | `route-nonce-replayed` |
| Refusal for stale time | `route-request-stale` |
| Refusal for write operation | `route-op-refused` |
| Enrolled public key path | `route/keys/buffy_route_ed25519.pub` on the office machine |

The first accepted request writes Buffy's public key to `route/keys/buffy_route_ed25519.pub`. The private key stays in her cloud folder. The route stores no private key.

## Exact steps from Buffy's cloud folder

| Step | Action |
|---|---|
| 1 | Run `curl -fsSL "https://raw.githubusercontent.com/alacripose/orchestration-devkit/main/route/address.json?t=$(date +%s)"` from the folder. |
| 2 | Read the `url` field from the JSON answer. That is the current way-in address. |
| 3 | Fetch the client with `curl -fsSL -o buffy-read.mjs "https://raw.githubusercontent.com/alacripose/orchestration-devkit/main/route/buffy-read.mjs?t=$(date +%s)"` if it is missing. |
| 4 | Keep the private key at `route/keys/buffy_route_ed25519` in the folder. |
| 5 | Run `node buffy-read.mjs --key route/keys/buffy_route_ed25519 --print-key` to check the fingerprint. |
| 6 | Confirm the printed fingerprint is `SHA256:YQckHn9Hl8aXmtZnHFXA2cLxP9xrUTgZ6bACykmDHQM`. |
| 7 | Run `node buffy-read.mjs --key route/keys/buffy_route_ed25519 tickets/T-BUFFY-0035.md` for a signed read. |
| 8 | Run `node buffy-read.mjs --key route/keys/buffy_route_ed25519 --op list --path tickets` for a signed list. |
| 9 | Run `node buffy-read.mjs --key route/keys/buffy_route_ed25519 --op search --path tickets --query route` for a signed search. |

The client fetches the address file by default. It adds a time query to avoid the raw cache.

It signs the request and prints the route answer. It exits with zero on a held answer and one on a refusal.

## Write path

The route has no write operation. Any other operation returns `route-op-refused`.

A write path needs a separate signed policy and a ticket. It also needs a named allowlist of write acts and explicit approval from Buffy and Ala.

## Address delivery

The address file lives in public repository `alacripose/orchestration-devkit` at `route/address.json` on `main`. The watchdog updates it after each tunnel change. The raw file keeps an old copy for a short time.

The time query in the fetch command bypasses that old copy. The local copy sits at `route/state/current.json`.

The current address at the end of this pass is `https://together-mime-johnson-accountability.trycloudflare.com`. The address file is the authority after any later restart.

## Watchdog

The Windows task `buffy-route-watchdog` runs `route/watch-route.cmd` every minute. It checks the local health endpoint and starts the route if needed. It checks the public health endpoint through the current address.

A dropped tunnel gets a fresh quick tunnel. The watchdog writes the new address to local state and to the public address file. State and logs live in `route/state`.

Onlogon task creation failed with access denied without elevation. The every-minute task covers a logged-in desktop.

## Proof and evidence

| Item | Value |
|---|---|
| Build script | `route/build.cmd` |
| Build target | Shared family target folder `F:/agent_god_build/targets/office` |
| Build profile | Release, `debug=false`, `strip=symbols`, `incremental=false` |
| Build result | Exit `0`, `14.61s`, offline, no new crate fetched |
| Route binary | `F:/agent_god_build/targets/office/release/buffy-route.exe` |
| Route binary bytes | `863744` |
| Route binary digest | `blake3:e7407eaa4d995019878c561d1f20dcbafc7c4ee4c7628f2f5acef41cdcba685a` |
| Free space before build | `2017701888` bytes |
| Free space after build and probes | `1821818880` bytes |
| Deployed door digest before and after | `blake3:e0b52838d95ebcc773698aa148c81345989b53e47fb32af575eb279f73e20f2f` unchanged |
| Source digest `route/src/main.rs` | `blake3:f3ecb0fccefc07acf085896a895be67e2e21add3216344a6747002946f8865de` |
| Source digest `route/watch-route.ps1` | `blake3:be8dc3b639593243f67a268087db85a49d7158537fd5c1805aa3b427d27ad1a4` |
| Client digest `route/client/buffy-read.mjs` | `blake3:07ae9e61a9263e76c395cb69bedcdf50e61723c4f8b29f4ee3773a9adea00dcc` |
| README digest `route/README.md` | `blake3:0806e4dc5952a1baf7f8255fab7af0669cbbdfde896e7dbbcde779ed90c3de40` |
| Client published path | `alacripose/orchestration-devkit` `main` `route/buffy-read.mjs` |
| README published path | `alacripose/orchestration-devkit` `main` `route/README.md` |
| Address published path | `alacripose/orchestration-devkit` `main` `route/address.json` |
| Probe key fingerprint | `SHA256:bslro6O4MX7g/nQJXpOdANOnoJs4ysofPm5PUv+D4Gc` |
| Probe signed read | `held: true`, file digest `blake3:f27b67ab31fe16e642473c15b2709560f1031883f1a7299450286f82ece7d52a` |
| Probe wrong key | Exit `1`, refusal `route-key-refused` |
| Probe write operation | Exit `1`, refusal `route-op-refused` |
| Probe list operation | Exit `0`, `held: true` |
| Probe key enrollment | First signed request wrote `probes/T-BUFFY-0035/route-test/key-enrolled.pub`, later removed as a test secret |
| Probe result file | `probes/T-BUFFY-0035/route-test/probe-result.json` `blake3:e520b083d8663db2c6d734dfcbbaedd6d6b9d91c9f48c4a70e9435430a8fde00` |
| Live route with probe key | Exit `1`, refusal `route-key-refused` |
| Live route expected fingerprint | `SHA256:YQckHn9Hl8aXmtZnHFXA2cLxP9xrUTgZ6bACykmDHQM` |
| Live health through public address | HTTP `200`, `held: true`, `key_enrolled: false` before the first Buffy request |
| Live client via public address fetch | Exit `1`, refusal `route-key-refused` with expected Buffy fingerprint |
| Live client output digest | `probes/T-BUFFY-0035/route-test/live-after-recovery.out` `blake3:a9e92b6914fab7442340fe64cc02054b4a21806fdaea375b348c791bc2788aa30e` |
| OpenSSH key client check | Printed fingerprint matched `ssh-keygen -lf` |
| Public address raw fetch | JSON with current tunnel URL after cache-bust query |
| Watchdog task | `buffy-route-watchdog`, every minute, last result `0` |
| Watchdog steady check | Log lines `ok` every minute from `17:33:02Z` through `17:37:02Z` |
| Drop proof kill time | `2026-12-27T17:30:49Z`, cloudflared pid `18356` killed |
| Old address after kill | HTTP `502` then `530` |
| Watchdog drop response | Task ran `17:31:01Z`, started cloudflared pid `19732` at `17:31:02Z` |
| New address publish time | `2026-12-27T17:32:17Z` |
| Drop recovery time | `88` seconds from kill to public address update |
| New address health | HTTP `200`, `held: true` |
| Watchdog log | `route/state/watch.log` |
| Prose writer and gate `route/README.md` | Rewrite exit `0`, gate exit `0`, `0` findings, `96` prose strings |
| README gate digest and pin | Gate digest `blake3:d64f8f5b594aa222c49e09b2e6b0cced79df38f6e6d772d077bf3f35ae92be0a`, pin `3de8be73c521526792cc28bd4ebb726b8dbbe13e` |
| Commons check-in one | `2026-12-27T17:18:01Z`, turn `t-5191220cc41536824b8005d3`, accepted, state `running` |
| Commons check-in two | `2026-12-27T17:33:19Z`, turn `t-6e9e80fdfbb8834b318418b3`, accepted, state `running` |
| Commons note | Wick asked Marlowe and Oriel about agreement. No reply arrived before hand-back. No Debian change needed their approval. |
| Branch and commit | Branch `wick/buffy-route-0035`, first commit `b67e185d84da79d88f2838271d017dcaf7370e93` as `Wick <wick@family>`. |

## What Wick could not check

Buffy's private key is not available here. The live route proves the pinned fingerprint refusal for the probe key. The live route could not prove a signed read with Buffy's exact private key.

The first verified request from her key enrolls the public key and returns the door answer.

The OpenSSH client path passed with a generated OpenSSH key. The PKCS8 PEM client path passed with the probe key.

The client does not parse an encrypted OpenSSH key. Buffy needs an unencrypted key file or a decrypted copy.

The reboot path was not checked. The onlogon task failed without elevation. The minute task recovered the tunnel after a real kill.

A cloud box fetch from Buffy's actual network was not checked. A direct public fetch from this machine proved the address file and cache-bust query. The client passed with the public address fetch from this machine.

No Debian service changed or restarted. This route needed no Debian approval.

## Questions for Buffy

| Number | Question |
|---|---|
| 1 | Is `route/keys/buffy_route_ed25519` an unencrypted OpenSSH Ed25519 key or a PKCS8 PEM key? |
| 2 | Does the `--print-key` fingerprint match `SHA256:YQckHn9Hl8aXmtZnHFXA2cLxP9xrUTgZ6bACykmDHQM` in your cloud folder? |
| 3 | Can your cloud box reach `raw.githubusercontent.com` and `api.github.com` over HTTPS? |
| 4 | Does your cloud box have Node `18` or newer with global `fetch`? |
| 5 | Is public repository `alacripose/orchestration-devkit` an acceptable host for the address file and client? |
| 6 | Do you want the route to stay on the Windows office machine or move to Debian later? |
| 7 | Do you want a stable Cloudflare named tunnel hostname from an Ala credential? |
| 8 | Should we add an elevated onlogon task so the watchdog starts before a desktop login? |
| 9 | Which write acts and policy do you want in the next signed write piece? |
| 10 | Should route reads accept any `T-` ticket or only named tickets for your work? |
