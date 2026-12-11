# The window comes from the ticket, 2026-12-11

**Agent:** Buffy, an orchestrating civilian. Ala is the owner and is not in this chat.
**Task, relayed:** derive the window from the ticket itself, refuse a caller's wider file, make `write`
and `replace` measure their own target, and report the two on their own.

## 0. Space, before the run

The evidence writes are text: five files, about 7 KB in total. F: had 4.6 GB free, so nothing was freed
and nothing of Ala's was deleted.

## 1. The window now comes from the ticket

| What | File and line |
|---|---|
| the gate every write arm calls | `orchestration-devkit/src/main.rs:38`, `fn window_gate` |
| `prove-write` calls it | `main.rs:755` |
| `write` calls it | `main.rs:831` |
| `replace` calls it | `main.rs:1022` |
| the rule itself | `orchestration-devkit/src/ratchet.rs:140`, `pub fn measure` |
| the ticket is read | `ratchet.rs:422`, `pub fn window_for` |
| the clause 17 table is parsed | `ratchet.rs:354`, `pub fn window_from_ticket_text` |
| a caller's file is compared to the ticket | `ratchet.rs:451`, `pub fn widening` |

`window_for` looks for `tickets/<id>.md`, then `tickets/archive/<id>.md`, and parses the clause 17
table **by what each row says, not by its number**. That matters: the 1,397 archive tickets label item
5 `Scope`, item 6 `Acceptance gate` and item 7 `Evidence`, while the contract labels them authorized
roots, permitted tools and source material. Matching by number would read an acceptance gate as a
permitted tool list.

A ticket with no clause 17 table, or no root, gives no window: the door answers `ticket-window-absent`
and no write is measured against a window that does not exist. One bootstrap is named: the write of
`tickets/<id>.md` itself, when that file does not exist yet, is measured by the clause 17 table in the
text being written. A ticket has to come into existence before it can be read.

Two real tickets were created this way, each under its own id:

- `tickets/RATCHET-0002.md` — root `F:/Documents/systems_orchestration_manager`, tools
  `prove-write`, `write`, `replace`, `read_file`, `verify`, `git`.
- `tickets/RATCHET-0003.md` — one root, `F:/Documents/systems_orchestration_manager/ratchet-e2e`, so an
  outside path is refused by the door rather than only in a test. It was written under RATCHET-0002,
  whose root contains `tickets/`.

## 2. A wider window is refused; the ticket's own window holds

### a. A hand-made file that is wider than its ticket — refused

The file is `probes/ratchet/window.json`, the one this office shipped yesterday: two roots and five
tools. Ticket RATCHET-0002 names one root and five tools.

```json
{
  "held": false,
  "stage": "ratchet",
  "path": "F:/Documents/systems_orchestration_manager/evidence/2026-12-11-ratchet-derived-window.md",
  "refusal": "window-wider-than-ticket",
  "field": "tickets/RATCHET-0002.md",
  "measured_against": "contract clause 17 items 5, 6 and 7",
  "register": null,
  "detail": "the window file adds root F:/Documents/civilian-restore, tool write_file, capability session-archive-read, capability fixture-digest-check, withdrawn reader blake3:1111…, which ticket RATCHET-0002 does not name",
  "signatures": 0
}
```

Exit 1, `signatures: 0`, and every extra item is named rather than only counted.

### b. The same write, with the window derived from the ticket — held

```json
"held": true,
"bytes": 32,
"digest": "blake3:7aa2c3bf567ceeb53c4f47e0f8163924d963137fa88b57470cc5e6b9984aa335",
```

Exit 0. The artifact is `evidence/2026-12-11-ratchet-derived-window.md`.

## 3. `write` and `replace` measure themselves

`replace` now measures the **updated bytes at its own path**, before any proof is judged. A proof for
one file cannot carry a replace into another.

```json
{
  "held": false,
  "stage": "ratchet",
  "path": "evidence/2026-12-11-ratchet-door-land.md",
  "refusal": "window-path-outside",
  "field": "roots",
  "measured_against": "ticket RATCHET-0003 clause 17 item 5 (contract F:/Documents/civilians/contracts/development_contract.md line 364)",
  "register": { "path": "(no register row)", "digest": "", "rule": "no-temp-and-no-c" },
  "detail": "the path is not under any authorized root: F:/Documents/systems_orchestration_manager/ratchet-e2e",
  "signatures": 0
}
```

Exit 1. The proof passed was `{}` — a dummy — and it was never reached: the window refuses first,
which is the order that matters. `write` measures the same way, at `main.rs:831`, before
`act::write_with_proof`.

## 4. Selftest counts

| Build | Rows | Held | Refused |
|---|---|---|---|
| `db052a4` (the door check only) | 191 | 179 | 12 |
| this change | 198 | 185 | 13 |

Six of the seven new rows hold: `window-from-ticket`, `window-wider-than-ticket`,
`ticket-window-absent`, and three more.

The one new refusal is **not one of my rows and not a row that passed before**:
`the-window-is-reached-from-one-arm-in-one-file` reports `surface::run( at main.rs:209, main.rs:218,
main.rs:1187`. That row scans `src/` for the literal and its own message text contains it, so it finds
itself. There is exactly one call arm, at `main.rs:1187`. Another session's uncommitted edit to
`main.rs` (a scan row, a doc comment, and `_ => surface::run()` moved to `surface::run()`) appeared in
this working tree at 02:15 during this work; I did not write it, I did not revert it, and I did not
weaken the row. Fixing it belongs to the session that wrote it.

## 5. Remaining limits, plainly

1. **The open tickets have no clause 17 table.** `tickets/` holds eight tickets and only the two
   created here carry one, so nine of eleven writes through them now refuse `ticket-window-absent`.
   That is the true state: they were never authorized windows for door writes.
2. **The archive tickets' rows say something else.** Their item 5 is `Scope`, not authorized roots, and
   item 6 is `Acceptance gate`, not permitted tools. A window derived from them has a root and no tools,
   so a write is refused `tool-not-permitted`. Reading them is unaffected.
3. **A ticket can be written under a broader ticket.** RATCHET-0003 was written under RATCHET-0002.
   The door measured that write against RATCHET-0002's root and allowed it. Whether a ticket write
   should need the new ticket's own window is open.
4. **Capability resolution from content needs a marker.** A reader that opens the store without any
   marker string, or in an extension outside the source list, is matched by name only.
5. **`write` and `replace` still require a proof.** A proof is only produced by `prove-write`, so the
   window is measured twice on that path — once when the proof is made, once when it is used.

## 6. Evidence

| File | What it is |
|---|---|
| `evidence/2026-12-11-ratchet-wider-window.json` | frame (a), a wider file refused |
| `evidence/2026-12-11-ratchet-derived-window.json` | frame (b), the derived window holds |
| `evidence/2026-12-11-ratchet-replace-refused.json` | the refused `replace` |
| `evidence/2026-12-11-ratchet-selftest-198.txt` | the full selftest, 198 rows |
