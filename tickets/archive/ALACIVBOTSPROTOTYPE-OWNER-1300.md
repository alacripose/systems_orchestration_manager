# ALACIVBOTSPROTOTYPE-OWNER-1300: This audit identifies three separate problems, and I would keep them separate rather than let th

Status: open. Planning ticket for an owner turn that the family session archive held and
the family registers did not.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `ALACIVBOTSPROTOTYPE-OWNER-1300`, `C:\Users\ala\Documents\ala_civ_bots_prototype` |
| 2. Owner instruction | the row `ALACIVBOTSPROTOTYPE-OWNER-1300` `owner_verbatim` field, byte for byte |
| 3. Governing clause | contract clauses 3, 16, 17, 41 and 45 |
| 4. Exact objective | keep this owner turn durable and actionable: carry its words, its session and its turn |
| 5. Scope | the turn's own project; no other project is widened by this ticket |
| 6. Acceptance gate | the authority row exists with this ticket id, a source, a date and two signatures |
| 7. Evidence | store `ala_civ_bots_prototype-c05b5a56-36bb-4cd9-a2a3-8c253d5dc94a`, thread `46be5101-cc60-4196-ae9e-fb934b6295e2`, turn `seq 52`, at `2026-10-31T22:16:28Z` |

## The owner turn, in full

```
This audit identifies three separate problems, and I would keep them separate rather than let the development agent bundle them into another large testing project.

The most important finding is that the human interaction feature is implemented as a code path, but it has not been demonstrated with a real human client. The green test suite does not establish that the experience actually works.
1. What the audit establishes
Area	Actual status
Fake-player embodiment	Verified
Agent-to-agent structured handoff	Verified
Chest-backed transfer	Verified
Human participant joining runServer	Code path only
Agent speaking to a human through chat	Code path only
Human giving an agent a task through chat	Not demonstrated
Agent-to-agent conversations visible in ordinary chat	Not established
Persistent development server across tests	Not implemented
Human interference with tests	Not demonstrated
Observer/isolation machinery	Dead code remains

There is an especially important distinction concerning chat.

The MessageBus proves that agents can exchange structured messages. HumanChannel apparently provides an output path into a human player's chat window. Neither proves that you can watch the agents having conversations with each other through ordinary Minecraft chat.

Those are separate requirements.
2. The immediate human test is the right next step
The audit's recommended /ensouled humanprobe test is worthwhile. It should establish whether:
1. You can join the actual development server.
2. Ash recognizes you as a nearby human participant.
3. Ash forms a human-directed request.
4. Ash actually sends a visible chat message.
5. You can drop the requested items.
6. Ash collects them through ordinary world interactions.
7. Ash deposits them into the intended chest.
8. The resulting inventory changes and social evidence are visible through /ensouled inspect|evidence Ash.
However, there is a problem with the current utility competition: the peer request scores 500 while the human request scores 450.

I would not silently increase the human request's score to make the test pass. Instead, make the test scenario deterministic by ensuring Ash has no competing requests, or provide an explicit human-directed work ticket. Preserve the agent's ability to decline a request for a legitimate reason.

Also, this test demonstrates a bot asking a human for resources. It does not establish that you can type a message to a bot and have it understand and respond.
3. The persistent server directive has not been implemented
This is the other major regression against your intended workflow.

The current setup still:
- Launches its own server per probe.
- Uses disposable worlds.
- Deletes run/world.
- Uses port 25579.
- Requires a new connection for separate runs.
I would preserve these clean-world tests as an isolated CI mode. They're valuable for deterministic regression testing.

But the development workflow needs a second mode that attaches to an already-running server.
Required development workflow
One persistent Minecraft server


Human developer remains connected

Agent clients remain connected

Test runner attaches to the existing server

Test fixtures are reset individually, not by deleting the world

Tests finish without terminating the server or disconnecting you.
4. Remove the misleading participant machinery
The audit also found a meaningful amount of dead code.

ObserverMode, FixtureProtection, and the strict-isolation machinery should not remain as if they're implemented security or testing features when they have no active callers.

The old README and implementation-status claims should be corrected, especially the claim that an in-process observer session demonstrated human participation.

I would not spend substantial time refactoring RequestFromHumanRoutine before the actual client test. Code deduplication is secondary to proving the requested behavior.
5. The next work should have three explicit deliverables
I'd give the agent this priority order:

HUM-01 — Real human interaction verification

Run /ensouled humanprobe with an actual Minecraft client. Record the visible chat, the interaction, and the evidence output. Document the exact working procedure.

CHAT-01 — Visible agent-to-agent communication

Make agent-to-agent messages appear in your ordinary Minecraft chat. The recipient must actually receive the message through the communication system, not merely have a log entry generated for it.

DEV-01 — Persistent development server

Allow self-tests and integration tests to attach to the running development server. Preserve disposable clean-world testing as a separate workflow, not the only workflow.

One additional requirement: your own ordinary player account must remain a real participant. You should be able to interrupt the bots, move items, modify the world, give them new tasks, and observe how they respond. Human interference should be recorded as part of the simulation, not treated as contamination that invalidates the entire world.

My assessment: the implementation is progressing, but its current verification system is still more capable of proving that isolated agent routines work than proving that you can actually live alongside the agents in a shared Minecraft world.

That is the boundary the next development cycle needs to cross.
```

## What this ticket asks for

Read the turn, decide whether its work already exists in the project, and land what is
missing under this ticket. The ticket is not proof the work is done. It is proof the turn
is not forgotten.
