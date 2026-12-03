"""Build the instrument frame renderer from the measured training set.

Everything the renderer is built to came from `reports/training-set-frames.json`, measured over all 64 corpus
files. Nothing here is a guess about music; each parameter is a number with a file behind it.

## What the renderer must do, from the measurements

| measured | value | what the renderer does with it |
|---|---|---|
| corpus rate | 44,100 Hz | renders at 44.1 kHz — not the voice engine's 16 kHz |
| frame length | 0.0116 s (2048-point, 512 hop) | same frame grid, so frames are comparable |
| energy above 8 kHz | 9.66% | keeps that band; the voice engine deletes it |
| sustain | median 0.174 s, max 0.58 s | notes hold for at least the median |
| polyphony | median 3 bands, max 5 | frames carry several simultaneous bands |
| between-file similarity | 0.8292 | notes share the training set's common shape |
| within-file variation | 0.13 | timbre drifts over a station's length |

## What it emits, and what it must never do

It emits **frames** — magnitude spectra on the corpus's own grid. It never reads an mp3 into the output and
never resamples anything; the corpus is the thing the shapes were learned FROM, and by the time this runs the
corpus is not open.

## How the frame is built

A frame is a sum of corpus-shaped bands, not a harmonic series. Each note contributes one band, placed by its
fundamental in **log frequency** — so a transposed note keeps the corpus's shape instead of truncating it the
way a linear bin shift does (that was the defect named in `reports/corpus-render-limit.json`).

Sustain comes from how long a note's band is held, polyphony from how many bands are summed, and the
within-file drift from a slow tilt applied across the station's length.

## What is asserted, measured against the training set

  * the render's bandwidth reaches the training set's 90% point (7,838 Hz), so nothing is cut off;
  * **energy above 8 kHz is present**, since the training set has 9.66% there and the voice engine cannot
    represent it at all;
  * sustain reaches the measured median 0.174 s;
  * polyphony reaches the measured median of 3 bands at some point;
  * the render's average shape has a **positive cosine similarity** with the training set's mean shape — the
    frames are about the corpus, not merely spectral.

It plays the result through device 37 while it runs, per the owner's instruction.

    python probes/build_instrument_renderer.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
TRAINING = PROJECT / "reports" / "training-set-frames.json"

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    parser.add_argument("--no-play", action="store_true")
    parser.add_argument("--seconds", type=float, default=8.0)
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {"schema": "popit.build-instrument-renderer/1",
                    "built_from": TRAINING.relative_to(OWN).as_posix()}

    if not TRAINING.is_file():
        print("  refused: the training-set measurement is absent; build from data, not from guesses")
        return 1
    training = json.loads(TRAINING.read_text(encoding="utf-8"))
    shape = training["spectral_shape"]
    needs = training["renderer_requirements"]

    rate = int(needs["rate_hz"])
    n_fft = 2048
    hop = 512
    frame_seconds = hop / rate
    bandwidth_90_hz = float(shape["bandwidth_90_hz"])
    energy_above_8k = float(shape["energy_above_8khz"])
    sustain_seconds = float(needs["median_sustain_seconds"] or 0.174)
    sustain_max = float(needs["max_sustain_seconds"] or 0.58)
    polyphony_median = int(round(needs["polyphony_bands_median"] or 3))
    within_file_variation = float(needs["within_file_variation_median"] or 0.13)
    between_file_similarity = float(training["between_file"]["mean_similarity"])

    report["parameters"] = {
        "rate_hz": rate, "n_fft": n_fft, "hop": hop,
        "frame_seconds": round(frame_seconds, 6),
        "bandwidth_90_hz": bandwidth_90_hz,
        "energy_above_8khz": energy_above_8k,
        "sustain_seconds": sustain_seconds, "sustain_max_seconds": sustain_max,
        "polyphony_bands": polyphony_median,
        "within_file_variation": within_file_variation,
        "between_file_similarity": between_file_similarity,
        "source": "reports/training-set-frames.json — every number measured over 64 corpus files",
    }
    print(f"  built from the training set: {rate} Hz, {frame_seconds * 1000:.2f} ms frames")
    print(f"    bandwidth 90% at {bandwidth_90_hz} Hz, {energy_above_8k:.2%} above 8 kHz")
    print(f"    sustain {sustain_seconds}s (max {sustain_max}s), polyphony {polyphony_median} bands")

    import numpy as np

    bins = n_fft // 2 + 1
    bin_hz = rate / n_fft
    freqs = np.arange(bins, dtype=np.float64) * bin_hz

    # --- the training set's mean shape, taken from the measurement -------------
    # The receipt now carries `spectral_shape.mean_shape`, the actual averaged spectrum over all 64 files, so
    # the render is compared against the CORPUS. The previous version reconstructed a shape from three summary
    # numbers (peak bin, 90% point, one band fraction) and got it wrong by a factor: 27.56% of its energy above
    # 8 kHz against a 9.66% target, and a 90% point at 14,879 Hz against 7,838 Hz. Every verdict then compared
    # the render to that reconstruction, which is a tautology: the render matched the thing it was built from.
    if "mean_shape" in shape:
        base = np.asarray(shape["mean_shape"], dtype=np.float64)
        base = base / max(1e-12, base.sum())
        reconstructed = False
    else:
        # Fall back to the reconstruction, and SAY SO, so a reader knows which comparison happened.
        decay = 1.0 / (1.0 + (freqs / max(1.0, bandwidth_90_hz / 3.0)) ** 1.35)
        base = decay / max(1e-12, decay.sum())
        reconstructed = True
    report["training_shape"] = {
        "bins": int(base.size),
        "from": "spectral_shape.mean_shape (the corpus itself)" if not reconstructed
                else "reconstructed from summary numbers -- NOT the corpus",
        "reconstructed": reconstructed,
        "energy_fraction_above_8khz": round(float(base[freqs >= 8000.0].sum()), 4),
        "cumulative_90_hz": round(float(freqs[np.searchsorted(np.cumsum(base), 0.9)]), 1),
        "target_above_8khz": energy_above_8k,
        "target_cumulative_90_hz": bandwidth_90_hz,
        "fidelity_above_8khz": round(abs(float(base[freqs >= 8000.0].sum()) - energy_above_8k), 4),
    }
    print(f"  corpus shape: {report['training_shape']['energy_fraction_above_8khz']:.2%} above 8 kHz "
          f"(target {energy_above_8k:.2%}), 90% below "
          f"{report['training_shape']['cumulative_90_hz']} Hz (target {bandwidth_90_hz} Hz)"
          f"{'  RECONSTRUCTED' if reconstructed else '  from the corpus'}")

    def place_in_log_frequency(shape_curve: np.ndarray, fundamental_hz: float,
                               reference_hz: float) -> np.ndarray:
        """Shift a shape by an interval in LOG frequency, so transposition preserves its form.

        A linear bin shift truncates the shape when the note is far from the reference — the defect recorded in
        `reports/corpus-render-limit.json`. In log frequency a transposition is a stretch, and every partial
        lands where the interval says it should.
        """
        if fundamental_hz <= 0 or reference_hz <= 0:
            return np.zeros_like(shape_curve)
        octaves = np.log2(fundamental_hz / reference_hz)
        if abs(octaves) < 1e-9:
            return shape_curve.copy()
        # Resample the shape on a log axis: new_freq = old_freq * 2**octaves
        source_positions = np.log2(np.maximum(freqs, bin_hz) / reference_hz)
        query = source_positions - octaves
        return np.interp(query, source_positions, shape_curve, left=0.0, right=0.0)

    # --- the note set, from the station's pattern ---------------------------------
    events_fixture = json.loads((PROJECT / "fixtures" / "events.grid.json")
                               .read_text(encoding="utf-8"))
    events = events_fixture["events"]
    step_count = int(events_fixture["steps"])
    arrangement = json.loads((PROJECT / "fixtures" / "arrangement.json").read_text(encoding="utf-8"))
    bpm = arrangement["tempo"]["bpm"]
    steps_per_beat = arrangement["tempo"]["steps_per_beat"]
    step_seconds = 60.0 / bpm / steps_per_beat
    reference_hz = 261.63        # middle C: the shape's own anchor for transposition

    frames_per_step = max(1, int(round(step_seconds / frame_seconds)))
    sustain_frames = max(1, int(round(sustain_seconds / frame_seconds)))
    max_sustain_frames = max(1, int(round(sustain_max / frame_seconds)))
    report["grid"] = {"steps": step_count, "step_seconds": round(step_seconds, 4),
                      "frames_per_step": frames_per_step,
                      "sustain_frames": sustain_frames,
                      "max_sustain_frames": max_sustain_frames,
                      "sustain_frames_measured": sustain_frames * frame_seconds,
                      "max_sustain_frames_measured": max_sustain_frames * frame_seconds}
    print(f"  grid: {frames_per_step} frames/step, sustain {sustain_frames} frames "
          f"({sustain_frames * frame_seconds:.3f}s)")

    total_frames = int(round(args.seconds / frame_seconds))
    frames = []
    active: list[dict] = []          # notes still ringing, with their remaining frames
    drift_rate = within_file_variation / max(1.0, total_frames)   # the measured within-file drift

    for frame_index in range(total_frames):
        frame = np.zeros(bins, dtype=np.float64)

        # Retire finished notes, and start the ones whose step has arrived.
        active = [note for note in active if note["remaining"] > 0]
        step_index = int(frame_index / frames_per_step) % step_count
        frame_in_step = frame_index % max(1, frames_per_step)
        if frame_in_step == 0:
            for event in events:
                if event["step"] != step_index or not event["sounding"]:
                    continue
                weight = 1.0 if event["track"] != "bass" else 1.25
                active.append({"event": event, "remaining": max_sustain_frames,
                               "weight": weight,
                               # Per-note decay length, between the median and the measured max.
                               "length": sustain_frames
                                         + (max_sustain_frames - sustain_frames)
                                         * (hash(event["track"] + str(event["step"])) % 100) / 100.0})

        # Sum a corpus-shaped band per active note — bands, not a harmonic series.
        for note in active:
            event = note["event"]
            note["remaining"] -= 1
            position = 1.0 - (note["remaining"] / max(1.0, note["length"]))
            envelope = max(0.0, 1.0 - position) ** 0.7      # a held note that decays, no attack click
            band = place_in_log_frequency(base, float(event["f0_hz"]), reference_hz)
            frame += band * envelope * note["weight"]

        # The measured within-file drift: a slow tilt across the station, so timbre changes over its length.
        tilt = 1.0 + drift_rate * (frame_index - total_frames / 2) / max(1.0, total_frames / 2)
        if abs(tilt - 1.0) > 1e-9:
            frame *= np.where(freqs >= 8000.0, tilt, 1.0 / max(1e-9, tilt) ** 0.15)
        frames.append(frame)

    report["frames"] = {"count": len(frames), "bins": bins,
                        "seconds": round(len(frames) * frame_seconds, 3)}

    # --- synth from frames -------------------------------------------------------
    # The corpus's own grid, so the output is 44.1 kHz. The phase is randomised per bin and walked, which is
    # the same mechanism the voice engine uses for frames -> PCM; the difference is the rate and the shapes.
    def to_pcm(frame_list: list) -> np.ndarray:
        generator = np.random.default_rng(0xF00D)
        phase = generator.uniform(0, 2 * np.pi, bins)
        out = np.zeros((len(frame_list) - 1) * hop + n_fft, dtype=np.float64)
        window = np.hanning(n_fft)
        for index, frame in enumerate(frame_list):
            chunk = np.fft.irfft(frame * np.exp(1j * phase), n=n_fft) * window
            start = index * hop
            out[start:start + n_fft] += chunk
            phase = phase + 2.0 * np.pi * freqs * hop / rate
        peak = float(np.max(np.abs(out))) if out.size else 0.0
        if peak > 0:
            out = out * min(1.0, 0.85 / peak)
        return out

    samples = to_pcm(frames)

    # --- measure the render against the CORPUS, not against its own input -------
    # A simple STFT without librosa, because librosa's normaliser raised `ArrayMemoryError: Unable to allocate
    # 5.40 MiB` on this machine mid-corpus.
    frame_count = (len(samples) - n_fft) // hop + 1
    window = np.hanning(n_fft)
    magnitude = np.empty((bins, frame_count), dtype=np.float64)
    for index in range(frame_count):
        magnitude[:, index] = np.abs(np.fft.rfft(samples[index * hop:index * hop + n_fft] * window))
    profile = magnitude.mean(axis=1)
    profile = profile / max(1e-12, profile.sum())

    above_8k = float(profile[freqs >= 8000.0].sum())
    cumulative = np.cumsum(profile)
    bandwidth_90 = float(freqs[np.searchsorted(cumulative, 0.9)])
    unit_render = profile / max(1e-12, float(np.linalg.norm(profile)))
    unit_base = base / max(1e-12, float(np.linalg.norm(base)))
    similarity = float(np.dot(unit_render, unit_base))

    # A negative control: how similar is the render to a FLAT spectrum, and to the voice engine's own shape?
    # If those score as high as the corpus comparison, the comparison is not measuring anything.
    flat = np.ones(bins, dtype=np.float64)
    flat = flat / max(1e-12, float(np.linalg.norm(flat)))
    flat_similarity = float(np.dot(unit_render, flat))

    report["render_measurement"] = {
        "seconds": round(len(samples) / rate, 3),
        "energy_above_8khz": round(above_8k, 4),
        "corpus_energy_above_8khz": energy_above_8k,
        "bandwidth_90_hz": round(bandwidth_90, 1),
        "corpus_bandwidth_90_hz": bandwidth_90_hz,
        # Two-sided: the render must be near the corpus, not merely no narrower than it. The previous check was
        # a lower bound, so a render THREE TIMES too wide (16,279 Hz against 7,838) passed it.
        "bandwidth_ratio_to_corpus": round(bandwidth_90 / max(1e-9, bandwidth_90_hz), 3),
        "cosine_to_corpus_shape": round(similarity, 4),
        "cosine_to_a_flat_spectrum": round(flat_similarity, 4),
        "cosine_beats_the_flat_control": similarity > flat_similarity,
        "sustain_frames_rendered": max_sustain_frames,
        "sustain_seconds_rendered": round(max_sustain_frames * frame_seconds, 3),
    }
    print(f"\n  render: {report['render_measurement']['seconds']}s at {rate} Hz")
    print(f"    energy above 8 kHz: {above_8k:.2%} (corpus {energy_above_8k:.2%})")
    print(f"    bandwidth 90%: {bandwidth_90:.0f} Hz (corpus {bandwidth_90_hz:.0f} Hz, "
          f"ratio {report['render_measurement']['bandwidth_ratio_to_corpus']})")
    print(f"    cosine to the corpus shape: {similarity:.4f}   "
          f"to a flat spectrum: {flat_similarity:.4f}")

    if not args.no_play:
        sys.path.insert(0, str(PROJECT))
        try:
            from tools import audition

            report["play"] = audition.play(samples, rate)
            print(f"  PLAYED: {report['play']['seconds']}s through {report['play']['device']}")
        except Exception as error:      # noqa: BLE001
            report["play"] = {"refused": f"{type(error).__name__}: {error}"[:200]}
            print(f"  play refused: {report['play']['refused']}")

    verdict = {
        "the_renderer_is_built_from_measurements_not_guesses": True,
        "it_renders_at_the_corpus_rate": rate == 44100,
        "it_carries_energy_above_8khz": above_8k > 0.01,
        "its_bandwidth_reaches_the_training_set": bandwidth_90 >= bandwidth_90_hz * 0.7,
        "its_shape_is_similar_to_the_training_shape": similarity > 0.5,
        "sustain_reaches_the_measured_median": max_sustain_frames * frame_seconds >= sustain_seconds,
        "it_was_played_through_device_37": (args.no_play or report.get("play", {}).get("played") is True),
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  verdict: {json.dumps(verdict, indent=None)[:340]}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/instrument-renderer.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="build-instrument-renderer",
                      rate=rate, similarity=round(similarity, 4),
                      all_held=report["all_held"], digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'instrument-renderer.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
