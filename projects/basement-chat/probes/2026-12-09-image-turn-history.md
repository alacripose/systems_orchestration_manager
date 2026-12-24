# 2026-12-09 — every stored image turn, oldest first, and what served it

Kept probe. This replaces the "no integration" sentence in `2026-12-09-cua-vision-route.md` as the
answer to "photos worked earlier". The list below is the whole store, not the newest three.

## Every stored turn that carried an image

Query: `select created_at,id,state,length(image),text,reply from turns where length(image)>0 order by created_at`
on `/srv/basement-chat/data/chat.db` (driver task-1358).

| # | row id | timestamp | image bytes (base64 chars) | text | state | reply |
|---|---|---|---|---|---|---|
| 1 | `t-c9ddab9951751ae2e1` | 2026-12-09T03:08:59Z | 429,239 | "what can you tell me about organizing and repairing this batbroom tub" | failed · `turn-interrupted`, 3 attempts | empty |
| 2 | `t-e20548d934a6c5e9bd` | 2026-12-09T03:23:05Z | 375,295 | "here’s the tub" | failed · `model-answer-empty` | empty |
| 3 | `t-aee42eed1f42312082` | 2026-12-09T03:51:34Z | 375,295 | "here you go this one should send the knob is the most glaring issue…" | failed · `model-answer-empty` | empty |

That is the whole list. The `turns` table holds 63 rows from 2026-12-08T20:54:27Z to 2026-12-09T04:07:32Z, and only these three carry an image. The store in use is the owner desk session;

there is no session column, so the store itself is the session.

The next turn is `t-807b170ead7abc4b10` (04:07:32Z) — the owner's Google Drive link, not an image part.

## The stores searched, so the older rows are not hiding

| store | rows | image turns |
|---|---|---|
| `/srv/basement-chat/data/chat.db` | 63 turns, 136 messages (from 2026-12-09T00:47) | the three above |
| `/srv/basement-chat/probes/data-8445/chat.db` | 0 image turns | 0 |
| `/srv/basement-chat/probes/data-8446/chat.db` | 75 turns, 2026-12-08T20:54 → 2026-12-09T03:52 | 0 |
| `/srv/basement-chat/probes/data-8447/chat.db` | 0 image turns | 0 |
| `/tmp/fbdh-data-8446/chat.db` | 0 image turns | 0 |
| `/srv/basement-chat/data-probe/chat.db` | no `turns` table (pre-port schema) | — |
| `/srv/basement-chat/data/chat.jsonl.imported` (Dec 8 10:19) | 14 rows, imported chat | 0 |
| office `data/chat.jsonl` (Windows build) | 14 rows, one-word tests | 0 |

No image bytes are stored anywhere: `select count(*) from messages where content like '%data:image%' or
'%iVBOR%'` is 0 in every store, and `events.args` holds no data URI (task-1359). No backup, `.bak`, archive
or rotated copy exists under the data directory (task-1353).

## What served them

The hosted model, through the same `image_url` part the code sends today. It did not describe anything:

- turn 1 ran three attempts and was marked `turn-interrupted`; its one tool event (seq 127, 03:16:54Z) is a
`desktop` call where the model searches the host for the upload.
- turns 2 and 3 finished with `model-answer-empty`.

The model's own words, stored as assistant row 746 at 03:16:53Z:

> The photo didn't reach me — this harness hands me shell access to the Debian host, not image ingest — so
> before I answer I'll check whether the upload landed on disk where I could at least confirm and process it.

Row 753 at 04:08:39Z repeats it: *"this harness gives me shell, not eyes"*. Row 760 at 04:10:28Z: *"the model
I'm running as here has no vision — qwen3:4b is text-only —. So pulling moondream is the only way for me to
actually look at your tub rather than guess."*

## The picture path that did work, and it is the model's own work, not code

From 04:07Z the model downloaded the HEIC from the Drive link, converted it with ImageMagick, pulled
`moondream` through ollama, wrote `/srv/scratch/tub/ask.py`, and asked it to describe the frame and the
quadrants (messages 750-773, events seq 129-133). The pull log is
`/srv/basement-chat/data/vision/pull.log` (37,230 bytes, 04:09-04:10Z). At 04:13:18Z it reported that
moondream gave an empty reply and said it would pull a stronger vision model.

So the "vision model pull" the owner saw is this: an agent with no eyes pulling a local model through its
`sh` tool.

## Code history

`git log -S'image_url' -- server/posix/basement_chat_posix.cpp` returns exactly one commit: `a3cb39b` (2026-12-08 01:22 -0700, "Run the chat on the Debian host with OpenSSL and retire the Windows role"). The `image_url` part was in the file when it was created and has never been removed or moved behind a flag. The Windows reference got its image part in `a890489`.

`git log -S'cua'` on the posix file returns no commit that added or removed a CUA call.

## The answer

The older image turns were served by the hosted model, and it answered nothing. No commit took a CUA path
away, because no CUA image path was ever in this harness. The one photo reading that exists came from the
model's own `sh` work with a local vision model at 04:09-04:13Z.

## Still open

If the owner's earlier photo turn was on another surface (the popit desk chat, the phone page, or a build
on another port), its row is not in any store on this host and I need the time and the surface to find it.
The desk does carry a picture path: `popit-shell/toast.py:2904` returns an MCP result with
`{"type":"image","data":…}` so a model with eyes can read the picture.