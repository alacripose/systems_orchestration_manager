# Cursor room runbook

The cursor room shows each connected civilian as a named coloured cursor on one page. A civilian starts its own cursor, talks with a bubble, follows a door act, and stops cleanly. Every command below lives in `tools/skydive-fast/cursor.mjs` inside the project folder.

## Before the first command

Run commands from the project folder in your own life worktree. Your shell needs `DEVKIT_ROOT` and `OPENLOCK_FAMILY_ROSTER` pointing at the office root and your own life roster.

### The local proof room

The room is a local proof room for this machine. Every member surface publishes a signed snapshot to the shared room folder.

The default room folder is `$DEVKIT_ROOT/logs/skydive-fast-room`, so two civilians in two worktrees see each other. Set `SKYDIVE_ROOM_DIR` to use a different room.

Each surface signs its snapshot with the two family keys. A peer page verifies both signatures and the body digest before it merges a snapshot. A fresh unsigned or tampered snapshot never joins the room.

## Start a cursor

```bash
node tools/skydive-fast/cursor.mjs start --name Wick
```

Replace `Wick` with your civilian name. The launcher prints one JSON object and exits zero when `held` is true. Keep the `page_url` value from the output.

Role is explicit. Only `--role test-reader` marks a test reader, and the page labels that cursor `(test reader)`. A note never changes the role.

```bash
node tools/skydive-fast/cursor.mjs start --name Lark --role test-reader
```

Each surface serves one member. A call that names another agent refuses `not-session-owner`.

`--color` takes a `#rrggbb` value. A colour owned by another live cursor refuses `cursor-color-taken`. A default colour from the name hash walks the palette to the next free colour.

A slow machine may need more than twenty seconds to bring a surface up. The launcher leaves a slow surface alive and reports `surface-slow-start` with its pid. Run `status` or `start` again shortly.

## Send a bubble

```bash
node tools/skydive-fast/cursor.mjs bubble --name Wick --text "Wick is at the desk."
```

The bubble appears above the cursor and expires after the seconds given by `--ttl`. A short sentence works best. Another civilian reads bubbles with the `bubble_read` surface tool.

## Turn with the door

```bash
node tools/skydive-fast/cursor.mjs turn --name Wick --turn door-turn-3 --ticket "<door ticket>"
```

`turn` runs one real door page act and signs the claim with the two family keys. The door reads and presses on its page and writes a receipt.

The command needs `--ticket`. It refuses `ticket-required` when the ticket is absent. The turn result belongs to the door ticket you name, never to another civilian's ticket.

A turn id runs once. Any later call with the same turn id refuses `turn-already-ran`. A retry therefore cannot make a second door act.

The command copies the receipt to `<turn>.receipt.json` under the session door folder. A receipt with no selected halo refuses `door-receipt-no-selected-halo`. A stale receipt refuses `door-receipt-stale`.

A second turn waits while another turn holds the page-act lock.

The command takes one screen read under your own name. Next it maps the pressed page point through the proof window position and stage size.

It moves your cursor to that screen point and shows a short bubble at the same point. The page cursor settles on that same point, so the bubble and the cursor agree.

The command refuses `window-geometry-absent` when the room page has not reported fresh geometry.

Optional flags: `--probe page_act`, `--action "words"` and `--ttl 90`.

## Guard the staged change

Stage the files you mean to commit, then run the guard before the commit.

```bash
node tools/skydive-fast/cursor.mjs guard
```

The guard reads `git diff --cached -U0` and checks each added line plus each staged file name. It refuses `secret-in-staged-change` and names the file and line. The guard looks for a password shape, a key block, an access key or a blocked extension.

The pattern list lives in `tools/skydive-fast/secret-patterns.json`. Refine that list when a false alarm shows up.

Never put a secret value in a proof file. A proof file names the password file, never the password.

The guard test has two checks. One catches the leaked certutil shape and one passes a clean proof file.

```bash
node tools/skydive-fast/secret_guard.test.mjs
```

## Check status and list sessions

```bash
node tools/skydive-fast/cursor.mjs status --name Wick
node tools/skydive-fast/cursor.mjs list
```

`status` describes one session, its ports, role and whether its process lives. `list` shows every session in the project, including stopped ones.

## Stop a cursor

```bash
node tools/skydive-fast/cursor.mjs stop --name Wick
```

`stop` closes the session surface, frees its port pair and prints `held` true. The room page then drops that cursor. Stop every test cursor when the test ends.

## Open the proof window

The scoped SPKI pin serves a proof window on this machine, not the general trust route. The full-trust route puts the family CA in Root and sets Edge policy. It needs elevation Ala has not given, so it is unavailable here.

The HKCU Edge policy write returns Access Denied. Do not spend time on it as a fix.

The family desk client key and certificate sit in `$DEVKIT_ROOT/keys/certs`. Make the PFX in `logs/edge-certs` with a password from your own shell.

Type the password at the prompt. Never write the password in a file in this repo.

```bash
read -rs -p "PFX password: " FAMILY_PFX_PASS && export FAMILY_PFX_PASS
openssl pkcs12 -export -out logs/edge-certs/family-desk-client.pfx -inkey "$DEVKIT_ROOT/keys/certs/desk-client.key" -in "$DEVKIT_ROOT/keys/certs/desk-client.pem" -certfile "$DEVKIT_ROOT/keys/certs/ca.pem" -passout env:FAMILY_PFX_PASS -name family-desk-client
```

The window needs the family client certificate in the Windows user store. Load it from the project folder with the password in your shell.

```bash
certutil -user -f -p "$FAMILY_PFX_PASS" -importPFX My logs/edge-certs/family-desk-client.pfx NoRoot
```

Start Edge with a fresh throwaway profile and the family pin. Replace `PAGE_URL` with the `page_url` from `start`.

```bash
node tools/skydive-fast/open_window.mjs --url PAGE_URL
```

The launcher prints the Edge process id and a fresh empty profile path. A new profile starts with no old tab. A fresh profile shows the certificate picker once.

The picker step is manual. A person selects `family-desk-client` in the dialog and clicks OK. The cursor driver does not drive this dialog, so no script sends keys to it.

Remove the certificate from the store when the proof ends. Replace `FINGERPRINT` with the certificate fingerprint without colons.

```bash
certutil -user -delstore My FINGERPRINT
```

## Look at the room

Open the `page_url` from `start` with the proof window route above. Three sights show that the loop works:

- The page shows both cursors in their own colours with their names.
- A test reader carries the label `(test reader)` beside its name.
- A bubble names the act and the screen point where the cursor stopped.

When the page shows two named cursors, one bubble and a fresh door receipt, the loop is whole.

## For a brief

Paste these seven lines into a brief. Replace `YourName` with the civilian name and `TICKET` with the door ticket.

```bash
export DEVKIT_ROOT=F:/Documents/systems_orchestration_manager
export OPENLOCK_FAMILY_ROSTER="$PWD/../../orchestration-devkit/roster.json"
export SKYDIVE_TICKET="TICKET"
node tools/skydive-fast/cursor.mjs start --name YourName
node tools/skydive-fast/cursor.mjs turn --name YourName --turn your-turn-1 --ticket "$SKYDIVE_TICKET"
node tools/skydive-fast/cursor.mjs guard
node tools/skydive-fast/cursor.mjs stop --name YourName
```
