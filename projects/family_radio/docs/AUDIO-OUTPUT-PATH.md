# The family's audio output path

**Transport: `sounddevice`, device 37 — `Speakers (4- High Definition Audio Device)`.**

Named explicitly on every play. Not the default endpoint, and not `winsound`.

## How this was arrived at, because the mistakes are the point

The owner named the device three times before it was honoured:

> "speakers 4 high definition audio device that's currently the rhe fgamilies output audio device"
>
> "in windows audio settings I set python from the dialin desk to Speakers (4 - High Definition Audio device)"
>
> "it plays but you're playing through my default endpoint now instead of the family speaker"

Three transports, each reported success, none of them reaching the named device:

| transport | what it reported | what was true |
|---|---|---|
| `winsound.PlaySound` | `no error` | silence — the owner heard nothing |
| `ffplay -nodisp -autoexit` | exit 0 | played, but to the **default** endpoint, not the family speaker |
| `sounddevice.play(device=37)` | `sd.wait()` returned after the buffer drained | the owner heard it through Speakers (4) |

The first two are the same bug in two costumes: **both play to the process's default render endpoint**, and
a call that returns proves carriage, not destination. `ffplay` was worse than `winsound` in one respect — it
actually made sound, so it looked like it had worked.

## The device

From `sounddevice.query_devices()`:

    37  Speakers (4- High Definition Audio Device)   out=2   hostapi 1 (Windows WASAPI)

Index **37**, checked by name on every play rather than trusted: an index is stable on this machine but not
across a replug or a driver update, so the probe refuses when device 37 no longer carries that name
(`device-index-moved`). A number alone is a reference that can silently start meaning something else.

## The rule

- **Every audio play names the device.** `sd.play(samples, rate, device=37)` then `sd.wait()`, which blocks
  until the buffer has drained, so the call's return is a real end-of-audio rather than a fire-and-forget.
- **No second path for comparison.** The owner said *"Do not play it on both paths just the specified
  speaker"*, and that is the rule: one transport, one play, the named device.
- **`winsound` is not used.** It returned `no error` into silence, which makes it a way for a receipt to be
  wrong rather than a fallback.
- **`ffplay` is not used either.** It reaches the default endpoint and sounds correct while going to the
  wrong place — the failure that took three rounds to notice.
