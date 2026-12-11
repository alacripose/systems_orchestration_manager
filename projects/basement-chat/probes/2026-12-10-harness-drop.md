# 2026-12-10 — the harness that drops the agent: what a turn is, who ends it, and the three powers removed

Every number here came from the live service on the Debian host (unit `popit-basement-chat`, port
8443) and from loopback instances started from the same binary. The scripts and the raw timelines are
kept beside this file (`receipts-2026-12-10/`); they were run from `/srv/basement-chat/incoming/`.

## 1. Who owns a turn

- `web/app.js:448` — `submitTurn` posts `{"text","turn"}` once and returns a turn id.
- `web/app.js:508` — `followTurn` reads `GET /api/turn/<id>` every 700 ms. It stops only when the row
  says `done` or `failed`, or after eight misses **when the turn was never acknowledged**. The socket
  is not the turn.
- `basement_chat_posix.cpp:3739-3752` (`handle_api_chat`) — stores the words, inserts the row
  `state='running'`, and starts `std::thread(turn_body, turn_id).detach()`. The request ends there.
- `basement_chat_posix.cpp:4176` (`turn_body`) — `TurnLease` admits one writer per turn; a second entry
  returns without writing.
- `basement_chat_posix.cpp:4264` — the model loop:
  `for (rounds = 1; rounds <= kRounds && !answered && !exhausted; ++rounds)`.

A turn can end in three places: `turn_settle(..., "done", ...)` at the end of `turn_body`, `turn_fail`
(`:3267`), or `turn_close_interrupted` at startup (`:3316`). A dropped turn is one of them: a failure
code, a row left `running` with no writer, or a `done` row whose text is not the work.

## 2. What the store already said before this pass (2026-12-10 20:24 UTC)

| code | turns |
|---|---|
| (none, `done`) | 52 |
| `model-response-unusable` | 30 |
| `model-answer-empty` | 8 |
| `model-response-empty` | 5 |
| `turn-round-budget` | 3 |
| `turn-interrupted` | 2 |

Of 54 `done` turns, **20 had no act at all**. Eight replies were an announced promise, and two were
nothing but the promise:

- `t-e55961d86ca78b0e76`, 78 chars: *"I'll start with the absent path so the genuine read failure is recorded first."*
- `t-1796775224-8443`, 71 chars: *"I'll read the machine's UTC clock, as the second of the three readings."*

Both were written by `if (nudges < 2 && announces) { … }`, falling through to `answered = true` and
`turn_write(..., "done")`: the harness ended a turn the model had not finished and stored the promise as
the answer.

## 3. Ten real turns on the binary that was running (`b9e8c2cc…`)

`drop-probe.sh 10 old10`, one owner session created by the probe (sign-up + Ed25519 key), a task that
needs three commands. Result: 10/10 rows `done`, **but six of the ten did no work**:

| turn | acts | stored reply |
|---|---|---|
| 1 | 3 | `` `date -u` printed …, `whoami` printed `root`, … `` (a real answer) |
| 2 | 0 | "Sending \`date -u\` as the first call." |
| 3 | 0 | "[act] sh exit 0 :: date -u :: sha256:…" |
| 5 | 0 | "[act] sh exit 0 :: pwd :: sha256:…\ /srv/basement-chat" |
| 6 | 0 | "[act] sh exit 0 :: date -u :: …" |
| 7 | 0 | "`date -u` came back; `whoami` is the second call." |
| 8 | 0 | "[act] sh exit 0 :: whoami :: sha256:… root" |
| 9 | 0 | "[act] sh exit 0 :: pwd :: …" |

That is the drop Ala sees: the turn ends, the row says finished, the agent stops mid-task. The cause is
in the loop, not in the provider:

- `basement_chat_posix.cpp:4553` — a text-only round **is** the final answer. The only defence is a
  phrase list (`i'll `, `let me `, `next i`, …) with two nudges; "Sending `date -u` as the first call."
  matches none of them and closed the turn.
- `basement_chat_posix.cpp:4504-4512` — one tool call per message: a second call in the same message was
  answered *"not run: one tool call per message"*. A three-command request therefore cost three rounds,
  and the model filled the gap between them with sentences that then became the answer.

