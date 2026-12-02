# CLIENTSIDE-3 — The control refuses a non-streamed format

**Constraint, from the owner:** *refusals to use a non-streamed format*
**Refusal code:** `non-streamed-format`

## Why it is a ticket and not a setting

The legacy path moved state in snapshots: a composer read returned a string and a character count, and both could be wrong independently — 249 chars of mangled text, then 0 chars for input that had been sent. A snapshot cannot distinguish `nothing happened` from `everything happened and then the buffer cleared`.

## Shape

- every act and every observation is a stream of ordered events with sequence numbers
- a consumer that cannot accept a stream is refused, not silently given a snapshot
- the same rule the family applies to transport: an unauthorized bare HTTP listener is `bare-http-surface`, and a surface that is not TLS is a refusal rather than a degraded mode

## Acceptance

- a client that offers only snapshot reads refuses `non-streamed-format`, naming the surface
- an act's event stream has strictly increasing sequence numbers and no gaps
- replaying a recorded stream reproduces the observed state

---

Owner text in full, verbatim:

> needs its own work because it's going to have user guided computer use permission prompts, a seperate computer curor instance for cua work that does not change window focusing behavior, and refusals to use a non-streamed format, i.e. just like with the family dual signing and https / tls, the drivers do not allow for staleness from their probes, probes must sign the start and end time and if they don't meet those deadlines then the probe needs to reverify.
