# Identity: the signed-in account is not the machine, 2026-12-09

The app showed the model state only and never named the signed-in account. The account panel had no username.
The only machine-shaped values were `GET /identity.json` (origin and certificate) and the host's own user,
which is a separate identity.

## The correction

- `GET /api/me` is already inside the signature gate (`owner_read` includes `/api/me`). The app now calls it on
  boot and writes `Account <username> · <role>` into the header from the response. It never reads an OS user.
- The footer reads `machine <origin>`, with the title "The machine address. This is not the signed-in
  account." The account panel says `Signed in as <username> (<role>).` and `Machine: <origin>` as separate lines.
- Sign-out clears the account line before the redirect. A different account on the same browser gets its own
  `/api/me` body and its own header line.
- The sign-up and sign-in intros no longer call the machine a desk: "on this machine" and "the account on this
  machine".
- The earlier live-install runlog carries an appended identity note: `owner` there is the account, `root` and
  `alacrity` are the machine users.

## The proof

Two temporary accounts were signed in on the same device. The header and the `/api/me` body are recorded for
each, at 390 and at desktop width.

## Live proof after the rebuild, 2026-12-09

- Server rebuilt from the same source and restarted; the binary is `8573f253b7b485…` again (the only server diff is comments), unit active.
- `GET /api/me` bodies: `{"username":"proof-gamma-2026","role":"owner"}` and
  `{"username":"proof-delta-long-username-2026","role":"owner"}`.
- Header: `Account <username> · owner`. Footer: `machine https://basement.local:8443`, title
  "The machine address. This is not the signed-in account."
- Account panel: "Signed in as <username> (owner)." and "Machine: https://basement.local:8443".
- Sign-out goes to `/sign-in` with no header. The second account signed in through `/sign-in` on the same browser.
- Captures: `captures/2026-12-09-identity-live/` (`first-390`, `first-desktop`, `second-390`,
  `second-desktop`, `second-panel-390`, `second-panel-desktop`).
- Both proof accounts are `disabled`.
