# family_radio — design

**A tracker-shaped procedural synth that plays family radio stations, built on `popit-shell`'s
spectrogram voice renderer, from a private audio-reference corpus.**

## 1. What was measured, and why it constrains the design

| measurement | evidence | consequence |
|---|---|---|
| the renderer is `_frames_for(text, voice) -> _resynthesize(frames, seed) -> WAV` | `popit-shell/voice_frames.py` | a station must emit **frames**, not samples; no mp3 is ever resampled into output |
| its receipt carries `corpus_voice`, `corpus_voice_b`, `blend`, `f0`, `formant_scale` | `spectrogram_voice.py:27-31` | dual-voice morph already exists; stars attach to it |
| the corpus is 32 mp3s, 324.2 MiB, readable (ID3) | `reports/survey.json` | ingestion is bounded and real |
| "dialin" is the agent **call route**, not a renderer; the renderer is `spectrogram_voice.py` and it **is** used | `reports/dialin-find.json` | the brief's "currently unused" is corrected, not adopted |
| GTA 6 radio is station-identity driven, with DJs and talking hosts | `reports/gta6-radio-facts.json` | a station is a *persona*, not a playlist |
| the family's devkit `_write_file` carries no signature check | `reports/debian-dispatch-diff.json` | a dual-signature gate is a thing to **build**, not to assume |

## 2. The failure this design exists to prevent

**Owner, verbatim:** *"past synthesis projects I have worked on have always ended up unusable"*, and
the reason chosen: *"output sounded wrong, not like the reference"*.

A second owner correction narrows it: *"its a procedural cua driven syth so its not supposed to be
jus 1 to 1 imitations."*

So the objective is **not** maximum similarity. A star that rewarded similarity alone would produce a
copy, which is both wrong for the medium and the fastest route to copyright trouble. The objective is a
**legible distance**: the station must be recognisably *about* the reference while remaining its own
performance, and the star records where it sits on that line.

## 3. Three layers, three stars

The owner asked for axis stars "per instrument/melody/voice". Those are the three layers a tracker
already separates, so they are the three scoring units.

| layer | what it is | what its star measures |
|---|---|---|
| **instrument** | the timbre parameters driving `_frames_for` — formant shape, noise gain, `f0` region | does this instrument read as the reference's instrument |
| **melody** | the pattern grid's pitch rows — the transcription of the source's line | does the line carry the source's contour and phrasing |
| **voice** | the DJ/host persona speaking between tracks | does the persona behave like a civilian on a channel |

A star is a **signed** record: it carries a value in `[-1, 1]` where `0` is "neither imitative nor
foreign", positive leans toward the reference, negative leans away, and it carries **two distinct
Ed25519 signatures** per the family dual-signature convention. One signature is `signature-absent`;
one key used twice is `signature-not-dual`.

**The star refuses a perfect score.** Similarity above a declared ceiling is `copy-not-version` and
returns a refusal, not a 1.0. That is the single most important rule in this document: without it the
project optimises straight into the failure it was built to avoid.

## 4. The station is a persona, and it is audited behaviourally

Per the owner: *"each radio station would be audited against post launch examples of how the gta 6
radio works, and how civilians on the radio channels would work"*.

Measured from the game's coverage (`reports/gta6-radio-facts.json`):

- station identity is carried by **named stations** with a genre and an era (V-Rock, Flash FM,
  Emotion 98.3, Vice City FM, Dirty South Classics);
- a **real host persona** voices each station (Trina and Trick Daddy; "Weird Al" Yankovic as Vice
  City FM's DJ);
- **talk stations carry civilians in character** — Nita's call-in show on The Wipe, where she plays a
  doctor taking questions, with a second voiced character in the scene.

That last one is the model for `voice`: a family civilian on a channel is **a persona answering, in
character, inside a running bit** — not a TTS announcement. So a station's voice star is judged on
whether its segments behave that way, and the audit is a checklist, not a mood.

## 5. The grid leads; the corpus is fitted to it

Owner's answer on tempo: **fixed grid, BPM chosen per station**. This is the right way round for a
tracker: the grid is the instrument's clock, and the transcription is quantised onto it. A detected
tempo would make the grid a follower and every station would drift.

Consequence: the transcription records **both** the quantised row and the source's true onset, so the
error introduced by fitting is itself a measurement rather than a silent loss. That error is the
melody star's evidence.

## 6. Ingestion: deep transcription, and what it is allowed to claim

Owner's answer: **deep, full note transcription**. Realistically, monophonic pitch tracking is
reliable and polyphonic transcription is not. So the schema records a **confidence per note** and the
ingestion layer refuses to promote a low-confidence note into a pattern row without it being marked.

A station built from a low-confidence transcription is not "wrong", it is **evidenced**: the pattern
carries the confidence and the star carries it forward. That is what keeps the eventual unusable
outcome diagnosable instead of mysterious.

## 7. What this design refuses

- **No corpus audio in the repository.** Descriptors, patterns, stars and receipts only.
- **No `--only` selection.** A layer that cannot be rendered is named, never skipped.
- **No claiming a gate exists** because a document says so. `reports/debian-dispatch-diff.json`
  measured that the devkit's write path has no signature check; the dual-signature gate is built here.
- **No 1:1 imitation.** `copy-not-version` is a refusal, not a high score.

## 8. First slice

Docs and schemas (this pass), then: **ingest one track → render one pattern → score three stars**,
end to end on a single source, before the corpus is widened. A slice that runs on one track proves the
pipeline; a corpus-wide run proves nothing if the pipeline is wrong.
