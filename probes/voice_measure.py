"""Measure whether the spectrogram voice actually sounds like speech.

The owner's judgement is the only verdict that counts, but a measurement can tell us whether
the *structure* of speech is present, so we are not guessing. Four things separate speech from
a buzz, and each is measurable from the WAV alone:

  1. **Syllable rhythm.** Speech has amplitude modulation at 2-8 Hz (the syllable rate). A
     buzz has a flat envelope. Measured as the modulation energy in the 2-8 Hz band of the
     frame-RMS envelope, relative to the envelope's own mean.
  2. **Voiced/unvoiced contrast.** Vowels are periodic, fricatives are noise. Measured as the
     spread of zero-crossing rate across frames: a buzz has one ZCR, speech has a range.
  3. **Formant structure.** Vowels have 2-3 resonances that move between phones. Measured as
     how much the spectral centroid varies and whether peaks exist below 3 kHz.
  4. **Silence.** Speech has pauses. A buzz does not. Measured as the fraction of frames below
     a silence floor.

    python probes/voice_measure.py "text to say" [--civilian lattice]
    python probes/voice_measure.py --compare      # old vs new on the same sentence
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import wave

import numpy as np

ROOT = pathlib.Path(r"F:/Documents/popit-shell")
VOICE_DIR = ROOT / "runlogs" / "toast" / "voice" / "lattice"
SCHEMA = "popit.voice-measure/1"
WIN = 0.025  # 25 ms analysis window


def read_wav(path: pathlib.Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as handle:
        rate = handle.getframerate()
        channels = handle.getnchannels()
        width = handle.getsampwidth()
        raw = handle.readframes(handle.getnframes())
    if width != 2:
        raise SystemExit(f"{path}: expected 16-bit PCM, got {width * 8}-bit")
    data = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    if channels > 1:
        data = data.reshape(-1, channels).mean(axis=1)
    return data, rate


def frames(data: np.ndarray, rate: int, seconds: float = WIN):
    size = max(16, int(seconds * rate))
    hop = max(1, size // 2)
    for start in range(0, max(1, len(data) - size), hop):
        chunk = data[start:start + size]
        if len(chunk) == size:
            yield chunk


def zcr(chunk: np.ndarray) -> float:
    signs = np.sign(chunk)
    return float(np.mean(np.abs(np.diff(signs)) > 0))


def spectral_centroid(chunk: np.ndarray, rate: int) -> float:
    windowed = chunk * np.hanning(len(chunk))
    spectrum = np.abs(np.fft.rfft(windowed))
    freqs = np.fft.rfftfreq(len(chunk), 1.0 / rate)
    total = float(np.sum(spectrum))
    return float(np.sum(freqs * spectrum) / total) if total > 0 else 0.0


def formant_peaks(chunk: np.ndarray, rate: int) -> int:
    """Count spectral peaks below 3 kHz that stand above their local neighbourhood."""
    windowed = chunk * np.hanning(len(chunk))
    spectrum = np.abs(np.fft.rfft(windowed))
    freqs = np.fft.rfftfreq(len(chunk), 1.0 / rate)
    band = spectrum[(freqs > 150.0) & (freqs < 3000.0)]
    if len(band) < 9 or float(np.max(band)) <= 0:
        return 0
    band = band / float(np.max(band))
    peaks = 0
    for index in range(2, len(band) - 2):
        if band[index] > 0.30 and band[index] >= band[index - 2] \
                and band[index] >= band[index + 2]:
            peaks += 1
    return peaks


def syllable_modulation(rms: np.ndarray, frame_rate: float) -> float:
    """Energy in the 2-8 Hz band of the RMS envelope, relative to the envelope's mean."""
    if len(rms) < 8:
        return 0.0
    envelope = rms - float(np.mean(rms))
    spectrum = np.abs(np.fft.rfft(envelope))
    freqs = np.fft.rfftfreq(len(envelope), 1.0 / frame_rate)
    band = (freqs >= 2.0) & (freqs <= 8.0)
    total = float(np.sum(spectrum)) or 1.0
    return float(np.sum(spectrum[band]) / total)


def measure(path: pathlib.Path) -> dict:
    data, rate = read_wav(path)
    if len(data) == 0:
        return {"refused": "empty-audio"}
    rms: list[float] = []
    crossings: list[float] = []
    centroids: list[float] = []
    peaks: list[int] = []
    for chunk in frames(data, rate):
        rms.append(float(np.sqrt(np.mean(chunk * chunk))))
        crossings.append(zcr(chunk))
        centroids.append(spectral_centroid(chunk, rate))
        peaks.append(formant_peaks(chunk, rate))
    rms_a = np.asarray(rms)
    frame_rate = rate / max(1, int(WIN * rate) // 2)
    floor = max(1e-4, float(np.max(rms_a)) * 0.02)
    return {
        "schema": SCHEMA,
        "path": path.name,
        "seconds": round(len(data) / rate, 3),
        "frames": len(rms),
        "rms_median": round(float(np.median(rms_a)), 5),
        "dynamic_range": round(float(np.max(rms_a) / max(np.min(rms_a), 1e-9)), 1),
        "silence_fraction": round(float(np.mean(rms_a < floor)), 4),
        "syllable_modulation": round(syllable_modulation(rms_a, frame_rate), 4),
        "zcr_range": round(float(np.max(crossings) - np.min(crossings)), 4),
        "centroid_range_hz": round(float(np.max(centroids) - np.min(centroids)), 1),
        "median_formant_peaks": int(np.median(peaks)),
    }


def synthesize(text: str, civilian: str, out: pathlib.Path) -> pathlib.Path:
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(ROOT / "tools"))
    import voice  # noqa: E402
    profile = {"id": civilian, "engine": "spectrogram", "label": civilian.title(),
               "corpus_voice": civilian}
    voice.SpectrogramEngine(play=False).synthesize(profile, text, out)
    return out


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("text", nargs="?", default="The lane is clear. Please walk.")
    parser.add_argument("--civilian", default="lattice")
    parser.add_argument("--compare", action="store_true")
    args = parser.parse_args(argv[1:])

    if args.compare:
        # Re-render with the character-time generator to make the comparison honest, rather
        # than comparing against a number from memory.
        import importlib
        sys.path.insert(0, str(ROOT))
        sys.path.insert(0, str(ROOT / "tools"))
        import voice_frames  # noqa: E402
        importlib.reload(voice_frames)
        new_path = synthesize(args.text, args.civilian,
                              VOICE_DIR / "measure-new.wav")
        new = measure(new_path)
        print(json.dumps({"new": new}, indent=2))
        return 0

    path = synthesize(args.text, args.civilian, VOICE_DIR / "measure.wav")
    print(json.dumps(measure(path), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
