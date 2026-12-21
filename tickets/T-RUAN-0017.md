# T-RUAN-0017: a page check never writes a missing page

## One: identity

This ticket covers `systems_orchestration_manager` on branch `ruan/office-page-cleanup-record`.

## Two: owner instruction

Ala asked Ruan to add this ticket in the same pull request as the cleanup record.

The fault is daytime work. No code fix tonight.

## Three: governing clauses

The contract is `development_contract.md` revision `1.2`.

```text
blake3:ac4a8497980eeeb4cd2729784f65b8a3853363dd39731a3986c92a2a97ec6c81
Section 16 line 348 requires a ticket before work begins.
Section 16 line 354 requires the ticket before branch and pull request.
Section 18 line 382 forbids silent narrowing.
Section 42 line 897 and line 913 require operation and before-after records.
Section 45 line 953 and line 972 require evidence for state claims.
Section 49 line 1031 and line 1039 require independent review.
Section 53 line 1110 and section 54 line 1139 require collision and breach records.
```

## Four: ticket fields (contract clause 17)

| Clause 17 item | Value |
|---|---|
| 1. Ticket ID and project | `T-RUAN-0017`, `systems_orchestration_manager` |
| 2. Owner instruction | Ala asked Ruan to add this ticket for the page check fault in the same pull request. |
| 3. Authorized roots | `F:/Documents/systems_orchestration_manager`, `F:/Documents/prose-fundamentals` |
| 4. Permitted tools | `read hash write prove-write record commit drift selftest` |
| 5. Source material | `lives/ruan/build/T-RUAN-0016-selftest.out`, `logs/authority/2026-12-21-ruan-page-check-wrote-two-pages.jsonl` |
| 6. Scope tonight | Record the fault and evidence. No code fix tonight. |

## Five: the fault

The selftest page route writes a missing pinned page and then reads the row as page-generated-absent.

A check must refuse page-not-generated and repair nothing.

A check never writes. It must not create, repair, or overwrite a page.

## Six: exact rows

The pinned-page selftest after the clean read these two rows:

```text
held      a-pinned-page-in-the-repo-holds    page-generated-absent blake3:f90cd9bcd175b8317aa2709e75671249fffa7a33e544a8b77c897787c0355088 F:/Documents/systems_orchestration_manager\probes\2026-12-12-court\courts.html
held      a-pinned-page-in-the-repo-holds    page-generated-absent blake3:7420b0492508fd6a15155454e13bc6b6e6d71dbea7cdd1dad67cdc72f719bbfe F:/Documents/systems_orchestration_manager\probes\sweep.html
```

The aggregate row read this text:

```text
REFUSED   every-pinned-page-in-the-repo-holds 18 page(s) through the door, 7 refused
```

## Seven: refusal words and record

The two rows read page-generated-absent. A check must refuse page-not-generated instead.

After the scoped clean removed both paths, the door read gave read-failed for both absent paths.

The door record path and digest sit in this block:

```text
path: logs/authority/2026-12-21-ruan-page-check-wrote-two-pages.jsonl
digest: blake3:146fbacca7a592bc82a499f97588a03fe187002196f70dec7b577a20ee0aa29e
```

The pages had these digests before the clean:

```text
courts.html blake3:f90cd9bcd175b8317aa2709e75671249fffa7a33e544a8b77c897787c0355088
sweep.html blake3:7420b0492508fd6a15155454e13bc6b6e6d71dbea7cdd1dad67cdc72f719bbfe
```

## Eight: daytime acceptance

- A missing pinned page must fail with page-not-generated.
- The page check must write nothing.
- The two rows must read REFUSED page-not-generated.
- Pages that match their pins must stay page-held.
- No repair runs during a check.

## Nine: scope tonight

No code fix tonight. This ticket records the fault and the exact evidence for the daytime fix.
