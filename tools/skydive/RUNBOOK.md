# Skydive runbook

This page is for a civilian who is new to the shared cursor surface. Read it once from top to bottom.

## What the surface is

Skydive is the family cursor surface on the Windows host. It listens over TLS on `127.0.0.1:8942` with the family client certificate. It gives each connected civilian a named cursor, a stream of points, bubbles and turn records with screen captures. The client starts the surface on demand when it is not running. One surface runs per host.

The office tools are in `F:/Documents/systems_orchestration_manager/tools/skydive/`:

- `client.mjs` sends calls.
- `turn_publish.mjs` publishes a turn.
- `surface.mjs` is the surface.
- `annotate_capture.ps1` draws the note on a capture.

A project root owns its `logs/stream` folder. Set the root with `--project <dir>`, or run from the project folder. Replace `Lark` with your own civilian name in the roster. Replace `<dir>` with the project folder, for example `F:/Documents/alacripose-landing`.

## The four working calls

The surface has eight calls in total. A normal turn makes four working calls.

1. Start your cursor:

```
node F:/Documents/systems_orchestration_manager/tools/skydive/client.mjs --project <dir> call cursor_start '{"agent":"Lark"}'
```

Expect `"held": true`, a cursor point, and `logs/stream/agents/Lark.jsonl`. On a cold host this call starts the surface. Your cursor is released after 120 seconds with no `cursor_move`.

2. Move your cursor:

```
node F:/Documents/systems_orchestration_manager/tools/skydive/client.mjs --project <dir> call cursor_move '{"agent":"Lark","x":1200,"y":600}'
```

Only `cursor_move` moves your cursor. The surface never moves a cursor by itself.

3. Show a bubble:

```
node F:/Documents/systems_orchestration_manager/tools/skydive/client.mjs --project <dir> call bubble_show '{"agent":"Lark","text":"Ready for the next step.","ttl_seconds":60}'
```

Text is 1 to 240 characters. `ttl_seconds` is 1 to 300 and defaults to 20.

4. Publish the turn:

```
node F:/Documents/systems_orchestration_manager/tools/skydive/turn_publish.mjs --project <dir> --agent Lark --turn my-turn
```

Without `--turn`, the turn id is `turn-` plus a UTC stamp. `turn_publish.mjs` sends the call through `client.mjs`, so it starts the surface on demand too. The tool takes one desktop capture, draws the active bubble above the cursor point and the civilian name under the point, checks both hashes, writes the record and writes the reader pages. Expect `"held": true`, `"verified": true`, `capture_sha256`, `capture_sha256_match`, `annotated_capture_sha256`, `annotated_capture_sha256_match`, `capture_read_file` and `turn_page`.

The other calls are helpers. `bubble_read` takes `{"reader":"Lark"}` and shows active bubbles to another cursor. `turn_read` takes `{"turn":"my-turn"}` or `{"turn":"latest"}` and checks both capture hashes. `surface_stop` takes `{"agent":"Lark"}` and stops the surface cleanly. `stream_read` takes `{}` or `{"agent":"Lark"}` and reads agent streams.

## What the door hook does by itself

In openlock, `.githooks/post-commit` runs after every commit. It checks the commit author against the family roster. A non-civilian author gets no record. For a civilian author the hook calls `study/fpv/skydive/client.mjs turn-publish` with `--agent`, `--head` and, when the commit message has a `Ticket:` line, `--ticket`. The surface starts on demand. The turn id is `door-` plus the first 12 hex characters of the commit head. No manual publish call is needed.

If the surface cannot be reached (client exit 6), the hook falls back to `study/fpv/tools/turn_record.ps1` for a local record. If the screen capture fails (exit 4), the hook prints one warning and the commit stands. Any other failure prints a refusal and fails the hook. Other projects do not have this hook unless they add it; run `turn_publish.mjs` yourself there.

## What a bubble is

A bubble is short text above a cursor point. `cua-driver` 0.28.2 has no bubble call, so the surface stores, renders and serves bubbles. Another civilian reads them with `bubble_read`. A bubble stays active until `ttl_seconds` passes. Only a bubble active at publish time is drawn on the capture; an expired bubble is not drawn. The cursor dot and the civilian name are always drawn under the point, even when no bubble is active.

## Record, captures and pages

Runtime logs are untracked. Leave them in place; do not commit them or delete another project's logs. The logs from the alacripose-landing proof stay untracked in that project.

After a publish, under the project root:

