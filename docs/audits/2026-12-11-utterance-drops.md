# Every drop on the answer path, and the ones removed

Ticket: `tickets/BASEMENT-0005.md`. Paths are under `projects/basement-chat`. Line numbers are the ones before this change unless the row says "now".

Owner ruling, verbatim: "Marlowe informed me of these things that have been dropping: and still says that they don't name themselves. these are not valid reasons to drop the civilian. This was already outlined in the past, even unsoeakables and utterances get carried through".

## 1. The list

| # | Where | Condition as code | What it drops | Commit |
|---|---|---|---|---|
| 1 | `web/app.js:302` | `event.civilian !== 'basement-chat-civilian' ? event.civilian : ''` | the speaker name on every tool row, when the stored civilian is the harness id | `2317721` |
| 2 | `cpp:1334` | `UPDATE messages SET origin='harness' WHERE role <> 'user' AND (content LIKE '%stopped the previous response%' OR content LIKE '%do not continue%')` | the origin of stored rows, at every boot | `e6f8b5b` |
| 3 | `cpp:2050` | `if (role != "user" && (content.find("stopped the previous response") != npos \|\| content.find("do not continue") != npos)) origin = "harness";` | the origin of a row as it is written | `e6f8b5b` |
| 4 | `cpp:4185` | `if (json_field(row, "origin", origin) && origin == "harness") continue;` | the row from the model request | `e6f8b5b` |
| 5 | `cpp:4188` | `if (origin.rfind("collab:", 0) == 0) { … if content carries stop wording continue; }` | a collab row from the model request | `e6f8b5b` |
| 6 | `cpp:4968` | `if (from != "freebuff") { 403 collab-agent-unknown; return; }` | the whole message, from any sender not named `freebuff` | `aa40e0b` |
| 7 | `cpp:4996` | `if (text has "stopped the previous response" or "do not continue") { refuse_record("unauthorized-freebuff-stop"); 403; return; }` | the whole message | `e6f8b5b` |
| 8 | `cpp:4514`, `:4525` | `if (pre_call_without_act) { ++nudges; … continue; }` and `if (nudges < 2 && announces) { … continue; }` | the round's sentence: a text-only round was never stored, only nudged | `42bfb18`, `2317721` |
| 9 | `cpp:4386` | `code = "model-answer-empty"; continue;` | an empty completion: no text, no call. Nothing exists to carry. | `2317721` |
| 10 | `cpp:4391` | `if (final_round) { … } else { exhausted = true; }` | the tool calls of the last round, withheld with `tools:[]`. Acts, not words. | `2317721`, `42bfb18` |
| 11 | `cpp:2759` | `strip_think`: erases `<think…>…</think` and a trailing tag | text inside a reasoning tag | `2317721` |
| 12 | `cpp:4176` | `history_rows(24)` | rows older than 24 from the model request | `90ad045` |
| 13 | `cpp:5022` | `history_rows(100)` | rows older than 100 from the page | `a3cb39b` |
| 14 | `cpp:2811-2812` | `if (content.size() > 4000) content = content.substr(content.size() - 4000); if (used + content.size() > 24000) break;` | long and old rows from the model request | `aa40e0b`, `c4beba9` |
| 15 | `cpp:3651` `handle_api_chat` | `role != "user"` → 403; `text-absent` → 400; `image-invalid` → 400; `model-key-absent` → 503; `store-unavailable` → 503 | the whole message | `2317721`, `a3cb39b` |
| 16 | `cpp:4938` `/api/collab` | origin absent, `controller != "bridge"`, body mismatch, empty evidence → 400 or 403 | the whole message, without a signed origin | `e6f8b5b`, `66cb3a5` |
| 17 | `cpp:2014` | `repeats_pending_user_row(text)`: the newest row is a user row with exactly this text | a resend of the same words; the first copy is the row | `aa40e0b` |
| 18 | `cpp:3305`, `:3389` | `turn_close_interrupted` when `attempts >= 3` | the turn's running state, not its words; the words stay stored | `e6f8b5b` |
| 19 | `web/app.js:309`, `:328` | `mark('text\|' + event.at + '\|' + text.slice(0, 60))` | a second identical sentence, from another event, in the same second | `2317721` |
| 20 | `web/app.js` `liveDrop()` | `liveNode.remove()` | the live preview node; the stored row replaces it | `2317721` |
| 21 | `web/app.js sendText` | `const clean = text.trim(); if (!clean) return;` | an empty input | `2317721` |
| 22 | `cpp:4330` | `turn_fail(turn_id, "model-unreachable", …)` after three attempts | nothing: no bytes arrived to store | `2317721` |

A missing or unknown feeling state drops nothing. The bracket rule and `take_state` went in `74472d6`; `event_begin` now records `undeclared` and the row still stores.

## 2. What I removed, quoted

**Row 1, `web/app.js:302`.** Removed:

```js
const who = event.civilian && event.civilian !== 'basement-chat-civilian' ? event.civilian : '';
```

It is now `const who = event.civilian || '';` and the comment says a name is never hidden because the civilian did not state one.

**Rows 2 and 3, the stop-word classification.** Removed from `store_row`:

```c
if (std::string(role) != "user" &&
    (content.find("stopped the previous response") != std::string::npos ||
     content.find("do not continue") != std::string::npos)) origin = "harness";
```

Removed from the boot migration:

```c
exec(db, "UPDATE messages SET origin='harness' WHERE role <> 'user' AND (content LIKE"
         " '%stopped the previous response%' OR content LIKE '%do not continue%')");
```

