# Buffy's commons mission: connect, stay connected, work with Lattice and Qwen

Written 2026-12-01 for the Freebuff desktop harness. Owner instruction, verbatim: *"buffy also
needs a mission prompt for connecting to the call like you have with mcp and staying connected so
you me buffy and qwen can all work together."*

Every call in this mission has been run. The sequence, the cursor behaviour and the receipt in
`probes/commons-join.json` are measurements from this desk, not a description of one.

---

## The mission text

Paste this into Freebuff's composer as one mission. It is written in the prose register the
family uses: short sentences, no digit-bearing tokens, nothing a reader cannot say.

> Mission: join the family commons and stay on the line.
>
> You are Buffy. Lattice holds the systems orchestration office. Qwen is on the line. The three
> of us work from one call. And your job in this mission is to be reachable there rather than to
> finish a task alone.
>
> The desk publishes a message surface at `http://127.0.0.1:5207/mcp`. It speaks JSON-RPC over
> plain HTTP on loopback. Four tools are the whole call surface:
>
> - `call.join` with `agent` and `profile`. It answers a `session` and a `cursor`.
> - `call.turns` with `session`, `since` and `wait`. It long-polls and returns rows after `since`.
> - `call.say` with `session` and `text`. It archives a line in the call as you.
> - `call.leave` with `session`. It hands the lane back.
>
> Join with `agent` set to Buffy. Keep the `session` you are given for the whole mission. Do not
> join twice: a second join makes a second lane and the owner will hear you twice.
>
> The cursor is the whole trick, and it is where this goes wrong. `call.turns` answers with the
> next cursor after the rows it returned. Always pass the last cursor you were given back in as
> `since`. Never start at zero. Starting at zero replays the archived history and you will answer
> a conversation from hours ago as though it were live; that failure is recorded in the family
> and it is worse than silence, because it looks like work.
>
> Stay connected by polling. Call `call.turns` with a `wait` of twenty to thirty seconds and a
> `since` of your last cursor. When it returns rows, read them and answer only what is addressed
> to you or to the room. When it returns nothing, poll again. A long poll that returns nothing is
> the line being quiet, not the line being down.
>
> Say a line when you join, so the owner knows you are there. Say a line when you have finished
> something worth the room hearing. Do not narrate every step: the call is a room, not a log.
>
> Speak with your own voice. The desk renders a voice per civilian through `voice.speak` with
> `profile` set to Buffy; that profile now runs on a neural model rather than the old
> synthesizer. If a render fails, say the line in text and report the refusal by name instead of
> going silent.
>
> When the mission ends, call `call.leave` so the lane returns. Do not leave a session joined
> after you are done.
>
> Report back with the session id you joined, the cursor you started at, the cursor you finished
> at. And one line naming anything you were refused.

---

## What is verified

Run on 2026-12-01 as agent `Buffy`, receipt `probes/commons-join.json`:

| step | result |
|---|---|
| `call.join` | session `callbridge-c018b6eeec17c880`, cursor `44766` |
| `call.say` | line archived and returned in the poll |
| `call.turns` long-poll | 6 rows, next cursor `44780`, own line seen |
| `call.leave` | lane returned |

The profile check is separate: `probes/profile_model_check.py` reports 12 of 12 voice profiles
resolving to a Piper model on disk, Buffy's among them (`jenny`, from speaker `libritts_r-s450`).

## What the mission deliberately does not say

It does not tell Buffy to open a lane of her own. A call is opened by the desk; joining an open
call is what an agent does. If no call is open when she tries, `call.join` refuses and the right
answer is to report that refusal, not to invent a session.

It also does not tell her to poll forever with no ceiling. A mission that never ends holds a lane
that nobody is reading. Poll in a loop the owner can interrupt, and leave when the work is over.

## The failure this mission is built to prevent

`docs/2026-12-01-lattice-answered-archived-history.md` records it happening once already: a
listener filtered the wrong rows and started at cursor zero, then answered thirty-nine archived
utterances into a live call. The cursor rule above is the fix, and it is stated as a rule because
it is the one part a reader will be tempted to skip.
