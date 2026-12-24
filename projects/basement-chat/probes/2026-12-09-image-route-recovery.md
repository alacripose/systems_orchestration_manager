# The 13:27 image turn: found, read, and the route it took

Date of work: 2026-12-09 04:30-05:00 UTC. Host clock is Etc/UTC. The owner's page shows local
time (UTC-7), so 01:27 PM = 20:27 UTC.

## 1. The turn

`chatcmpl-gw-f98653df52bb` — a `messages` row in the live store `/srv/basement-chat/data/chat.db`,
timestamp `2026-12-08T20:27:43Z`, digest `sha256:1e0b60ad...c356fcd041`.

It is not in the `turns` table, because the `turns` table did not exist yet (it arrives with 90ad045,
14:04 local). The row was later removed by `store_clear()` (`DELETE FROM messages`, source line 1286):
the table's sequence counter is 774 while only 136 rows remain, ids 639..774. The old rows survive in
the file's free pages. Recovered at byte offset 347647:

    what can you see here?
    A single-panel, black-and-white printed comic strip (newspaper halftone, translated labels in a
    hand-lettered font).
    **Caption across the top:** "This is me in paradise."
    **The figure:** sitting at a table, wearing a full-face respirator mask with a twin filter (round
    cartridges over the eyes/nose area) and large headphones clamped over the sides of it, plus a
    long-sleeved jacket and gloves. It...

That is the model's own answer to the owner's question about the manga panel. No tool row sits beside
it and no description was inserted into it: the gateway id `chatcmpl-gw-...` is the model's completion.

## 2. Image turns, oldest first

| row | time (UTC) | where | image payload | state |
|---|---|---|---|---|
| `chatcmpl-gw-f98653df52bb` | 2026-12-08T20:27:43Z | messages (deleted) | not stored (pre-image-column) | answered |
| `t-c9ddab9951751ae2e1` | 2026-12-09T03:08:59Z | live turns | 429,239 chars | turn-interrupted, 3 attempts |
| `t-e20548d934a6c5e9bd` | 2026-12-09T03:23:05Z | live turns | 375,295 chars | model-answer-empty, 8 rounds |
| `t-aee42eed1f42312082` | 2026-12-09T03:51:34Z | live turns | 375,295 chars | model-answer-empty, 8 rounds |

## 3. What changed between the 13:27 build and now

HEAD at 13:27 was `a223df2` (12-08 13:20 -0700). Now: `e6f8b5b` plus host-only page changes.
`git diff a223df2 e6f8b5b` on the server changes nothing in the image branch: `build_messages` still
emits `{"type":"image_url","image_url":{"url":"<data:image/jpeg;base64,...>"}}` at line 2054 today and
at line 1769 in `a223df2`. The only image-related change is that the same string now travels through
the `turns` table. The image path was not replaced.

## 4. Replay on the same binary, key, contract, store copy

* 375,295-char tub image, no history: done, 1,620-char answer, request 609,275 bytes.
* same image, live store as history: done, 988-char answer, request 624,503 bytes, about six minutes.
* 48 KB image: done, 1,908-char answer.
* 136 KB image (1280 px, q82): done, 2,771-char answer.

So the route works today. Tonight's three failures were the provider answering 200 with no text eight
times. And one turn cut by the restart storm, not a broken image branch.

## 5. The change

`web/app.js downscale()`: `limit` 1280 -> 1024 and JPEG quality 0.82 -> 0.75. That picture is about
56 KB for the tub frame. And it answered with a 2,353-char description of the tub under the live
history. Applied to the served page at `/srv/basement-chat/web/app.js` by a two-line sed. Before copy:
`probes/2026-12-09-app.js.host-before`, `probes/2026-12-09-app.js.live-before`. Served hash after:
`0f545fca71ce4a166b804cfd6229ff9db254aa03dbf7a4c845e043c481a43879`.

The 1024-image request capture after the change: `323,942` bytes, last message ends
`...{"type":"image_url","image_url":{"url":"data:image/jpeg;base64,.../2Q=="}}]}`.

The free route is still the slow part: with the store's history in the prompt a turn takes minutes.
The image part itself arrives in every capture.
