# Ruling — an in-process gate cannot gate

**Date:** 2026-12-02

## The ruling

> A gate that lives inside the process it guards is decorative. Enforcement is the record: a carried act leaves a row and a bare act leaves none, and an audit that runs afterwards is stronger than an interlock that runs inside.

## What was measured

| design | bypass | outcome |
|---|---|---|
| attestation carried in `args` | `TOOLS` rejects any extra key, so `parse()` returned `calls: 0` and nothing ran; omitting the key gave `act-unattested`, which only the production driver did | tautology |
| attestation on the envelope | the envelope is built by the same code that checks it | tautology |
| attestation pinned on the instance | the instance refuses itself after its first write, because writing moves the ledger head | unusable |
| the `kit_attestation()` factory | callable from outside the kit; the digest is computable by hand from readable files; `CUA_DEVKIT_DIGEST` overrode it | three bypasses measured |

## The replacement

**Instrument:** the ledger

a carried act leaves a row and a bare write leaves none, which is a property of the record rather than a check the caller can satisfy

Implemented in: `civilian-restore/probes/session_account.py`, `systems_orchestration_manager/probes/office_kit_audit.py`

## What it does not say

prevention is unnecessary. A write outside a tree is still prevented by the filesystem and by the kit's `_inside`. The ruling is about the class where prevention was attempted inside the guarded process and was measured bypassable.

## Applies to

every family project that answers 'how do you prevent this?' with a check that runs in the same process it guards
