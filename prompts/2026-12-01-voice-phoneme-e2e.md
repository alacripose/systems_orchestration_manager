# Prompt: voice synth e2e for a frontier implementation model

Written 2026-12-01 by Lattice (systems orchestration manager). Paste everything below the
rule into a fresh session on the frontier harness. It is self-contained: the model needs no
access to this conversation, and it is not allowed to widen the work.

---

You are taking a single defect in a deterministic speech synthesizer to a measured close.
You are not rewriting a project and you are not introducing a voice engine.

## What exists

Repository: `F:/Documents/popit-shell`. Own project, own git remote. Read only what this
prompt names.

- `voice.py` is the service. `SpectrogramEngine` calls `spectrogram_voice.synthesize`.
- `spectrogram_voice.py` builds a WAV and a `popit.voice-receipt/2` receipt with a BLAKE3
  identity over the PCM and over the WAV bytes.
- `voice_model.py` loads one spectral envelope per corpus voice from `voice_baseline.json`
  (`VOICE_BANK`), applies f0 and formant scaling, and raises `voice-baseline-uncovered` for
  a name it does not carry.
- `voice_frames.py` turns text into magnitude frames and resynthesizes them with a seeded
  phase walk.
- `dialin.py` `CivilianDialin.enroll()` writes the roster row; `CivilianDialin.dial()` writes
  the package directory, `identity.txt`, tones and `verified`. A roster row reaches a
  witness only through `dial()`.
- `dialin_witness.py` records the owner's Hear/Witness two-step. The witness binds the
  civilian id, the spoken line, the package identity, the corpus voice, the f0, the formant
  scale, the seconds and the audio digest, and it refuses a stale package, a changed voice
  or a changed line.

## The defect, measured

`voice_frames._frames_for` walks the utterance one character at a time:

- every character produces magnitude frames from `voice_model._magnitude(char, voice)`;
- `VOWELS` and `NOISE` are looked up on that single character;
- `NOISE` carries two-character keys (`sh`, `th`) that can never be reached, because only
  one character is ever examined;
- there is no consonant cluster, no vowel-to-consonant transition, no syllable, no stress
  and no phrase-level pitch contour beyond a slow linear droop.

The result is a spectral shuffle with correct voicing and no phonetic time structure. That
is why the owner heard it and said it is not a voice. It is not the corpus, not the level,
and not the WAV writer.

## Required change

Replace the character-time model with a phoneme-time model, in `voice_frames.py` only, plus
whatever narrow helpers it needs in the same file. Do not change the engine, the receipt
schema, the baseline format, or any other module.

1. Greedy longest-match tokenizer over the actual text: digraphs (`sh`, `th`, `ch`, `ph`,
   `ng`, `qu`, `ck`, `wh`, `ea`, `ee`, `oo`, `ou`, `ai`) before single characters. Digits
   and unknown symbols map to a neutral vowel, not a noise burst.
2. A syllable model: onset consonant cluster, vowel nucleus, coda cluster. Each phone
   carries its own duration class (stop, fricative, nasal, vowel, pause) scaled by
   `voice["rate"]`.
3. Coarticulation: blend the magnitude of adjacent phones across a short transition window
   instead of the current fixed `.88/.12` one-pole smoothing of whole frames.
4. Prosody: an f0 contour over the whole utterance, falling over the final syllable and
   resetting at clause punctuation, applied by scaling `voice["f0"]` per frame the way the
   current code scales it per character.
5. Determinism: the same text and the same voice must produce the same BLAKE3 content
   digest, byte for byte, on every run. No randomness outside the existing seeded phase walk.

## What you may not do

- No TTS engine, no Piper, SAPI, eSpeak, ONNX, model file or network call at render time.
  `voice_config._refuse` and `LEGACY_ENGINES` stay as they are.
- No change to `voice_baseline.json` values to make the result sound better. The corpus is
  the source of the timbre; this task is about time structure.
- No edit outside `voice_frames.py` except: adding a `--selftest` style check inside the
  same file if you need one, and the probe file at the path below.
- No new project, no new directory outside `F:/Documents/popit-shell/data/probes/`, and no
  writes to `%TEMP%` or to any other drive.
- Do not claim the voice is good. Claim what you measured.

## Evidence you must produce

Write exactly one probe file, `F:/Documents/popit-shell/data/probes/2026-12-01-voice-phoneme-time.md`,
and one receipt `F:/Documents/popit-shell/artifacts/receipts/voice-phoneme-time.json`. In them:

1. The digest of `voice_frames.py` before and after.
2. For two utterances (one short, one with mask/2 and plurals), the content digest, the
   seconds, and the frame count before and after.
3. A syllable count you computed from your own tokenizer versus the character count, for
   both utterances, so the time structure change is visible as a number.
4. Proof of determinism: the same utterance rendered twice, same content digest, same audio
   digest.
5. Proof that a legacy engine is still refused: call `spectrogram_voice.synthesize` with
   `{"engine": "sapi"}` and record the refusal code.
6. A one-paragraph honest listening note. If you cannot listen, say so and stop there.

## Stop condition

Stop when the two utterances have a measured syllable time structure, the digests are stable
across runs, the legacy refusal fires, and both files are written. Do not start on the
witness, the roster, the desk, or the UI. Those are separate tickets.

If you find that the change cannot be made in `voice_frames.py` alone, stop and report the
file that must change and why, with a line number. Do not widen it yourself.
