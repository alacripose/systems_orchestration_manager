Owner instruction, December 1: the voice e2e needs a frontier model with a prompt from the systems orchestrator. The remaining defect is not the corpus, the level, or the WAV writer.

| Point | Detail |
|---|---|
| Prompt writer | The systems orchestrator, not the current implementer |
| Issue 183 | Correct direction: corpus-fed deterministic spectrogram, model-free at runtime |

## The measured defect

`voice_frames._frames_for` walks the utterance one character at a time:

- each character emits magnitude frames from `voice_model._magnitude(char, voice)`.
- the code looks up `VOWELS` and `NOISE` on that single character.
- `config.NOISE` holds two-character keys (`sh`, `th`) that never match, because the code examines only one character.
- the code has no consonant cluster, vowel-to-consonant transition, syllable, stress, or phrase-level pitch contour. A linear droop over the whole text is the only contour.

The engine therefore produces correct voicing with no phonetic time structure. That audible reason made the owner reject the witness in issue #187. The owner can fix it without changing the engine, receipt schema or baseline, and issue #187 tracks it.

## Scope

1. Replace the character-time model with a phoneme-time model in `voice_frames.py`. It needs a greedy longest-match tokenizer that checks digraphs before single characters. It also needs syllable structure with onset, nucleus and coda, and per-phone duration classes scaled by `voice["rate"]`.
2. Coarticulate across a short transition window instead of the current fixed one-pole smoothing of whole frames.
3. Give the utterance an f0 contour that falls over the final syllable and resets at clause punctuation.
4. Keep determinism: same text and same voice produce the same content and audio digest byte for byte. No randomness outside the existing seeded phase walk.
5. Keep `voice_config._refuse` and `LEGACY_ENGINES` exactly as they are. A legacy engine must still refuse.

## Out of scope

- No TTS engine, model file, ONNX, Piper, SAPI or network call at render time.
- No tuning of `voice_baseline.json` values to sound better.
- No edits outside `voice_frames.py` other than the probe and receipt named below.
- No new project, no `%TEMP%` writes, no other drive.

## Acceptance

The probe and receipt files exist:

| Artifact | Path |
|---|---|
| Probe | `F:/Documents/popit-shell/data/probes/2026-12-01-voice-phoneme-time.md` |
| Receipt | `F:/Documents/popit-shell/artifacts/receipts/voice-phoneme-time.json` |

- The receipt carries `voice_frames.py` digest before and after.
- It carries two utterances with content digest, seconds and frame count before and after.
- It carries tokenizer syllable count versus character count for both utterances.
- It carries a two-render determinism check with matching content and audio digests.
- It carries the refusal code from `spectrogram_voice.synthesize` when given `{"engine": "sapi"}`.
- Add a one-paragraph listening note, or state that the implementer cannot listen.

## Prompt and executor

This office writes and holds the executor prompt for December 1, 2026 at `F:/Documents/systems_orchestration_manager/prompts/2026-12-01-voice-phoneme-e2e.md`. It is the prompt the frontier model receives. It neither summarizes nor widens this ticket.

This ticket is the evidence-backed scope. It leaves the witness, roster, desk and UI to separate tickets, and #184 keeps the witness ticket. Issue #184 remains the witness ticket, so this ticket claims no witness, roster, desk or UI.
