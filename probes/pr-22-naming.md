# The paragraph that names PR 22

This file names PR 22 from the branch, because the door refuses a `gh` write and the refusal is quoted, not routed around.

## What PR 22 is, measured

| Field | Value |
|---|---|
| Number | 22 |
| State | open |
| Branch | `emb/gate-0001` |
| Head | `f294fa7600f905e32ba067b3a2ab9d699a28ee65` |
| Base | `main` |
| Title | GATE-0001: a merge gate in the door; ci.yml runs on main |

The reading came from `gh api repos/alacripose/systems_orchestration_manager/pulls/22` through the door on 2026-12-13, as a read act with the ticket `READ-0007`.

## The paragraph

PR 22 carries the merge gate and the `ci.yml` that runs on `main`, and it is open with nothing merged. A merge into `main` needs one sentence from the Owner, and that sentence is the bootstrap: the gate cannot guard a merge that does not exist yet, so the first merge is the Owner's own act, recorded before it happens. Buffy is carrying that sentence to Ala. This file records where the gate stands so the sentence has a named place to land: PR 22, `emb/gate-0001`, head `f294fa76`, base `main`, state open.

The gate that is now proven is a later one. On `emb/read-0007` a run reaches six jobs: `write door`, `build and test`, `path rule` and `ratchet (window refusals)` pass; `prose gate (pinned)` and `secrets gate` fail, each by name, and neither is allowed to fail silently. Run `49085514931` holds that shape.

## Why this is a file and not a comment

The door refuses every `gh` write with `gate-gh-write-refused`. Buffy's own policy line also forbids the write into PR 22. A comment would be a bypass; a file on the branch is an act the record can show.
