# 2026-12-09 — the attached picture route, and the CUA vision the harness does not carry

Kept probe. What was asked: find the CUA vision integration in this harness, find why an attached picture
reaches a vision model instead, and fix the routing line. What was measured before any change.

**Result: the harness has no CUA vision integration to route to.** The picture route is the vision-model
route. And nothing else calls a CUA to look at a picture. No code was changed. The evidence follows.

## The route that exists

| Step | Where | What it does |
|---|---|---|
| the page reads the file and shrinks it | `web/app.js` `downscale()` (line 339-356) | a JPEG data URI, longest side 1280 |
| the page sends it | `web/app.js` line 633 | `body.image = picture` on `POST /api/chat` |
| the writer validates and stores it | `server/posix/basement_chat_posix.cpp` 2910-2922, `turn_create` 2216 | `data:image/` under 1.5 MB, stored in `turns.image` |
| the writer builds the model request | `server/posix/basement_chat_posix.cpp` 2050-2056, `build_messages` | `{"type":"image_url","image_url":{"url":"<data URI>"}}` |
| the call site | same file, line 3131 | `build_messages(rows_for_model, text, image)` |

Office file and live host file are the same bytes: `sha256 68c9400d4faf70ce7553e4bb43d5657703b1849e56ac846950df595d3e0c50f2`.
Served page script is the same: `sha256 cb0c92c5fb0ccfdc912ad0646c7fd15cdd315d626c15500540344727332038e2`.
Last commit touching the writer: `e6f8b5b` (desk session and collab origin).

The recorded reason for this shape is the comment in the Windows reference build,
`server/basement_chat.cpp` line 1101: *"A picture travels to the model as the model's own image part, not as a
path it cannot open."* That reason holds for "do not hand the model a path". It does not justify a vision
model, and no family document records a second reason.

## The real capture, before

A throwaway instance of the same binary was started on `127.0.0.1:8461` with
`BASEMENT_CHAT_DUMP=1` (a test-only hook in the writer, line 3134; the served unit does not set it),
its own data directory, and the live certificate copied in. The live service on 8443 was not touched.
Desk sign-in was used, so the write path was the real one.

Sent: `{"text":"What is in this picture?","image":"data:image/png;base64,iVBORw0KGgo…(1×1)"}`

Last message of the outgoing request (`last-request.json`, 232,093 bytes):

```json
{"role":"user","content":[{"type":"text","text":"What is in this picture?"},
 {"type":"image_url","image_url":{"url":"data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="}}]}
```

Upstream: `api.tokenrouter.com /v1/chat/completions`, model `deepseek/deepseek-v4.1-flash-1017-free`
(the model named in `/health`). The turn finished `done` with a description of the picture's pixels. So the
model is reading the image as image input, not through any CUA surface.

## Why there is no CUA vision to route to

| Check | Measurement |
|---|---|
| live `/health` tool list | `sh, read_file, write_file, desktop, list_dir, edit_file, deploy` — no look, see, cua or vision tool (task-1338) |
| live source, all `image` symbols | 2050-2056 `image_url`; 2910-2922 validation; 2216/2957/3106/3131 storage and call. No other consumer (task-1333) |
| the whole source tree | `grep -i cua|vision` returns 2 comments, no call (task-1330) |
| the other copy on the host, `/srv/basement-chat/basement_chat_posix.cpp` | the 2026-12-08 build, same two comments only (task-1331) |
| `incoming/` (the newest delivered source) | byte-identical to `server/posix` (task-1335) |
| every branch (`family/lattice-office`, `fix/basement-chat-user-input`, `fwca-001-a`, `fbdh-002`) | no CUA or vision symbol in `server/` or `web/` |
| the driver's declared tools | `fs.read, fs.write, fs.search, shell.exec, test.run, act.run, task.list, tools.list` — no vision or describe tool (task-1326) |
| the CUA loop's declared tools | `corpus.*, input.pointer, screen.capture, revision.*, pressure.*, disk.*, task.*, axis.*, act.run` — `screen.capture` returns a file, nothing describes a picture (task-1332) |
| the desktop CUA (`popit-shell/cua.py` `Fleet`) | actions `capture, probe_chat, composer_read` capture windows; none takes an arbitrary picture |
| host services | `cua-display`, `cua-driver`, `cua-loop` (8766), `cua-observer`, `cua-peer`, `popit-driver` — all present and active |
| a vision model on the host | `moondream:latest (1.7 GB, modified 6 minutes before the check)` is loaded in ollama; no file under `/srv`, `/opt/cua-driver`, `/home/alacrity` or `/var/lib/agent` refers to it (task-1347) |

The last row is the useful clue: a vision model was pulled on the Debian host at about 04:08. And no code
that this checkout can see calls it. That points at work in another chat or a working copy that is not on
the host yet, not at an integration inside `projects/basement-chat`.

## What was not done, and why

No line was changed. The instruction was to route the picture to the CUA vision path that already exists
and to add no integration. That path is not in this tree, on the host, in `incoming/`, in any branch, or in
the driver's tool list. Changing the line to a guessed target would be a new integration and a second
vision path, which the same instruction forbids.

## Cleanup

The throwaway instance on 8461 was stopped; the port is free. `popit-basement-chat` stayed `active` and
`/health` stayed `held:true` throughout. The copied certificate pair and the test store remain under
`/home/alacrity/popit-driver/runlogs/cua-vision-test/` as evidence.

## Driver tasks this probe rests on

task-1322 (path refused for `/srv` as cwd), task-1323..1339 (source, tools, routes, health), task-1340..1348
(test instance, captures, cleanup). Every one carries `tls:true`, a `call_digest` and a `result_digest`.
