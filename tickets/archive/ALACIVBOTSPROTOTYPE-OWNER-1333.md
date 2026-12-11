# ALACIVBOTSPROTOTYPE-OWNER-1333: all of this counts as handrolled compred to the prose logic output But is it still "handrolled p

Status: open. Planning ticket for an owner turn that the family session archive held and
the family registers did not.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `ALACIVBOTSPROTOTYPE-OWNER-1333`, `C:\Users\ala\Documents\ala_civ_bots_prototype` |
| 2. Owner instruction | the row `ALACIVBOTSPROTOTYPE-OWNER-1333` `owner_verbatim` field, byte for byte |
| 3. Governing clause | contract clauses 3, 16, 17, 41 and 45 |
| 4. Exact objective | keep this owner turn durable and actionable: carry its words, its session and its turn |
| 5. Scope | the turn's own project; no other project is widened by this ticket |
| 6. Acceptance gate | the authority row exists with this ticket id, a source, a date and two signatures |
| 7. Evidence | store `ala_civ_bots_prototype-c05b5a56-36bb-4cd9-a2a3-8c253d5dc94a`, thread `46be5101-cc60-4196-ae9e-fb934b6295e2`, turn `seq 138`, at `2026-11-01T02:26:18Z` |

## The owner turn, in full

```
all of this counts as handrolled compred to the prose logic output But is it still "handrolled prose"? The content words come from the game's own registry names and the being's numbers. I'll add word helpers: item display names from Minecraft registry (server side: Registry.ITEM.getId → path → "oak_log" → "oak log"). Position → "near the chest", "by the trees". Hmm, avoid inventing phrases; state facts: "I have one oak log", "I am down to twelve food", "the chest is empty".

Let me look at what data is available: view.countItem, inventory, needs.food, current skill, bodyPos, nearby peers/humans.

Minimal English realization with data:

RECORD: "I've got N oak log(s), and my food is at N of 20." — okay but "food is at N of 20" is game-y. Minecraft players say "I'm on 12 hunger". Fine: "I have one oak log and I'm on twelve food."
WHEN: "If you bring me three oak logs, I can build."
FORBID: "I won't ask you again for a while."
These are frames with slots; acceptable as grammar, and content (numbers/items) is the being's.

Now: multiple frames per verb so being chooses. Keep it small: Talk generates 2-3 candidate lines with different verbs, as now, but content in English.

Rest as need-driven: add fatigue to AgentMind (cognitive need derived from time awake; reset by rest; increase faster while executing). Rest candidate only when fatigue >= threshold; wander candidate when not. Need a WanderRoutine that walks to a nearby reachable position (using view.canReach / MotorCommand.MoveTo). Check how HarvestTreeRoutine issues MoveTo for a pattern.

World: normal generation.
```

## What this ticket asks for

Read the turn, decide whether its work already exists in the project, and land what is
missing under this ticket. The ticket is not proof the work is done. It is proof the turn
is not forgotten.
