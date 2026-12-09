Closes alacripose/secure-shell-restore#13.

FBDH-002 replaces the one-time desk code with normal owner accounts, and keeps every session and collab refusal it already proved.

## What changed

- **Accounts in the existing store.** New `accounts` and `reset_tokens` tables, plus `desk_sessions.account_id`. A session is valid only when it joins an account with role `owner` and status `active`; old rows with `account_id = 0` cannot authenticate. Passwords are `scrypt$N$r$p$salt$hash` (N=32768, r=8, p=1, 16-byte salt) through OpenSSL `EVP_PBE_scrypt`; plain values are never stored, logged or returned.
- **Normal account flow.** Server-rendered `/sign-up`, `/sign-in` and `/reset` forms, `POST /api/signout`, `POST /api/password`, `GET /api/me`. The first sign-up creates the sole owner and signs it in; later sign-ups are refused. Wrong password, locked and disabled accounts get an error state. The app header has Account (in-app password change) and Sign out.
- **Reset without email.** `deploy/reset-token.sh <user>` (or `--issue-reset`) prints a token once on the host. Only its SHA-256 is stored; it is single-use, expires in 15 minutes, clears a lock and revokes every session for the account.
- **The code is gone.** No startup mint, no code card, no `/srv/basement-chat/data/desk-code.txt`, no startup secret fallback. The startup path unlinks the file if it reappears.
- **Session rules unchanged.** HttpOnly, Secure, SameSite=Strict, hashed at rest, expiring, revocable. `401 desk-signin-required` without a session; `403 role-not-authorized` for a system role; `400 response-unsigned` for an unsigned collab message; `403 stop-instruction-refused` for a stop. CSP `form-action 'self'`.

## Live proof, Debian host 8443

- Binary sha256 `f48983bdf3f8c2fe7bdc2a167fb50d62824af0ba890ce745cc81b78a63be181d`; unit `popit-basement-chat` active, MainPID 1239342, start `2026-12-09T05:00:39Z`, `/proc/1239342/exe` matches.
- `/`, `/sign-up`, `/sign-in`, `/reset`, `/index.pins.json` all 200; pins sha256 `5c8aa01e51fa9b879bf8d69461d434336cf32c4688ae71642bdd76d7f2decb20`; `desk-code.txt` absent; health `held:true`.
- `/sign-up` rendered in the visible Chromium on `:0` (driver `shell.exec`), the owner account was created on the spot and the chat opened (`runlogs/authority/captures/signup-accounts.png`, `chat-created.png`).
- Sign out returned the `/sign-in` page (`signin-page.png`); signing in again with the password loaded the chat (`signed-in.png`). The in-app Account panel renders (`account-panel.png`); the panel changed the password and reported "Password changed. Other sessions are signed out." (`password-changed.png`), and signing out and back in with the new password loaded the chat (`signed-in-new.png`).
- A real turn completed: "Hello from the new owner account. Reply in one short sentence." → "Hello — I see you, and I'm holding the tub-photo work where it stands so you can tell me what you want next." (`turn-done.png`, stored row `state=done`).
- No-session write: `POST /api/chat` → `401 {"refused":"desk-signin-required","detail":"this surface needs an owner session; sign in at /sign-in"}`.
- Store: one `owner`/`active` account with a new `scrypt$32768$8$1$5…` hash and last login `05:21:57Z`; the sign-up session revoked by sign-out; the password-changed session signed out; the new-password session live. The old code rows are historical and no new row is minted.

## Gate and CI

`probes/2026-12-09-fbdh-role-collab-test.sh` on the host (fresh store, port 8453): `gate=held`. It covers sign-up, closed second sign-up (403), the HttpOnly/Secure/SameSite=Strict/Max-Age cookie, the hashed session token, sign-out, wrong and right password, role 403, unsigned 400, stop 403, benign 200, password change, reset token once, lock/unlock, disabled account, and the absent code file. The workflow builds the committed source with OpenSSL and sqlite and runs the same probe against a fresh `127.0.0.1:8453` instance. The workflow creates the certificate in `$BASEMENT_DATA`; the probe now preserves it (the earlier probe deleted the whole data directory, and that was the red CI: `certificate-file-absent`).

Receipt: `runlogs/authority/2026-12-09-fbdh-accounts.md`.

This branch is the project subtree of `F:/Documents/systems_orchestration_manager`.
