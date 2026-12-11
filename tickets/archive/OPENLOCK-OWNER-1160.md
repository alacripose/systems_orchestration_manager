# OPENLOCK-OWNER-1160: Parity FAIL, with install/live absent and three dev trees drifting. Note the game-stream marker 

Status: open. Planning ticket for an owner turn that the family session archive held and
the family registers did not.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `OPENLOCK-OWNER-1160`, `C:\Users\ala\Documents\openlock` |
| 2. Owner instruction | the row `OPENLOCK-OWNER-1160` `owner_verbatim` field, byte for byte |
| 3. Governing clause | contract clauses 3, 16, 17, 41 and 45 |
| 4. Exact objective | keep this owner turn durable and actionable: carry its words, its session and its turn |
| 5. Scope | the turn's own project; no other project is widened by this ticket |
| 6. Acceptance gate | the authority row exists with this ticket id, a source, a date and two signatures |
| 7. Evidence | store `openlock-498018e2-5cb9-4a2f-bf0b-dd9fad67b4d5`, thread `111fa590-6774-434e-9216-86eb2594d4b7`, turn `seq 923`, at `2026-10-30T05:41:24Z` |

## The owner turn, in full

```
Parity FAIL, with install/live absent and three dev trees drifting. Note the game-stream marker is still required; the regenerated data doesn't affect that (it's in the shell script).

Wait: the regenerated data has sourceDigest a344f93873f1 (build.sourceDigest), and parity's current worktree digest is also a344f93873f1? The drift lines say current worktree a344f93873f1. Interesting: source_digest() = a344f..., and the data's build.sourceDigest matches because read_build reads the worktree digest? It bakes the digest into data. So the generated data is current. Good.

But parity's install cell says "the shell data carries no source digest" for installed (old) — fine.

Now, the user's latest: "why not actually regenerate when there are loose session work that we need to make sure is verified through the chain?" — done: regenerated the shell data (existing artifact), surface and chain rerun; parity now measures the current digest.

Do I need to also rebuild/install dev trees? The rule says they can't drift, and parity refuses. Rebuilding CSDK10 trees is heavy and touches game trees (the mission says do not rebuild/install into any game tree). So no.

"The point of adding these refusals is so this thinking ends here and so you will rebuild the shell for every version it calls for in whatever game in dev grade it's installed in"
```

## What this ticket asks for

Read the turn, decide whether its work already exists in the project, and land what is
missing under this ticket. The ticket is not proof the work is done. It is proof the turn
is not forgotten.
