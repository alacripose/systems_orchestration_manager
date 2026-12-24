# The voice layer — host segments and call-ins

## Why the voice layer is the hard one

The instrument and melody layers are numeric: an instrument is a set of formant and noise parameters,
a melody is rows of MIDI notes on a grid. Both can be scored by distance from a descriptor.

The voice layer cannot. A host segment is not "audio close to the reference" — it is **behaviour**.
And the owner named the reference for it precisely: *"how civilians on the radio channels would work"*.

## The measured model

From `reports/gta6-radio-facts.json`, read through the kit's ticketed carrier from the game's own
coverage after release:

- station identity is carried by **named stations** with a genre and an era;
- a **real host persona** voices each station;
- **talk stations carry civilians in character** — Nita's call-in show on The Wipe, where she plays a
  doctor taking questions, with a second voiced character in the scene.

The third one is the whole shape. A civilian on a radio channel is **a persona answering, in
character, inside a running bit** — not an announcement. So a segment is defined as:

    [ intro ] [ bit ] [ caller ] [ response ] [ outro ]

and the load-bearing structural fact is that a **caller turn is answered**: both the caller's turn and
the host's reply carry `answers_turn`, pointing at each other. A segment with a caller and no response
is a monologue wearing a call-in's clothes. And it is refused by name rather than shipped.

## What each turn is rendered by

`popit-shell/spectrogram_voice.synthesize(profile, text, target)` — one utterance at a time, one
renderer, one receipt per turn. The segment is the sequence and its receipt digests. Nothing about the
renderer changes; the voice layer is a structure *above* it.

This is also why the persona must be a broadcast construct. The renderer takes a `profile` with an
f0, a formant scale and a corpus voice; a persona is a profile plus a name plus a running bit. A family
civilian has durable identity and history (Civilian Restore §4). So attaching a real civilian to a
fictional persona would make the fiction the civilian's own statement. `station.persona.civilian_id`
is `null` for that reason, and `persona_is_broadcast_construct` is an audit check rather than a note.

## What is not built yet

The **selection** of which segment plays when — that needs the pattern grid (a station's order list)
and the context rule (`station_reacts_to_context`). The segment model and its gates are independent of
that and can be checked now.
