# seq 32 closed: `revoke` now reads the token it was always given

`orchestration-devkit/future_steps.md` names two items as the precondition for every other move:

> *"seq 32 (multi-writer revocation race) and seq 53 (unverifiable frame signatures). ... Those two fixes are the precondition
> for every other move above."*

This closes the first.

## The finding, verbatim from the ledger

    {"seq":32,"kind":"finding","code":"concurrent-sessions-destroy-a-live-claim",
     "severity":"blocking-for-two-writers",
     "detail":"session A exits and removes the AGENTS.md session B is still using; revoke never reads the token,
               so it cannot tell its own file from another session's"}

## The code, before

    pub fn revoke(file: &AgentsFile) -> Result<(), String> {
        if !file.path.exists() {
            return Ok(());
        }
        std::fs::remove_file(&file.path).map_err(|_| "agents-file-unwritable".to_string())
    }

Two sessions publish to one path. Both call `revoke` on exit. The first one to exit deletes the file, and the second
session is left with no claim and no indication that it lost one. The check was `exists()`, which is true for **every**
session's file.

The token was never missing. `compose` has always written it:

    **This file is live.** It exists while a session is connected. Its token is `<token>`.

So the credential existed, was written to disk, and was never compared to anything — the same shape as a signature that is
recorded but never verified.

## The code, after

`revoke` reads the file before removing it, and removes it only when the body carries this session's token:

    let Ok(body) = std::fs::read_to_string(&file.path) else { return Ok(()) };
    if !owns(&body, &file.token) {
        return Err("agents-file-not-ours".to_string());
    }
    std::fs::remove_file(&file.path)

`owns` matches the form `compose` actually emits — `Its token is \`<token>\`` — rather than a marker I assumed it wrote.
That mattered: the first version looked for an HTML-comment marker that `compose` never emits, which would have left every
claim on disk and turned a race that deleted too much into one that deleted nothing. Reading the producer instead of
assuming its output is the whole difference, and it is the same mistake as judging a frame without the reference beside it.

Three outcomes, each distinguishable:

| the file | `revoke` does |
|---|---|
| already gone | returns `Ok` — nothing to revoke, and another session removing it is not this session's failure |
| carries our token | removes it |
| carries another token | returns `agents-file-not-ours`, **leaves it** |

An empty token matches nothing, so it can never be used to claim an arbitrary file.

## The caller, which was the other half

    if let Some(file) = live_agents.take() {
        let _ = crate::agents::revoke(&file);
    }

`let _ =` made the new refusal indistinguishable from success: the session would exit believing it had cleaned up a claim it
had actually left on disk. It now prints `the live AGENTS.md was not revoked (agents-file-not-ours); another session holds
that path`, and deliberately does **not** fail the process — a session whose claim was superseded has done nothing wrong, and
a non-zero exit would report the next session's activity as this one's error.

## The test, in both directions

A one-directional test cannot catch this fault. "Session A revokes its own file" passed before the fix and would pass with
the bug present, because with no ownership check every file looks like its own. The rows are therefore paired:

    held  a-session-recognises-the-file-it-published          the generated body carries its own token
    held  a-session-does-not-claim-another-sessions-file      a different token does not match, so revoke leaves it alone
    held  an-empty-token-claims-nothing                       an empty token matches no file

Measured: **125/125 held**, up from 122.

## What is still open

**seq 53, unverifiable frame signatures.** Not started. It is the other half of the precondition, and the same question
this fix answers for `AGENTS.md` — whether a credential that is carried is actually checked — applies to it directly.