## 4. Causes checked and ruled out, each with its measurement

**Provider capacity / 503 / dropped long response — ruled out.**
`provider-probe.sh 10` direct to `api.tokenrouter.com`, same model, `stream:true`: 10/10 `200`, first
byte 0.67–3.02 s, total 1.82–6.16 s, every body ended `data: [DONE]`, every `finish_reason` `stop`.

**Client timeout shorter than real latency — ruled out.** `SO_RCVTIMEO` is 240 s (`:2110-2114`), 79×
the slowest first byte measured. No change made: no measurement asks for a different number.

**SSE or socket close — ruled out as a turn ender.** Each round is its own TLS connection with
`Connection: close`; the turn is on its own thread, and a cut body keeps the model's own words
(`code="stream-cut"`).

**A cancel path that writes a stop message nobody asked for — ruled out.** There is no cancel route for
a turn: `POST /api/turn/<id>/steer` records an instruction and refuses to create work
(`turn-not-running`). Stop-shaped text from the desktop harness is refused at the door
(`/api/collab`, `stop-instruction-refused`) and harness-origin rows are not replayed into a turn
(`turn_body`, `origin == "harness"` skipped).

**Session or auth expiring mid-turn — ruled out for these runs.** Every turn carried a live owner
session and an Ed25519 signature; a stale cookie answers `401 desk-signin-required` at the door, before a
turn exists.

**A process restart under the turn — ruled out for these runs.** `NRestarts=0` and
`ExecMainStartTimestamp` unchanged from 05:56:53 to the deliberate install at 20:34:50, then 20:43:32.

**The browser tab or service worker losing the stream — not exercised.** These runs are the page's own
signed requests, followed through `/api/turn/<id>`; no browser was opened in this pass.

**The round budget — a real ender, reproduced old vs new.** `BASEMENT_CHAT_ROUNDS=3`, same five-command
task, two binaries:

| build | 1 | 2 | 3 |
|---|---|---|---|
| `bb.old` `b9e8c2cc…` | failed `turn-round-budget` | failed `turn-round-budget` | done |
| `bb.fixed` | done | done | done |

The old binary threw the work away at the budget; the built one spends the last round with `tools:[]` and
a closing instruction, so the turn ends with what it did.

## 5. The three powers removed at the source

1. **A promise is not the work.** `basement_chat_posix.cpp:4558` — a text-only round from a turn
   that has not performed an act is a pre-call statement, not an answer: the model is told once, plainly
   ("Do not describe a call you are about to make: make it"), and the turn continues. The second
   text-only round is taken as its answer, because a harness cannot hold a turn open against a model
   that has been told and answered. A turn that has already acted keeps the old phrase nudge.
2. **Every call in a message runs.** `:4504` — the `not run: one tool call per message` refusal is gone;
   each call gets its own event, its own act row and its own tool result. This is what made the
   narrating turn: the model was forced to spend a round per command and narrated between them.
   Measured before the change (round budget 3): replies such as "step-3 printed; continuing with step-4."
   After the change, the same task's replies reported the acts that happened ("I ran \`echo step-1\` and
   \`echo step-2\` this turn").
3. **The end of a turn cannot be lost.** `turn_write` now returns whether the store accepted the write;
   `turn_settle` retries it 40 times at 250 ms and prints `turn <id> could not be settled` if it never
   lands. Measured reason: an external reader answered `database is locked` at 20:24 while a turn was
   streaming, and the old code discarded that result — the recorded way a row stayed `running` with no
   writer through two restarts (`:3296`).

## 6. Ten turns on the installed service (`b3a5b2c1…`, 8443, 20:43:32 UTC)

`drop-probe.sh 10 final10`. 10/10 `done`, no failure code, 9.4 s to 24.1 s each, every row carrying one
`sh` act whose result holds the three outputs the reply names:

```
454 | t-probe-final10-1-… | sh | held | {"command": "date -u ; whoami ; pwd"} |
      Thu Dec 10 20:44:00 UTC 2026 root /srv/basement-chat
