# family_radio — open questions for the owner

Answered already (this session): renderer located in `popit-shell`; imitative *versions*; fixed BPM per
station; deep transcription; docs and schemas first. Still open, and each one changes the schema:

1. **The similarity ceiling.** A star refuces a perfect score, but where is the line? A single global
   ceiling (`0.85`?) or per-layer? This is the one number that decides whether the output is a version
   or a copy, and it is a taste judgement, not a measurement.
2. **Which corpus tracks are station candidates.** Not a track list — a *count and a spread*: do you
   want the first station built from one source, or a blend of several for a single station identity?
3. **Language and voice.** `spectrogram_voice` is an English grapheme-to-phoneme front end. Corpora
   with non-English vocals (the corpus includes Japanese-titled material and instrumentals) cannot be
   transcribed to syllables in the same way. Are non-English sources instrument/melody only?
4. **What a civilian voice must never do.** The family has civilians with durable identity; a radio
   persona is a performance. Should a station's host be a *named family civilian* in character, or a
   separate broadcast persona that no civilian is accountable for?
5. **Where the stars live.** In the station file, in an append-only ledger beside it, or in the family
   Axis store? This decides whether a star is auditable by the family's existing tools or only by
   this project.
