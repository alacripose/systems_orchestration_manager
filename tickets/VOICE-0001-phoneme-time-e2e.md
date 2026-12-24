Owner instruction, 2026-12-01: the voice e2e gets a frontier model with a prompt written by the systems orchestrator, not another pass by the current implementer. #183 is correct on the direction (corpus-fed deterministic spectrogram, model-free at runtime). The remaining defect is not the corpus, the level, or the WAV writer.

## The measured defect

`voice_frames._frames_for` walks the utterance one character at a time:

- each character emits magnitude frames from `voice_model._magnitude(char, voice)`;
- `VOWELS` and `NOISE` are looked up on that single character;
- `config.NOISE` holds two-character keys (`sh`, `th`) that are unreachable, because only one character is ever examined;
- there is no consonant cluster, no vowel-to-consonant transition, no syllable, no stress. And no phrase-level pitch contour beyond a linear droop over the whole text.

The engine therefore produces correct voicing with no phonetic time structure. That is the audible reason the owner rejected the witness in #187. And it is fixable without changing the engine, the receipt schema, or the baseline.

## Scope

1. Replace the character-time model with a phoneme-time model in `voice_frames.py`: greedy longest-match tokenizer (digraphs before single characters), syllable structure (onset/nucleus/coda), per-phone duration classes scaled by `voice["rate"]`.
2. Coarticulate across a short transition window instead of the current fixed one-pole smoothing of whole frames.
3. Give the utterance an f0 contour that falls over the final syllable and resets at clause punctuation.
4. Keep determinism: same text and same voice produce the same content and audio digest byte for byte. No randomness outside the existing seeded phase walk.
5. Keep `voice_config._refuse` and `LEGACY_ENGINES` exactly as they are; a legacy engine must still refuse.

## Out of scope

- No TTS engine, model file, ONNX, Piper, SAPI or network call at render time.
- No tuning of `voice_baseline.json` values to sound better.
- No edits outside `voice_frames.py` other than the probe and receipt named below.
- No new project, no `%TEMP%` writes, no other drive.

## Acceptance

- `F:/Documents/popit-shell/data/probes/2026-12-01-voice-phoneme-time.md` and `F:/Documents/popit-shell/artifacts/receipts/voice-phoneme-time.json` exist and carry: `voice_frames.py` digest before and after; two utterances with content digest, seconds and frame count before and after; tokenizer syllable count versus character count for both utterances; a two-render determinism check with matching content and audio digests; and the refusal code produced when `{"engine": "sapi"}` is passed to `spectrogram_voice.synthesize`.
- A one-paragraph listening note, or an explicit statement that the implementer cannot listen.

## Prompt and executor

The executor prompt is written and held by this office at
`F:/Documents/systems_orchestration_manager/prompts/2026-12-01-voice-phoneme-e2e.md`. It is the
prompt the frontier model receives; it is not a summary of this ticket and it does not widen it.

This ticket is the evidence-backed scope. It does not claim the witness, the roster, the desk,
or the UI. Those are separate tickets, and #184 remains the witness ticket.
