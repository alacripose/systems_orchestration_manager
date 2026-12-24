# CLIENTSIDE-2 — A second cursor instance drives the client without changing its window focusing

**Constraint, from the owner:** *a seperate computer curor instance for cua work that does not change window focusing behavior*
**Refusal code:** `focus-stolen`

## Why it is a ticket and not a setting

Every legacy act called `SetForegroundWindow`.

That is not a detail: it moves the owner's focus.

So an agent working in the background silently takes the foreground.

And the owner's next keystroke lands in the agent's window.

The measurement problem follows from it — the act changes the state it is measuring.

## Shape

- the control carries its own cursor and its own input injection, separate from the system pointer
- the target window is addressed **without** becoming the foreground window
- a test asserts the foreground window handle is unchanged across a full act
- where a client cannot be driven unfocused, that is a refusal naming the client, not a silent focus steal

## Acceptance

- the foreground hwnd before and after an act are equal
- the owner's own pointer position is unchanged across an act
- a client that requires foreground refuses `focus-stolen` rather than taking it

---

Owner text in full, verbatim:

> needs its own work because it's going to have user guided computer use permission prompts, a seperate computer curor instance for cua work that does not change window focusing behavior, and refusals to use a non-streamed format, i.e. just like with the family dual signing and https / tls, the drivers do not allow for staleness from their probes, probes must sign the start and end time and if they don't meet those deadlines then the probe needs to reverify.