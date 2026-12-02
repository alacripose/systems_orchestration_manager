# cua_clientside_control — the clientside CUA control and renderer

**A control surface for driving client applications, with the four constraints the owner named as its
refusals rather than its features.**

This project exists because the alternative was measured and failed. Driving the Freebuff client with
ad-hoc UIA pattern casts, `WM_CHAR` typing, composer reads and key presses produced, in one session:

| attempt | what the instrument reported | what was true |
|---|---|---|
| type `/mission` + 2600 chars | fleet `done`, composer 575 chars | the text was truncated |
| type 320 chars | composer 249 chars | the characters were **mangled** |
| type in 40-char chunks | fleet `done`, composer 0 chars | the text vanished |
| one `type` action of 5 chars | composer 5 chars | reliable — 5 of 5 |
| five separate 1-char actions | composer 3 chars | 3 of 5 arrived |
| send + check `messages` | "delivered" | a mission does not create a message row |

Five deliveries, four different measurements, three retractions. The instrument could not report what it
had done, and no amount of care inside the session fixed that. This is the control that can.

## The four constraints, verbatim from the owner

> needs its own work because it's going to have user guided computer use permission prompts, a seperate
> computer curor instance for cua work that does not change window focusing behavior, and refusals to use
> a non-streamed format, i.e. just like with the family dual signing and https / tls, the drivers do not
> allow for staleness from their probes, probes must sign the start and end time and if they don't meet
> those deadlines then the probe needs to reverify.

Each becomes a refusal with a name, not a preference:

| # | constraint | refusal code |
|---|---|---|
| 1 | user-guided permission prompts | `permission-prompt-absent` |
| 2 | a separate cursor instance that does not change window focusing | `focus-stolen` |
| 3 | no non-streamed format | `non-streamed-format` |
| 4 | signed start/end deadlines, reverify on expiry | `probe-stale` |

## What it replaces

The nine probes marked `DISALLOWED PENDING THE CLIENT-SIDE CUA CONTROL` in
`systems_orchestration_manager/probes/`. They are kept — a probe is never deleted — and they are not run.
When this control lands they are superseded rather than repaired.

## What it is not

It is not a new CUA driver. The family already has one, and `family-devkits-do-not-drift` applies: a
second implementation beside the first is how two copies start to diverge. This project owns the
**clientside** surface — the permission dialog, the cursor, the transport, the deadline — and consumes the
existing driver.

**family-permanent-fixture:begin**
This project carries the family permanent fixture in its `AGENTS.md`, refreshed from
`civilian-restore/docs/FAMILY-PROJECT-AUDIT.md`. It is not restated here; read the canonical record.
**family-permanent-fixture:end**
