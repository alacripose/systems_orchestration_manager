Discovery CIV-2026-12-08-03 — parent contract: Civilians development and conformity (accepted 2026-12-08).
Found while landing `popit-shell` PR for #204.

## What was found

`popit-shell` refuses any commit whose tracked tree matches a home path: `tools/secrets_gate.py:62`
rejects `[A-Za-z]:\+Users\+<name>` anywhere in `git ls-files`. On 2026-12-08 the gate exited 1 with 11
`home-path-windows` findings, all in `artifacts/receipts/prose-family.json`, all of the shape
`D:\\Users\\alacrity\\Documents\\…` — a **receipt this project generates**, not prose someone typed.

The receipt's own header names its producer:

```json
{"schema": "popit.prose-family/1", "at": "2026-12-01T07:21:37Z",
 "checker": "F:\\Documents\\portal-shell\\tools\\ui_prose.py"}
```

and `portal-shell/tools/ui_prose.py:1381` builds that report with
`{"schema": "popit.prose-family/1", "checker": str(Path(__file__).resolve()), …}`.

## Why it matters

- **It blocks the repository, not the artifact.** Because the gate scans the whole index and the receipt is
  tracked, a working copy carrying a freshly regenerated receipt cannot commit *anything* — including work
  that never touches `artifacts/`. This is how it was hit: the register change for #204 could not be
  committed until the receipt was redacted.
- **It contradicts the family's own convention.**
- `portal-shell/AGENTS.md:71` and `:385` already write `<drive-F>` and `<legacy-home>/Documents/citadel_compiler`.
- The producer writes the raw legacy home anyway.
- So the family publishes, in machine-readable form, the personal path that its prose redacts.
- **The same class of leak is one scan away from any repository** that runs `ui_prose.py` and commits its
  receipt: 11 projects on this machine alone carried an absolute home path.

## Corrective action required (producer side, portal-shell)

1. Redact at write time in `ui_prose.py`: project paths under a home directory must be emitted as
   `<legacy-home>/…` (or `<drive-X>/…` for other roots), matching `AGENTS.md`. One helper, applied where the
   `project` field is built, not a post-hoc filter.
2. A test that a report built from a project under a home directory contains no `X:\Users\<name>` — the
   report writer's own gate, so this cannot regress silently.
3. Regenerate `popit-shell/artifacts/receipts/prose-family.json` from the fixed producer rather than editing
   the artifact by hand; the working copy was redacted on 2026-12-08 to unblock the commit and remains
   uncommitted.

## What was done here (partial, deliberately)

The popit-shell working copy was rewritten to `<legacy-home>` and the gate now exits 0 with `0 findings`;

the fix is at the artifact, so the next regeneration will reintroduce the leak until step 1 lands.

`popit-shell` itself needs no gate change: a clean checkout passes.

And weakening the rule would hide the producer bug rather than fix it.