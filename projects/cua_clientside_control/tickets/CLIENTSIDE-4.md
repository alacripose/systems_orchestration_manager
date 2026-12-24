# CLIENTSIDE-4 — A probe signs its start and end time, and reverifies rather than reporting a stale result

**Constraint, from the owner:** *the drivers do not allow for staleness from their probes, probes must sign the start and end time and if they don't meet those deadlines then the probe needs to reverify*
**Refusal code:** `probe-stale`

## Why it is a ticket and not a setting

This session's failures were all staleness wearing a success label: `Fleet.wait` returned `done` for typing that had been truncated; a composer read 8 chars for a buffer that held 0; a message count was compared against a store with a 988 KB unflushed WAL. It reported 1 when the transcript was invisible. Each was a reading taken at a time that no longer described the thing read.

## Shape

- every probe carries a signed `started_at` and `completed_at`, inside a declared deadline
- a reading older than its deadline is `probe-stale`, and the probe reverifies instead of returning the reading
- reverification is a new signed reading, not a re-label of the old one
- the deadline is carried in the probe, not assumed from a clock the probe did not read

## Acceptance

- a probe whose `completed_at` exceeds its deadline refuses `probe-stale`
- the refusal carries both timestamps and the deadline, so the gap is arithmetic
- reverifying after a stale reading produces a new signed pair, not a patched one
- a probe that cannot sign its times refuses rather than reporting unsigned

---

Owner text in full, verbatim:

> needs its own work because it's going to have user guided computer use permission prompts, a seperate computer curor instance for cua work that does not change window focusing behavior, and refusals to use a non-streamed format, i.e. just like with the family dual signing and https / tls, the drivers do not allow for staleness from their probes, probes must sign the start and end time and if they don't meet those deadlines then the probe needs to reverify.
