# Retraction: the claim that the Basement Chat PWA records no name

Owner statement, verbatim: "Marlowe is the name the agent civilian on the basement pwa gave itself".

## What this withdraws

Two dated report lines said the PWA has no name.

1. `reports/fwca-001-a/README.md` line 60: "The page hides it, and the harness records no name: the preamble says so and the code does no more."
2. `reports/fwca-001-a/PROBE-REGISTER-2.md` lines 49 and 50: "It is not a name and the page prints no name at all: the row starts with the state the civilian declares. No code path captures a stated name, and the preamble now says so."

Both lines describe an invented rule, not a measurement.

## The invention and its source

A Buffy subagent wrote the rule during Basement Chat PWA work. It sat in `kStateRule`:

`projects/basement-chat/server/posix/basement_chat_posix.cpp:2698`

"This harness does not choose a name, does not change one, and does not record one from you."

The same sentence is in the kept live-file probe at `projects/basement-chat/probes/2026-12-10-live-basement_chat_posix.cpp:2695`.

The instrument of the removal is `projects/basement-chat/probes/ap-fb-bc-003/remove-chosen-name.sql`. Its comment says the harness chose a name, so the harness removes its choice from every row. It ran during the AP-FB-BC-003 pass on 2026-12-08 at 17:34 local, after `correct-percall-name.sql` at 17:21.

## What holds now

The live prompt says the name is the agent's own. It says the agent chose Marlowe.

A session may choose its own name.

The dated reports keep their bytes as evidence. This retraction carries the correction.

## The record

`logs/authority/2026-12-11-civilian-name-invented-by-a-subagent.jsonl`

Ticket: `tickets/BASEMENT-0002.md`.
