# Cursor room runbook

The cursor room shows each connected civilian as a named coloured cursor on one page. A civilian starts its own cursor, talks with a bubble, follows a door act, and stops cleanly. Every command below lives in `tools/skydive-fast/cursor.mjs` inside the project folder.

## Before the first command

Run commands from the project folder in your own life worktree. Your shell needs `DEVKIT_ROOT` and `OPENLOCK_FAMILY_ROSTER` pointing at the office root and your own life roster.

## Start a cursor

```bash
node tools/skydive-fast/cursor.mjs start --name Wick
```

Replace `Wick` with your civilian name. The launcher prints one JSON object and exits zero when `held` is true. Keep the `page_url` value from the output.

A test cursor starts with a note:

```bash
node tools/skydive-fast/cursor.mjs start --name Lark --note "test reader, not Lark at work"
```

A note that contains the word test makes the launcher record `role` as `test-reader`. The room page then labels that cursor `Lark (test reader)`.

## Send a bubble

```bash
node tools/skydive-fast/cursor.mjs bubble --name Wick --text "Wick is at the desk."
```

The bubble appears above the cursor and expires after the seconds given by `--ttl`. A short sentence works best. Another civilian reads bubbles with the `bubble_read` surface tool.

## Turn with the door

```bash
node tools/skydive-fast/cursor.mjs turn --name Wick --turn door-turn-3
```

`turn` runs one real door page act and signs the claim with the two family keys. The door reads and presses on its page and writes a receipt.

The command takes one screen read under your own name. Next it moves your cursor to the pressed page point and shows a short bubble. The act, the cursor point and the read land together in the turn record.

Optional flags: `--probe page_act`, `--action "words"`, `--ttl 90` and `--ticket <door ticket>`. The command exits zero when the door act and the follow both hold.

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

The window needs the family client certificate in the Windows user store. Load it from the project folder with your password:

```bash
certutil -user -f -p "<pfx password>" -importPFX My logs/edge-certs/family-desk-client.pfx NoRoot
```

Start Edge with a throwaway profile and the family pin. Replace `PAGE_URL` with the `page_url` from `start`.

```bash
node tools/skydive-fast/open_window.mjs --url PAGE_URL
```

The launcher prints the Edge process id. A fresh profile shows the certificate picker once. When the picker shows, accept it with the kept helper at `tools/skydive-fast/confirm-cert-picker.ps1`.

Replace `EDGE_PID` with the `pid` value from the launcher output.

```bash
powershell.exe -NoProfile -ExecutionPolicy Bypass -File tools/skydive-fast/confirm-cert-picker.ps1 -ProcessIdFilter EDGE_PID
```

Remove the certificate from the store when the proof ends. Use the fingerprint without colons.

```bash
certutil -user -delstore My FINGERPRINT
```

## Look at the room

Open the `page_url` from `start` with the proof window route above. Three sights show that the loop works:

- The page shows both cursors in their own colours with their names.
- A test reader carries the label `(test reader)` beside its name.
- A bubble names the act and the page point that the door touched.

When the page shows two named cursors, one bubble and a fresh door receipt, the loop is whole.

## For a brief

Paste these five lines into a brief and replace `YourName` with the civilian name.

```bash
export DEVKIT_ROOT=F:/Documents/systems_orchestration_manager
export OPENLOCK_FAMILY_ROSTER="$PWD/../../orchestration-devkit/roster.json"
node tools/skydive-fast/cursor.mjs start --name YourName
node tools/skydive-fast/cursor.mjs turn --name YourName --turn your-turn-1
node tools/skydive-fast/cursor.mjs stop --name YourName
```
