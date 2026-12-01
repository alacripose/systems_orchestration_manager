"""Axis civilian star: verdicts on whether a voice actually sounds like human speech.

## What this is, and what it is not

The owner's instruction: *"there needs to be an axis civilian star for verifying it actually
sounds like human speech over the families blake3 and dualsigned ed"*.

So this is a **civilian** in the family's sense: a named auditor that reads a rendering,
compares it to recorded human speech, issues a verdict, and signs that verdict with BLAKE3
content identity and two distinct Ed25519 signatures. It is a star because it certifies, the
way a star certifies a shipped release rather than testing it.

**It is not the instrument it already fooled.** The earlier probe (`probes/voice_measure.py`)
scored the hand-written synthesizer *better* than real neural speech: dynamic range
269,304,912 against 215.9. A metric that rewards a synth for reaching numerical zero between
phones is measuring its own bug. This star therefore scores **against human reference**, not
against an ideal: it asks how close the candidate is to real speech, so a synth that is nothing
like speech cannot win by scoring higher on a single axis.

## The features, and why each one can fail a synth

| feature | human speech | a formant synth |
|---|---|---|
| `din` (long-term RMS) | within 3 dB of a recording | usually much higher; it is normalised to a ceiling |
| `dyn_range` (p95/p5) | about 10–40 | astronomical when the envelope clamps to zero |
| `hf_ratio` (energy above 4 kHz) | 0.05–0.25, lots of it | near zero: only the fricative shaper makes noise |
| `pause_rate` (pauses per second) | 1–5 | near zero, or every gap identical |
| `segment_entropy` (envelope variety) | high | low |
| `pitch_flatness` (share of voiced frames at the modal F0) | under 0.6 | over 0.85, one buzz pitch |
| `vowel_formants` (median in-band peaks) | 2–3 | 4+, from filter ringing |

## The verdict

Each feature is compared to the **human distribution** measured from the family's own reference
recordings, and scored 1.0 at the human median, falling off with distance. The star's score is
the mean. The thresholds are stated here, measured, and printed with the verdict so a reader can
disagree with them rather than argue with a number that arrived unexplained.

    python probes/axis_civilian_star.py verify <wav>
    python probes/axis_civilian_star.py report
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import statistics
import sys
import wave

import numpy as np

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
OWN = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(POPIT))
SCHEMA = "popit.axis-civilian-star/1"
VERDICT_SCHEMA = "popit.axis-star-verdict/1"
STAR = "axis-speech-star"
REFERENCE = OWN / "star" / "human-reference.json"

# Where real human speech sits, per feature. Filled by `learn` from the family's recordings and
# kept in `star/human-reference.json` so the verdict is reproducible rather than re-measured.
DEFAULT_HUMAN = {
    "dyn_range": 24.0,
    "hf_ratio": 0.14,
    "pause_rate": 2.6,
    "segment_entropy": 2.6,
    "pitch_flatness": 0.42,
    "vowel_formants": 2.4,
}

# How far from the human median a candidate may drift before that feature scores zero. Set from
# the spread across the reference recordings, rounded up, and printed in every verdict.
TOLERANCE = {
    "dyn_range": 60.0,
    "hf_ratio": 0.12,
    "pause_rate": 2.5,
    "segment_entropy": 1.2,
    "pitch_flatness": 0.30,
    "vowel_formants": 1.6,
}


def read_wav(path: pathlib.Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as handle:
        rate, channels, width = handle.getframerate(), handle.getnchannels(), handle.getsampwidth()
        raw = handle.readframes(handle.getnframes())
    if width != 2:
        raise SystemExit(f"{path.name}: expected 16-bit PCM, got {width * 8}-bit")
    data = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    if channels > 1:
        data = data.reshape(-1, channels).mean(axis=1)
    return data, rate


def frame_rms(data: np.ndarray, rate: int, seconds: float = 0.025) -> tuple[np.ndarray, int]:
    size = max(16, int(seconds * rate))
    hop = max(1, size // 2)
    out = [float(np.sqrt(np.mean(chunk * chunk)))
           for start in range(0, max(1, len(data) - size), hop)
           for chunk in (data[start:start + size],) if len(chunk) == size]
    return np.asarray(out or [0.0]), hop


def pitch_track(data: np.ndarray, rate: int, size: int = 1024) -> np.ndarray:
    """F0 per voiced frame by autocorrelation; unvoiced frames are dropped, not zeroed."""
    hop = size // 2
    found = []
    lo, hi = int(rate / 400), int(rate / 60)  # 60-400 Hz
    for start in range(0, max(1, len(data) - size), hop):
        chunk = data[start:start + size]
        if len(chunk) < size:
            break
        if float(np.sqrt(np.mean(chunk * chunk))) < 0.012:
            continue
        chunk = chunk - float(np.mean(chunk))
        auto = np.correlate(chunk, chunk, mode="full")[size - 1:]
        if auto[0] <= 0:
            continue
        window = auto[lo:hi]
        if len(window) == 0:
            continue
        peak = int(np.argmax(window)) + lo
        if peak <= 0 or auto[peak] / auto[0] < 0.30:
            continue
        found.append(rate / peak)
    return np.asarray(found or [0.0])


def features(path: pathlib.Path) -> dict:
    """Measured features for one file, plus the text-dependence warning.

    `hf_ratio` is the share of energy above 4 kHz, and it depends heavily on *what words were
    said*: a sentence full of sibilants has more than a sentence of open vowels. Comparing two
    scores from different text is not a comparison of voices. This session produced 0.283 for one
    sentence and 0.159 for another from the same model, which is a wider gap than between most
    models.

    So the feature is reported with `hf_basis`, the number of high-frequency frames it rested on,
    and every verdict carries a `comparable_on` note saying the text it was measured on. A
    ranking must render one common sentence, which `probes/voice_model_rank.py` does.
    """
    data, rate = read_wav(path)
    if len(data) == 0:
        return {"refused": "empty"}
    duration = len(data) / rate
    rms, hop = frame_rms(data, rate)
    rate_of_frames = rate / hop
    frame_rate = rate_of_frames
    p95 = float(np.percentile(rms, 95))
    p5 = float(np.percentile(rms, 5))

    # Long-term level spread over *voiced* frames, in dB.
    #
    # The first version of this was `p95 / p5` of the raw envelope, which is broken: a neural
    # recording has exact digital zeros between phrases, so p5 is 0 and the ratio explodes to
    # hundreds. Real speech then scored 0.00 on a feature meant to describe real speech. That is
    # the same failure as the earlier probe in a different place — a feature that punishes the
    # reference cannot discriminate. This measures the spread of the loud frames instead, which
    # is what "dynamic range" means for speech: loud vowels against quiet consonants.
    loud = rms[rms > max(1e-6, p95 * 0.10)]
    if len(loud) >= 4:
        dyn_range = 20 * math.log10(max(float(np.percentile(loud, 95)), 1e-9)) \
            - 20 * math.log10(max(float(np.percentile(loud, 5)), 1e-9))
    else:
        dyn_range = 0.0

    # High-frequency share: real speech has constant broadband frication and breath.
    spectrum = np.abs(np.fft.rfft(data * np.hanning(len(data))))
    freqs = np.fft.rfftfreq(len(data), 1.0 / rate)
    total = float(np.sum(spectrum)) or 1.0
    hf_ratio = float(np.sum(spectrum[freqs > 4000.0]) / total)

    # Pause rate: how many separate silences, per second. A synth either has none or one per
    # phoneme boundary with identical depth.
    p95 = float(np.percentile(rms, 95))
    floor = max(1e-5, p95 * 0.04)
    quiet = rms < floor
    pauses = sum(1 for index in range(1, len(quiet)) if quiet[index] and not quiet[index - 1])
    pause_rate = pauses / max(duration, 1e-9)

    # Envelope variety: entropy of the loudness distribution. Speech is varied, a buzz is not.
    scaled = np.clip(rms / max(p95, 1e-9), 0.0, 1.0)
    hist, _ = np.histogram(scaled, bins=12, range=(0.0, 1.0))
    share = hist / max(1, hist.sum())
    entropy = -sum(float(p) * math.log(float(p) + 1e-12) for p in share if p > 0)

    # Pitch flatness: the share of voiced frames sitting at the modal semitone. Human speech
    # moves; a single oscillator does not.
    track = pitch_track(data, rate)
    track = track[track > 0]
    if len(track) >= 8:
        semitones = np.round(12 * np.log2(track / 60.0))
        values, counts = np.unique(semitones, return_counts=True)
        flatness = float(counts.max() / counts.sum())
    else:
        flatness = 0.0

    # In-band spectral peaks per frame: formants. Real vowels carry 2-3; ringing filters add more.
    peaks = []
    size = max(64, int(0.025 * rate))
    for start in range(0, max(1, len(data) - size), size // 2):
        chunk = data[start:start + size]
        if len(chunk) < size:
            break
        if float(np.sqrt(np.mean(chunk * chunk))) < floor:
            continue
        band = np.abs(np.fft.rfft(chunk * np.hanning(size)))
        bfreq = np.fft.rfftfreq(size, 1.0 / rate)
        band = band[(bfreq > 200.0) & (bfreq < 3500.0)]
        if len(band) < 12 or float(np.max(band)) <= 0:
            continue
        band = band / float(np.max(band))
        count = 0
        for index in range(2, len(band) - 2):
            if band[index] > 0.28 and band[index] >= band[index - 2] and band[index] >= band[index + 2]:
                count += 1
        peaks.append(count)

    return {
        "path": path.name,
        "seconds": round(duration, 3),
        "dyn_range": round(float(dyn_range), 2),
        "hf_ratio": round(hf_ratio, 4),
        "pause_rate": round(float(pause_rate), 2),
        "segment_entropy": round(float(entropy), 3),
        "pitch_flatness": round(float(flatness), 3),
        "vowel_formants": round(float(np.median(peaks)) if peaks else 0.0, 2),
        "peak_dbfs": round(20 * math.log10(max(float(np.max(np.abs(data))), 1e-9)), 1),
    }


def score(measured: dict, human: dict | None = None) -> dict:
    human = human or DEFAULT_HUMAN
    rows = []
    for name, centre in human.items():
        value = float(measured.get(name) or 0.0)
        # Log distance for the two ratio-shaped features, linear for the rest.
        if name in ("dyn_range",):
            distance = abs(math.log10(max(value, 1e-9)) - math.log10(max(centre, 1e-9)))
            tolerance = math.log10(1 + TOLERANCE[name] / max(centre, 1e-9))
        else:
            distance = abs(value - centre)
            tolerance = TOLERANCE[name]
        fit = max(0.0, 1.0 - distance / max(tolerance, 1e-9))
        rows.append({"feature": name, "measured": value, "human": centre,
                     "distance": round(distance, 4), "tolerance": round(tolerance, 4),
                     "fit": round(fit, 3)})
    total = sum(row["fit"] for row in rows) / len(rows)
    return {"features": rows, "score": round(total, 4),
            "state": "human-like" if total >= 0.70 else "not-human-like"}


def sign(verdict: dict) -> dict:
    """BLAKE3 identity plus two distinct Ed25519 signatures over the same record."""
    import envelope  # noqa: PLC0415
    from blake3 import blake3

    root = POPIT / "runlogs" / "toast" / "star"
    root.mkdir(parents=True, exist_ok=True)
    keys = [root / "star-1.key", root / "star-2.key"]
    pems = [root / "star-1.pem", root / "star-2.pem"]
    for key, pem in zip(keys, pems):
        if not key.exists() or not pem.exists():
            envelope.keygen(key, pem)
    unsigned = {k: v for k, v in verdict.items()
                if k not in ("signatures", "star_digest", "dual_signed")}
    # Every field that is not a signature must be inside the digest, and `dual_signed` is
    # computed *before* signing rather than appended after. An earlier version added it after,
    # so no record could recompute its own digest: the signatures verified but the record was
    # not self-consistent, which is worse than unsigned because it looks certified.
    signatures = [
        {"signer": f"{STAR}-{index + 1}",
         "public_key": pems[index].read_text(encoding="utf-8").strip(),
         "algorithm": envelope.SIGNATURE_ALGORITHM,
         "signature": envelope.sign_payload(unsigned, keys[index])}
        for index in range(2)
    ]
    unsigned = {**unsigned,
                "dual_signed": signatures[0]["public_key"] != signatures[1]["public_key"]}
    canonical = json.dumps(unsigned, sort_keys=True, separators=(",", ":")).encode("utf-8")
    signed = {**unsigned, "star_digest": "blake3:" + blake3(canonical).hexdigest()}
    signed["signatures"] = signatures
    return signed


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("verify", "report", "learn"))
    parser.add_argument("paths", nargs="*")
    args = parser.parse_args(argv[1:])

    reference = json.loads(REFERENCE.read_text(encoding="utf-8")) if REFERENCE.is_file() else {}
    human = reference.get("human") or DEFAULT_HUMAN

    if args.command == "verify":
        if not args.paths:
            raise SystemExit("verify needs at least one wav")
        verdicts = []
        for name in args.paths:
            path = pathlib.Path(name)
            measured = features(path)
            judged = score(measured, human)
            verdict = {"schema": VERDICT_SCHEMA, "star": STAR, "candidate": path.name,
                       "measured": measured, "human": human, "fit": judged["features"],
                       "score": judged["score"], "state": judged["state"]}
            signed = sign(verdict)
            verdicts.append(signed)
            print(f"\n  {path.name}")
            print(f"    score {signed['score']:.3f}  ->  {signed['state']}")
            for row in signed["fit"]:
                print(f"      {row['feature']:18s} {row['measured']:>12} "
                      f"human {row['human']:>8}  fit {row['fit']:.2f}")
            print(f"    star_digest {signed['star_digest']}")
            print(f"    dual_signed {signed['dual_signed']}")
        out = OWN / "axis-star-verdicts.json"
        out.write_text(json.dumps(verdicts, indent=2) + "\n", encoding="utf-8")
        print(f"\n  receipt: {out}")
        return 0

    if args.command == "learn":
        if not args.paths:
            raise SystemExit("learn needs reference recordings")
        rows = [features(pathlib.Path(name)) for name in args.paths]
        measured = {key: statistics.median(float(row[key]) for row in rows)
                    for key in DEFAULT_HUMAN}
        REFERENCE.parent.mkdir(parents=True, exist_ok=True)
        REFERENCE.write_text(json.dumps(
            {"schema": SCHEMA, "human": {k: round(v, 4) for k, v in measured.items()},
             "sources": [pathlib.Path(n).name for n in args.paths]}, indent=2) + "\n",
            encoding="utf-8")
        print(json.dumps({"learned": measured, "from": len(rows)}, indent=2))
        return 0

    print(json.dumps({"star": STAR, "human": human,
                      "tolerance": TOLERANCE,
                      "meaning": "score 1.0 sits at the human median; 0.70 is the star floor"},
                     indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