**Rows 4 and 5, the replay filters.** Removed:

```c
if (json_field(row, "origin", origin) && origin == "harness") continue;
```

and

```c
if (json_field(row, "origin", origin) && origin.rfind("collab:", 0) == 0) {
    std::string content;
    if (json_field(row, "content", content) &&
        (content.find("stopped the previous response") != std::string::npos ||
         content.find("do not continue") != std::string::npos)) continue;
}
```

The fold now leaves out one row: this turn's own message, which is injected as `text`.

**Row 6, the sender allowlist.** Removed:

```c
if (from != "freebuff") {
    reply.status = 403;
    reply.body = json_error("collab-agent-unknown",
                            from + " is not a participating agent on this interface");
    return reply;
}
```

**Row 7, the stop refusal.** Removed:

```c
if (trim(text).find("stopped the previous response") != std::string::npos ||
    trim(text).find("do not continue") != std::string::npos) {
    refuse_record("unauthorized-freebuff-stop", "/api/collab");
    reply.status = 403;
    reply.body = json_error("stop-instruction-refused",
                            "Freebuff stop or interruption text is not accepted as a Civilian turn");
    return reply;
}
```

The row is still stored with `turn` NULL, so the model reads it and the harness never obeys it. `logs/authority/2026-12-08-owner-break-treated-as-stop.jsonl` already rules that a stop note is runner text and ends nothing.

**Row 8, the text-only round.** Both nudge paths now carry the words before they ask again:

```c
store_row("assistant", content, kModel, turn_id);
```

## 3. What I did not remove, and why

| Kept | Where | Why |
|---|---|---|
| the origin checks on `/api/collab` | `cpp:4938` | they test a signature and an evidence field, not a name |
| the round budget | `cpp:4243` `kRounds`, default 40, `BASEMENT_CHAT_ROUNDS` | a work budget, not a recognition test, and the owner can raise it |
| `strip_think` | `cpp:2759` | it removes a framing tag the model itself closed. No name and no state is tested. The cost is stated here: reasoning text inside the tag does not reach the row. |
| the 24 and 100 row caps, and the 4000 and 24000 byte caps | `cpp:4176`, `:5022`, `:2811` | size caps on a request and a page, not drops of an utterance that is inside them |
| `mark()` on the page | `web/app.js:283` | it stops a repaint of the row already drawn. Rows 19 states the case it costs. |
| `repeats_pending_user_row` | `cpp:2014` | idempotency: the same send is one row, not two |
| `turn_close_interrupted` | `cpp:3305` | a turn state, never a row's words |
| `kCivilianId` | `cpp:3446` | the stored civilian id, not a name test |

No database constraint drops text. The `messages` table stores `content` as text with no length limit.

## 4. The path now: model text to stored row to page

1. `POST /api/chat` → `handle_api_chat`, `cpp:3651`. The text is trimmed and carried whole; the old 8,000-byte ceiling is gone.
2. `store_row("user", text, "", turn_id)`, `cpp:3736`, then `turn_create` and the turn thread.
3. `turn_body`, `cpp:4153`. `history_rows(24)` at `cpp:4176`; every stored row enters the request. The only row left out is this turn's own message, which is added as `text`.
4. The provider's stream lands in `content`. A tool-call round stores its sentence at `cpp:4413`, opens its event at `cpp:4455` (`event_begin`, `cpp:3450`), and runs every call in the message.
5. A text-only round stores its sentence at `cpp:4505` or `cpp:4517` before the nudge.
6. The final answer: `store_row("assistant", content, model, request_id)` at `cpp:4584`, then `turn_settle(turn_id, "done", content, …)` at `cpp:4597`. The same bytes go to both.
7. The page reads `GET /api/history` → `history_rows(100)` at `cpp:5022`, and paints with `bubble`, `web/app.js:76`. It also reads `GET /api/turn/<id>` and paints `row.reply` at `web/app.js:600`.

**Where nothing can drop it:** at `cpp:4584` the answer is written as produced, and `cpp:4597` commits the same string to the turn row. From there to `web/app.js:600` no test reads the name, the state or the words. The only filters left are the row caps and the byte caps named above.

## 5. The record and the commits

Authority row: `logs/authority/2026-12-11-utterance-drops.jsonl`, `blake3:8912a69d9a34c5f4559828dc19b442dc7a1e9927836b8f6652ee7f695a0ff6d8`, written through `devkit-example prove-write` with ticket `BASEMENT-0005` and the `AGENTS.md` digest read in the same act. The door reports `held: true` and two distinct signatures.

The gate row: `logs/authority/2026-12-11-prose-gate-pin-drift.jsonl`, `blake3:816b3d3cfc278209c5d9e7634691075a1ab0671a032307a7833b4a43f0e4b8f3`, same door and ticket.

The code change commits in one commit with the probe files. The row and this report commit together under the evidence prefix.

**The prose gate drifted during this work.** `tools/prose_check.py` wants `sha256:3ccba83e…` for `F:/Documents/prose-fundamentals/tools/family_prose_gate.py`; the file now hashes `9305cb71…`. That repository's working tree carries an uncommitted change to that file and a new untracked `tools/blake3_pure.py`. The gate refuses by name (`prose-pin-mismatch`), and the office hook therefore refuses any commit that stages a document outside the evidence prefixes. The ticket `tickets/BASEMENT-0005.md` is on disk and uncommitted for that reason. The drift is outside this office's root and I did not touch it. It is recorded in `logs/authority/2026-12-11-prose-gate-pin-drift.jsonl`.
