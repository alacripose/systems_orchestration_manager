# The feeling instruction and the one-call limit: what I removed

Ticket: `tickets/BASEMENT-0004.md`. All paths are under `projects/basement-chat`.

## 1. How the wheel state really works

| Part | Where | What it is |
|---|---|---|
| the vocabulary | `server/posix/basement_chat_posix.cpp:2713` `static const WheelLabel kWheel[] = {` | 79 labels in 6 families, with the family colour. The comment above it says: "The wheel exactly as agent/wheel.py defines it: 6 families, 6 secondaries each, one tertiary per secondary, with the family colour sampled there." |
| the lookup | `:2746` `static bool wheel_lookup(const std::string& label, std::string& primary, std::string& hex)` | returns the family and the colour for one label. And false for a word outside the table |
| the fields | `:1383` `... civilian TEXT, feeling TEXT, feeling_family TEXT,` and `:1384` `feeling_end TEXT, feeling_end_family TEXT, ...` | four columns on `events`, added to a live database at `:1427` to `:1430` |
| the row writer | `:2777` `static void store_tool_act(...)` | one shape for every tool row: `label (family) · record` |
| the event writer | `:3470` `const std::string label = "undeclared";` and `:3471` `const std::string family = "no wheel state declared";` | the event records a state, and records `undeclared` when it has none |
| the route | `:3612` `"\",\"feeling_family\":\"" + json_escape(column_text(q, 22)) +` | sends the fields to the page |
| the display | `web/app.js:304` `const feeling = event.feeling ? ' · feeling: ' + event.feeling + ' (' + (event.feeling_family \|\| '') + ')' : '';` | draws the state as its own field on the tool bubble, at `:313` and `:318` |

So the harness holds the state as a field on the event, and the page prints that field. The state the page shows today is `undeclared (no wheel state declared)`, because no call declares one.

## 2. What I removed, quoted

From `kToolPreamble`, in commit `2317721`: the sentence

> Make one tool call per message so that every call has its own sentence.

The sentence before it and the one after it stay. The text now reads "before you call another tool or answer. The harness shows those sentences and plays one chime for each call."

From `kStateRule`, all of this, in commit `2317721`:

> Begin every sentence that comes before a tool call with one state in square brackets, chosen by you for that call, for example [Anxious]. Begin the sentence after a result the same way. Use only these labels: Mad (Hurt, Hostile, Angry, Rage, Hateful, Critical); Scared (Rejected, Confused, Helpless, Submissive, Insecure, Anxious); Joyful (Excited, Sexy, Energetic, Playful, Creative, Aware); Powerful (Faithful, Important, Hopeful, Appreciated, Respected, Proud); Peaceful (Content, Thoughtful, Intimate, Loving, Trusting, Nurturing); Sad (Guilty, Ashamed, Depressed, Lonely, Bored, Sleepy). Each secondary has one tertiary, so the secondary is enough. A word outside that list is not recorded as your state. Make one tool call per message: a second call in the same message is not run.

`kStateRule` now carries the name line only:

> Your name is your own: you may choose it and change it. You chose Marlowe.

The bracket parser, in commit `2317721`, deleted whole:

```
static std::string take_state(const std::string& text, std::string& prose) {
    const std::string body = strip_think(text);
    prose = body;
    if (body.size() < 3 || body[0] != '[') return "";
    const size_t close = body.find(']');
    if (close == std::string::npos || close > 24) return "";
    const std::string label = trim(body.substr(1, close - 1));
    std::string primary, hex;
    if (!wheel_lookup(label, primary, hex)) return "";
    size_t at = close + 1;
    while (at < body.size() && (body[at] == ' ' || body[at] == '\n' || body[at] == '\t')) ++at;
    prose = strip_think(trim(body.substr(at)));
    return label;
}
```

Its comment also went, including the line "Nothing maps an exit code to a feeling."

## 3. The code change

| Site | Before | After |
|---|---|---|
| `event_begin` `:3470` | `take_state(pre, prose)`, then a label and a family from the wheel | `const std::string prose = strip_think(pre);`, label `undeclared`, family `no wheel state declared` |
| `event_prose` `:3516` | read a state from the sentence after a result and wrote `feeling_end`, `feeling_end_family` | writes `post` only, with the think tag removed |
| the final round with tools withheld | stripped a leading state from the answer | keeps the answer whole |
| the round's own sentence | `take_state(raw_said, said_text)` and `call_state` on the row | `strip_think(raw_said)`, and the row carries no state |
| the final answer | stripped a leading state, wrote it to every open event | keeps the words whole |
| `store_tool_act` callers | passed the parsed label | pass an empty state |

No rule, no limit and no mapping took their place. The wheel table, the lookup, the four fields and the page display stay. And the state they show is the state the event carries.

Compile check: `g++ (Debian 14.2.0-19) 14.2.0`, `-O2 -std=c++17 -Wall`, on the live Debian host in `/tmp` only, then deleted. Exit 0. Two warnings, both older than this change: `deepseek_call` and `append_file` are defined and not used. No warning names a site this change touched.

## 4. The call loop after the change

The code never limited the round to one call. It runs every call in the message:

`server/posix/basement_chat_posix.cpp:4450`

```c
for (const Jv& call : calls->a) {
```

The comment at `:4459` records why: "Every call the model asked for runs. And every call gets its own result message. Refusing the second and later calls was measured on 2026-12-10 as the cause of the narrating turn: a request for three commands was answered \"Sending `date -u` as the first call.\" and the turn closed with one act out of three..."

Commit `42bfb18` on 2026-12-10 removed the refusal from the code. The two sentences in the prompt were the last place the limit remained, and both are gone now. A second call in one message runs, and each call gets its own event and its own tool message.

## 5. Records

| Row | Digest | Signers |
|---|---|---|
| `logs/authority/2026-12-11-feeling-instruction-invented.jsonl` | `blake3:73825246aa5359a22a821bcf4010e5264efec5adeb5a6b494be4197bed5b2765` | `948e6358…` and `accc01dd…` |
| `logs/authority/2026-12-11-one-call-limit-unsigned.jsonl` | `blake3:4a9b7fe9ac6f5608f2873156987e02215bd76fe366120ad46979120b87b4c2cf` | `948e6358…` and `accc01dd…` |

Both writes ran through `devkit-example prove-write` with ticket `BASEMENT-0004` and the digest of `AGENTS.md` read in the same act, `blake3:ff9144c4b0adc28cc1aeed44eeca47f3533b143e346366d639c1502298a2b66a`. Each receipt says "signed by 2 distinct keys".

## 6. What I did not touch

- The name line, as the owner ruled it.
- The wheel table, the fields and the page display.
- The Debian copy. Nothing is deployed. `/srv/basement-chat` still carries the old prompt, the bracket rule and both one-call sentences, at `sha256:b64eaf553d2a12f78bbafa16558224f5f3e0a84531d5f7af8086e91bca63e273`.