```

Reply, stored as the answer: "`date -u` printed `Thu Dec 10 20:44:00 UTC 2026`, `whoami` printed `root`,
and `pwd` printed `/srv/basement-chat`." The act's own result is the same text, so the answer reports
work that happened.

## 7. What is not done

- The page was not driven in a browser in this pass (§8 drives it; this line is kept as what that pass
  measured).
- The 240 s read timeout and `max_tokens:1200` were not changed: the longest stored answer is 1,879
  characters and every measured `finish_reason` was `stop`, so no measurement asks for a different value.
- The `announces` phrase list is still there for turns that have acted. It is a heuristic and it stays
  one; this pass only removed its power to close a turn that did nothing.
- The older failure codes (`model-response-unusable`, 30 turns before 05:56) belong to the streaming body
  reader. The whole-body capture that fixes them is in the source and in the binary now; it was not
  reproduced on the old binary in this pass. §9 answers it for the new build.

## 8. The page in a real browser, ten times (2026-12-10 23:52–23:58 UTC)

This is the page Ala uses, driven the way he uses it. A real Chromium window (`--headless=new`, the same
engine, 430×900) sits on the Debian host and is driven over CDP. Each message is typed into `#text` with
`Input.insertText` and sent with a real Enter key event. The account is made by filling the page's own
sign-up form and clicking its button, so the page's own Ed25519 key binds before the first turn;
`/api/me` then answers `200 {"username":"page-probe-…","role":"owner"}`.

Scripts: `2026-12-10-page-ten.mjs` (modes `ten`, `tabs`, `reload`, `diag`) and `2026-12-10-page-ten.sh`.
Raw readings and shots: `receipts-2026-12-10/page/`.

Ten messages, typed and sent in a row, no reload between them:

| # | what the page showed as the answer | ms | turn row | act row |
|---|---|---|---|---|
| 1 | echo page-turn-1 printed page-turn-1. | 13.8 s | `t-fbeb8db0ae596ee9db` done | `sh` held, `echo page-turn-1` → `page-turn-1` |
| 2 | echo page-turn-2 printed page-turn-2. | 13.0 s | `t-4d3c95f8d7917733c6` done | `sh` held, `echo page-turn-2` → `page-turn-2` |
| 3 | echo page-turn-3 printed page-turn-3. | 9.1 s | `t-ad0e037d31e1821e07` done | `sh` held, `echo page-turn-3` → `page-turn-3` |
| 4 | echo page-turn-4 printed page-turn-4. | 15.2 s | `t-7dbda9779398f06390` done | `sh` held, `echo page-turn-4` → `page-turn-4` |
| 5 | echo page-turn-5 printed page-turn-5. | 16.1 s | `t-9c4fa798b8452d27c3` done | `sh` held, `echo page-turn-5` → `page-turn-5` |
| 6 | echo page-turn-6 printed page-turn-6. | 18.5 s | `t-de30ea0656a923fe60` done | `sh` held, `echo page-turn-6` → `page-turn-6` |
| 7 | The command echo page-turn-7 printed page-turn-7. | 20.9 s | `t-df95241d6573dd464a` done | `sh` held, `echo page-turn-7` → `page-turn-7` |
| 8 | echo page-turn-8 printed page-turn-8. | 10.3 s | `t-4a66c78ddbe18a9458` done | `sh` held, `echo page-turn-8` → `page-turn-8` |
| 9 | echo page-turn-9 printed page-turn-9. | 8.9 s | `t-31d29599595fd6e07f` done | `sh` held, `echo page-turn-9` → `page-turn-9` |
| 10 | echo page-turn-10 printed page-turn-10. | 11.3 s | `t-f3b6c9ada620dd0e5d` done | `sh` held, `echo page-turn-10` → `page-turn-10` |

The page text above is the words in the answer bubble. The bubble also carries a stamp (`deepseek/… ·
11:53 PM`), which is the model and the time, not the answer. Each of the ten rows: `state=done`, no code,
`attempts=1`, and one assistant message row whose content is the same words with the markdown backticks
the page renders as `<code>`. Every turn ended the same way in the page: the busy line went away, Send
came back enabled, and the newest answer row was new text.

Ten of ten: `endedVisibly: 10`, `pageMatchesStore: 10`, `actRows: 10`, `anomalies: 0`. The slowest turn
was 20.9 s and the fastest 8.9 s.

