# 2026-12-01 — why the voice sounded bad, in order, and what actually fixed it

The owner said the voice "still sounds like absolute shit" twice, and each time the cause was
different. This records the chain honestly, including the two times I declared a fix that was
not one.

## The causes, in the order they were found

**1. Eight 60 MB neural models on disk with no adapter.** `voice.py` refused any engine that was
not `spectrogram`, so every civilian line came from a hand-written formant synthesizer while
Piper models sat unused in `models/piper-corpus/`. Fixed by `voice_piper.py` and the removal of
six closed engine checks.

**2. The fix did not take effect, and I reported it as if it had.** After editing `voice.py` I
checked the *file* and reported success. The running desk had the old module in memory and went
on speaking with the synthesizer. The live surface reported `engine: spectrogram` with 0 of 12
profiles on Piper when I finally asked it. **A file is not a deployment.** The lesson is in the
sequence that caught it: ask the live surface what it is doing, after every change that is meant
to change behaviour.

**3. The worker thread had its own closed check.** `voice.py` line 366 read
`self.engines.get("spectrogram") if engine_name == "spectrogram" else None`, so even after the
desk loaded Piper and reported it as its engine, the worker returned `None` and refused every
line with `voice-engine-unknown`. The desk looked correct and produced nothing.

**4. The models were `medium` quality, and the family had no `high` ones.** Piper trains each
voice at several quality levels; `high` is audibly better before any measurement. The family
held eight `medium` models at 60 MB and no `high` at 114 MB. Fetched `en_US-lessac-high` with
`probes/voice_fetch_high.py`.

**5. The synthesis was stochastic, so the judge was ranking noise.** Piper perturbs pitch and
duration via `noise_scale` and `noise_w_scale`. Three renders of one sentence scored 0.755,
0.799 and 0.879 — a 0.06 spread, wider than the gap between most models. An earlier verdict of
"0.888, best model" was therefore noise, and the model chosen on it was the wrong one. The desk
now sets both scales to zero, so a line renders identically twice: spread 0.0000 on all six
features.

## What the measurement confirms now

`probes/voice_model_rank.py`, deterministic, all models over one common sentence:

| model | score | hf_ratio | vs human 0.2838 |
|---|---|---|---|
| **lessac (high)** | **0.923** | 0.2828 | near-perfect breath energy |
| hfc_male | 0.839 | 0.3307 | |
| alba | 0.788 | 0.2859 | |
| hfc_female | 0.786 | 0.3276 | |
| libritts_r | 0.743 | 0.3178 | |
| jenny | 0.642 | 0.4335 | not-human-like |

`hf_ratio` is the share of energy above 4 kHz — breath and frication, the thing whose absence
makes a voice sound muffled. The high `lessac` model matches the human reference almost exactly;
the medium models do not, and `jenny` overshoots by half again.

## The star's own remaining weakness, stated plainly

`hf_ratio` depends on **which words were said**. The same high model measured 0.283 on one
sentence and 0.159 on another. So a score is only comparable within one text, and
`probes/voice_model_rank.py` renders a single common sentence for exactly that reason. A verdict
that compares two different sentences is not a comparison of voices.

The reference set is twelve `libritts_r` recordings. Those are real human speech — LibriTTS is
built from LibriVox audiobook readings — so the reference is honest. It is narrow, though: one
speaker population, one recording condition. A wider reference would make the star's verdict
stronger, and that is the next real improvement rather than another claim.

## What is live

The desk (`pythonw toast.py`, PID on 5207) reports `engine: piper`, 13 of 13 profiles on neural
models, and a queued line returns `state: played`, `model: en_US-lessac-high.onnx`, no refusal.
The audio is `probes/lattice-high.wav`, starred 0.715 human-like and dual-signed.
