# CLIENTSIDE-1 — A CUA act on a client application requires a user-guided permission prompt

**Constraint, from the owner:** *user guided computer use permission prompts*
**Refusal code:** `permission-prompt-absent`

## Why it is a ticket and not a setting

The legacy shape asked nothing. A script that cast a UIA pattern and typed into a window did so with the same authority as the person at the keyboard, so nothing in the record could distinguish an act the owner guided from one an agent performed.

## Shape

- the prompt names the application, the window and the exact action, in the owner's words
- the prompt is answered by the owner, not defaulted, and an unanswered prompt is a refusal
- the answer is recorded with the act, so the act carries who guided it
- a prompt answered for one act does not authorize the next: the family ruled that a second direct write after a collision is still work-outside-devkit

## Acceptance

- an act with no recorded prompt answer refuses `permission-prompt-absent`
- an act with a prompt answer for a different window refuses
- the refusal names the window and the action it would have taken

---

Owner text in full, verbatim:

> needs its own work because it's going to have user guided computer use permission prompts, a seperate computer curor instance for cua work that does not change window focusing behavior, and refusals to use a non-streamed format, i.e. just like with the family dual signing and https / tls, the drivers do not allow for staleness from their probes, probes must sign the start and end time and if they don't meet those deadlines then the probe needs to reverify.