Shots: `page-ten-1.png`, `page-ten-5.png`, `page-ten-10.png`, `tabs-a-after-reload.png`,
`tabs-b-second-tab.png`, `reload-mid-turn.png`.

### What the page shows while a turn runs

Read from the page itself, mid-turn: the state line says `generating`, `#busy` is visible and says
**waiting for the model**, Send says **Thinking** and is disabled, the user row is already in the log and
the log grows by one row. The act's opening sentence is painted as it arrives, and the answer is painted
while it is written, in a separate `article.msg.assistant.live` node that is replaced by the stored row
when the turn ends. Eight of the ten runs caught that live text being painted; in the other two the
answer arrived between two samples 300 ms apart.

### The stream the page uses, end to end

`sendText` posts once to `/api/turn` and gets a turn id. `followTurn` (`web/app.js:511`) then reads
`GET /api/turn/<id>` every 700 ms, and paints the act rows from `GET /api/events?after=<seq>&turn=<id>`
(`web/app.js:291`). When the row says `done`, the page paints `bubble('assistant', row.reply, …)` and
re-reads the history. The answer never depends on a socket held open: the row is the answer, and the page
is a reader of it. This is why a dropped connection does not drop the turn.

### The service worker cannot cut it, and did not

`web/sw.js:34` returns early for every non-GET request and `web/sw.js:37` for any path under `/api/`, so it
never touches a turn. Measured in the same runs: `navigator.serviceWorker.controller` was true on the page before, during
and after the turns, and all ten turns finished with the service worker in control.

### A second tab, and a reload in the middle of a turn

Tab A ran a turn with a 12 s command. Then a second tab was opened, and tab A was reloaded while the turn
was still running.

- Tab A, mid-turn: `generating`, busy line shown, Send `Thinking`.
- Tab B, on open: it read the history, painted the same conversation, then joined the running turn. Both
tabs ended on the same answer: *The command `sleep 12 ; echo tab-test` printed `tab-test`.*
- Tab A, reload mid-turn, sampled every 150 ms: `reading account` at 166 ms, `reading history` at 320 ms,
the conversation painted at 552 ms, and the running turn joined at **706 ms** (busy line back, Send
`Thinking`). The answer then arrived in the new document. It was *"the call returned after the wait
without the connection dropping"*, and the act row is `sh` held `sleep 9 ; echo reload-test` →
`reload-test`.
- One measured window: between 552 ms and 706 ms the page shows the conversation, Send is enabled and no
busy line is shown, while the turn is still running. That is **154 ms**. A message typed in it would be
sent as a new turn rather than kept as a correction, because `sendText` checks `busy` before it decides.
It is small and it is not fixed in this pass.

## 9. Can the new build still write `model-response-unusable`?

**The path that wrote those 30 rows is closed. A narrower one remains, and it needs a provider answer that
cannot be read twice.**

- What the 30 rows were: every one (2026-12-08T22:16:08 to 2026-12-10T05:52:37) starts its detail with
  `body starts: {"id":"chatcmpl-gw-…","choices":[{"message":{"content":…` at status **200**. That is a
  whole JSON reply to a stream request. 0 of them were a 5xx or a 429.
- Why they were written: the reader looked for SSE `data:` frames, found none, and handed nothing up. The
  turn then fell through to the unusable branch on a message that was complete.
- Where that is fixed, in the installed source: `server/posix/basement_chat_posix.cpp:2326-2333` —
  `if (status == 200 && !saw_data) body = trim(whole);`. The bytes go to the normal parser.
- Where the code text still is, and whether it can fire:
  - `:4627` `} else if (!detail.empty()) {` → a provider answer that is not admitted, with a detail
    string. This is a 4xx/5xx after the admission retry, for example a refusal.
  - `:4631` `} else {` → a status the reader could not turn into a message and no detail, i.e. a 200
    whose body has no usable choice, twice, after the retry.
  Both are reachable in principle. Neither fired once since the install: **38 turns** from
  20:43:43 to 23:58:08, **38 done**, **0 `model-response-unusable`**, 0 of any failure code, with
  `NRestarts=0` and the same process from 20:43:32.
- For the record, the older codes: `model-answer-empty` 8, `model-response-empty` 5,
  `turn-round-budget` 3, `turn-interrupted` 2 — all before the install; none since.
