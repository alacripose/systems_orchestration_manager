# RATCHET-0003: a narrow root, to prove a replace is measured at its own path

Status: running. Opened 2026-12-11 with one directory as its authorized root, so a replace aimed
outside it is refused by the door rather than only in a test.

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `RATCHET-0003`, `F:/Documents/systems_orchestration_manager/ratchet-e2e` |
| 2. Owner instruction | the delegated instruction of 2026-12-11: replace measures itself |
| 3. Governing clause | contract clauses 10, 17 and 45 |
| 4. Exact objective | give one narrow root so an outside path is refused at the door |
| 5. Authorized roots | `F:/Documents/systems_orchestration_manager/ratchet-e2e` |
| 6. Permitted tools | `prove-write`, `write`, `replace`, `read_file`, `verify` |
| 7. Source material | `F:/Documents/civilians/contracts/development_contract.md` |

## What this ticket authorizes

One directory. A replace whose path is not under it is `window-path-outside`, refused before any proof
is judged.