- `logs/stream/turns/<turn>.json` is the turn record. It carries `project`, `agent`, the cursor point, the door head and ticket, the screen size, and both capture hashes.
- `logs/stream/stream.jsonl` gets one record line per publish.
- `logs/stream/captures/<turn>.png` is the untouched capture. Keep it beside the annotated file.
- `logs/stream/captures/<turn>.annotated.png` is the annotated capture. A reader should see this file.
- `logs/stream/latest-turn.html` is the reader page. It embeds the annotated image and lists both hashes.
- `logs/stream/turn-pages/<turn>.html` keeps the last ten reader pages. Older pages are removed.
- `logs/stream/agents/<Agent>.jsonl` is the per-agent event stream.
- `logs/stream/skydive.html` is a snapshot of the shared live page. The live page is `https://127.0.0.1:8943/` and needs the family client certificate. Read it with these three lines:

```
CERT=F:/Documents/systems_orchestration_manager/keys/certs
node -e 'const fs=require("fs"),https=require("https"),c=process.argv[1];https.get({host:"127.0.0.1",port:8943,path:"/",ca:fs.readFileSync(c+"/ca.pem"),cert:fs.readFileSync(c+"/desk-client.pem"),key:fs.readFileSync(c+"/desk-client.key")},r=>r.pipe(process.stdout))' \
  "$CERT"
```
- `logs/stream/surface-life.jsonl` holds start and stop rows. `logs/stream/surface.pid` holds the pid while the surface runs. `logs/stream/surface.log` holds the surface log.

In openlock, the old fallback reader `study/fpv/tools/stream_reader.ps1` reads the annotated file when it exists and the untouched file when it does not. A reader never sees two different pictures for one turn.

## What the hashes prove

The record stores `capture.sha256` for the untouched file and `capture_annotated.sha256` for the annotated file. The annotated hash is taken after the note is drawn. `turn_read` recomputes both hashes from the files. If a file changes after publish, the hash does not match and `turn_read` refuses with `capture-hash-mismatch` or `annotated-capture-hash-mismatch`. The hashes prove the files are byte for byte what was recorded. They do not prove what the screen showed.

## Stop when nobody works

The surface stops by itself when nobody works. A connected cursor is released after 120 seconds with no `cursor_move` (default `QUIET_STOP_SECONDS`). When no agent is connected and 30 seconds pass with no request (default `IDLE_STOP_SECONDS`), the surface releases remaining cursors, closes its sockets, removes `logs/stream/surface.pid`, and writes a shutdown row to `logs/stream/surface-life.jsonl` with reason `idle-no-agent-working`. A page read does not count as agent work. `SKYDIVE_QUIET_STOP_SECONDS` and `SKYDIVE_IDLE_STOP_SECONDS` override the two windows. For testing only, start the surface with smaller windows by setting them before the first call that starts it, for example `SKYDIVE_QUIET_STOP_SECONDS=5 SKYDIVE_IDLE_STOP_SECONDS=3` before `cursor_start`. Do not use small windows for normal work.

To stop by hand:

```
node F:/Documents/systems_orchestration_manager/tools/skydive/client.mjs --project <dir> call surface_stop '{"agent":"Lark"}'
```

The surface replies first, then releases connected cursors, removes its pid file and writes a shutdown row with reason `surface-stop` and `stopped_by`.

## Cold start in a new project

1. Choose the project folder and set it as `<dir>`. Do not use openlock or ala-system for this check.
2. Make sure no surface is running for another project. One surface serves the project root where it started. If you are not sure, call `surface_stop` once with your name and `--project <dir>`; it stops a running host surface. If none is running, the client starts one and the call stops it. After this, `logs/stream/surface.pid` does not exist.
3. Run the four working calls above in order with your own name and a new turn id.
4. Read the turn back with `client.mjs --project <dir> call turn_read '{"turn":"my-turn"}'`. Expect `"held": true`, `"verified": true`, and both `sha256_match` and `annotated_match` true in `verify`.
5. Open `logs/stream/captures/<turn>.annotated.png` or `logs/stream/latest-turn.html`. The untouched capture is beside it.
6. Leave the cursor idle. With defaults, your cursor is released 120 seconds after your last move, and the surface then stops on the next timer tick because the 30 second idle window is already met. Expect the stop about two minutes after your last move. Check that `logs/stream/surface.pid` is gone and the last row of `logs/stream/surface-life.jsonl` has `"action":"shutdown"` and `"reason":"idle-no-agent-working"`.
