# OPENLOCK-OWNER-1214: Remove the wish/game checks and taskbar motion (our shell may not animate tabs if no tabs; the d

Status: open. Planning ticket for an owner turn that the family session archive held and
the family registers did not.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `OPENLOCK-OWNER-1214`, `C:\Users\ala\Documents\openlock` |
| 2. Owner instruction | the row `OPENLOCK-OWNER-1214` `owner_verbatim` field, byte for byte |
| 3. Governing clause | contract clauses 3, 16, 17, 41 and 45 |
| 4. Exact objective | keep this owner turn durable and actionable: carry its words, its session and its turn |
| 5. Scope | the turn's own project; no other project is widened by this ticket |
| 6. Acceptance gate | the authority row exists with this ticket id, a source, a date and two signatures |
| 7. Evidence | store `openlock-498018e2-5cb9-4a2f-bf0b-dd9fad67b4d5`, thread `111fa590-6774-434e-9216-86eb2594d4b7`, turn `seq 1004`, at `2026-10-31T07:29:20Z` |

## The owner turn, in full

```
Remove the wish/game checks and taskbar motion (our shell may not animate tabs if no tabs; the dashboard window is open, no tabs). The taskbar motion check would fail with no tabs. Remove.
Remove envelope checks (no envelopes data).
Keep the frame geometry checks (title, controls, grips) — good, they verify the real shell. Our axis frame should have 4 controls and 4 grips. The OpenlockStream window has controls? It sets layout/behavior, and openWindow creates controls based on the window's controls? The OpenlockStream function creates a win object but doesn't set controls; it sets layout and behavior. Does openWindow add default controls? The SHELL data windows have controls arrays? Let's check. openWindow likely builds controls from win.controls or from layout. If OpenlockStream omits controls, the frame may have fewer than 4, and the measurement fails. We can pass a window object? OpenlockStream creates its own. We could add controls to the created window by editing the forked OpenlockStream (a fork change) to include the standard controls. That's a legitimate fork improvement: streamed windows get the same controls as package windows. The upstream OpenlockStream sets layout and behavior but not controls; maybe openWindow defaults. Check openWindow controls logic. Search win.controls.
 see you're starting to decide the shape of it again instead of asking me
```

## What this ticket asks for

Read the turn, decide whether its work already exists in the project, and land what is
missing under this ticket. The ticket is not proof the work is done. It is proof the turn
is not forgotten.
