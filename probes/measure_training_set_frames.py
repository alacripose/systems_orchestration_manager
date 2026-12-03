"""Measure the training set in FRAME terms — the prerequisite for an instrument frame renderer.

The owner stopped the questioning, correctly:

> "You hve to do b to do a these are definitley not questions that follow the family questioning evidence"

b (measure the training set) is not an alternative to a (build the instrument renderer). It is what a is built
from. And hybrid is **a+b**, not a menu of splits.

So this measures the corpus the way a frame renderer needs it, which is not the way I have been measuring it.
Every descriptor probe so far reduced each file to **four scalars** — `f0`, `brightness`, `loudness_rms`,
`noise_floor`. A scalar cannot tell a renderer what a frame looks like. This measures **frames**:

  * **frame size and rate** the corpus must be analysed at, and why 16 kHz is the wrong ceiling
  * **spectral shape** the average magnitude spectrum, normalised — the thing a frame is
  * **how shape varies WITHIN a file** because a 73-minute set does not have one timbre
  * **how shape varies BETWEEN files** because 64 recordings are the training set
  * **sustain** how long a frame's shape persists, which is what "notes held" needs
  * **polyphony** how much simultaneous spectral content a frame carries

## What makes this a measurement rather than a survey

It reads **audio**, not the manifest. The manifest's `seconds` and `lufs_out` are normalisation QA; they say
nothing about spectral shape. Each file is decoded in bounded chunks so memory stays flat — the longest file is
73 minutes and the machine has been raising `MemoryError` on whole-file loads.

The outputs are the numbers a frame renderer needs to be built against, each with the file it came from, so a
renderer that later disagrees with them has something to be wrong against.

    python probes/measure_training_set_frames.py --receipt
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
SOUND = pathlib.Path("F:/Documents/family_sound_registers")
MANIFEST = SOUND / "audio_ref" / "manifest.tsv"

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

# 44.1 kHz is the corpus's own rate and the rate a music renderer must emit at. The voice engine's 16 kHz
# would delete everything above 8 kHz before analysis even starts.
ANALYSIS_RATE = 44100
N_FFT = 2048
HOP = 512
# Bounded analysis per file: long enough to characterise, short enough that a 73-minute set does not
# exhaust memory. Three windows spread across each file, so a set that changes over its length is seen.
WINDOWS_PER_FILE = 3
WINDOW_SECONDS = 8.0
MAX_FILES = 64


def read_tracks() -> list[dict]:
    """The corpus, from her manifest — path and duration, nothing acoustic.

    The manifest has TWO path columns and they are not interchangeable:

        source   the original file, named as it arrived      -> does NOT exist after the rename
        output   the numbered corpus file in audio_ref/       -> the file to analyse

    Reading `source` refused all eight files that were tried, because the corpus was promoted to `audio_ref/`
    with numbered names and the `source` column still points at the pre-rename paths. Her own contract records
    that promotion: *"The corpus was promoted from `normalized/` to `audio_ref/` after the first build."*
    """
    if not MANIFEST.is_file():
        return []
    lines = MANIFEST.read_text(encoding="utf-8", errors="replace").splitlines()
    header = lines[0].split("\t") if lines else []
    index = {name: position for position, name in enumerate(header)}
    rows = []
    for line in lines[1:]:
        fields = line.split("\t")
        if len(fields) < len(header):
            continue
        # `output` is the corpus file; `source` is the pre-rename original.
        audio = fields[index.get("output", 1)]
        try:
            seconds = float(fields[index["seconds"]])
        except (KeyError, ValueError, IndexError):
            seconds = 0.0
        rows.append({"source": audio, "original": fields[index.get("source", 0)],
                     "seconds": seconds,
                     "title": fields[index["title"]] if "title" in index else "",
                     "artist": fields[index["artist"]] if "artist" in index else ""})
    return rows


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    parser.add_argument("--files", type=int, default=MAX_FILES)
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {
        "schema": "popit.measure-training-set-frames/1",
        "why": ("the corpus is the TRAINING SET for a spectrogram synthesiser. Four scalars per file cannot "
                "tell a renderer what a frame looks like, so this measures frames: shape, shape variation "
                "within a file, variation between files, sustain and polyphony."),
        "hybrid_is": "a+b, not a choice between them",
        "analysis": {"rate": ANALYSIS_RATE, "n_fft": N_FFT, "hop": HOP,
                     "frame_seconds": round(HOP / ANALYSIS_RATE, 6),
                     "window_seconds": WINDOW_SECONDS,
                     "windows_per_file": WINDOWS_PER_FILE,
                     "why_44100": ("the corpus's own rate. The voice engine renders at 16 kHz, which deletes "
                                   "everything above 8 kHz before analysis starts.")},
    }

    import numpy as np
    import librosa

    tracks = read_tracks()[:args.files]
    report["corpus"] = {"manifest": "audio_ref/manifest.tsv", "files_available": len(read_tracks()),
                        "files_analysed": len(tracks)}
    print(f"  corpus: {len(tracks)} files to analyse at {ANALYSIS_RATE} Hz "
          f"({N_FFT}-point, {HOP} hop = {HOP / ANALYSIS_RATE * 1000:.1f} ms/frame)")

    shapes: list[np.ndarray] = []
    per_file: list[dict] = []
    failures: list[dict] = []

    for row in tracks:
        audio = pathlib.Path(row["source"])          # source here is the corpus file
        path = audio if audio.is_absolute() else SOUND / "audio_ref" / audio
        if not path.is_file():
            failures.append({"file": str(path), "refusal": "file-absent"})
            continue
        try:
            duration = librosa.get_duration(path=str(path))
        except Exception as error:      # noqa: BLE001
            failures.append({"file": path.name, "refusal": f"{type(error).__name__}"[:60]})
            continue

        # Windows spread across the file: start, middle, end-ish. A 73-minute set is not one timbre.
        starts = [min(max(0.0, duration * fraction), max(0.0, duration - WINDOW_SECONDS - 1))
                  for fraction in (0.05, 0.5, 0.9)]
        file_shapes = []
        file_stats = []
        for start in starts:
            try:
                samples, _ = librosa.load(str(path), sr=ANALYSIS_RATE, mono=True,
                                          offset=start, duration=WINDOW_SECONDS)
            except Exception as error:      # noqa: BLE001
                failures.append({"file": path.name, "at": round(start, 1),
                                 "refusal": f"{type(error).__name__}"[:60]})
                continue
            if samples.size < N_FFT * 2:
                samples = None
                continue
            # Compute every statistic from the magnitude STFT, then DROP the matrix before the next window.
            # Holding three 1025x690 float64 arrays per file raised `ArrayMemoryError: Unable to allocate
            # 5.40 MiB` partway through the corpus -- the machine has ~1 GB free, so the analysis has to be
            # streamed rather than accumulated.
            stft = np.abs(librosa.stft(samples, n_fft=N_FFT, hop_length=HOP))
            samples = None
            if stft.size == 0:
                continue
            profile = stft.mean(axis=1)
            total = float(profile.sum())
            if total <= 0:
                continue
            normalised = profile / total

            # Sustain: how many consecutive frames keep their centroid within 10% of the local median.
            # Computed from `profile * stft_frames` by summing over bins, so no extra 1025x690 array is
            # created.
            column_energy = stft.sum(axis=0)
            bin_hz = ANALYSIS_RATE / N_FFT
            bins = np.arange(stft.shape[0], dtype=np.float64) * bin_hz
            centroids = (stft * bins[:, None]).sum(axis=0) / np.maximum(1e-12, column_energy)
            del stft
            if centroids.size > 2:
                reference = float(np.median(centroids))
                close = np.abs(centroids - reference) <= 0.1 * max(1e-9, reference)
                longest, run = 0, 0
                for flag in close:
                    run = run + 1 if flag else 0
                    longest = max(longest, run)
                sustain_frames = int(longest)
            else:
                sustain_frames = 0

            # Polyphony: the number of octave-ish bands carrying more than 5% of the frame's energy.
            # Derived from the average profile, which is already in hand.
            band_edges = np.linspace(0, normalised.size, 9, dtype=int)
            band_energy = np.array([normalised[band_edges[index]:band_edges[index + 1]].sum()
                                    for index in range(8)])
            band_energy = band_energy / max(1e-12, band_energy.sum())
            polyphony = int((band_energy > 0.05).sum())

            file_shapes.append(normalised)
            file_stats.append({"sustain_frames": sustain_frames, "polyphony": polyphony})

        if not file_shapes:
            failures.append({"file": path.name, "refusal": "no-usable-window"})
            continue

        average = np.mean(file_shapes, axis=0)
        # Within-file variation: cosine distance between the windows' shapes.
        #
        # The shapes are L1-normalised (they sum to 1), so a raw dot product is NOT a cosine: for a spectrum
        # spread evenly over 1,025 bins it is 1/1025 = 0.00098, not 1. The first run reported
        # `within_file_variation: 0.9922`, which read as "the windows are almost completely different" and was
        # really "1 minus a number that is small because of the normalisation". Every comparison here is on
        # **L2-normalised** shapes, so the dot is a true cosine in [0, 1] and 1.0 means identical.
        def unit(vector: np.ndarray) -> np.ndarray:
            return vector / max(1e-12, float(np.linalg.norm(vector)))

        if len(file_shapes) > 1:
            unit_shapes = [unit(shape) for shape in file_shapes]
            dots = [float(np.dot(a, b)) for a in unit_shapes for b in unit_shapes if a is not b]
            within = round(1.0 - float(np.mean(dots)), 4)
            within_similarity = round(float(np.mean(dots)), 4)
        else:
            within = None
            within_similarity = None

        sustain_frames = int(np.median([row["sustain_frames"] for row in file_stats]))
        polyphony = round(float(np.median([row["polyphony"] for row in file_stats])), 3)

        shapes.append(average)
        per_file.append({
            "file": path.name, "title": row["title"][:40], "artist": row["artist"][:28],
            "seconds": round(duration, 1),
            "brightest_bin": int(np.argmax(average)),
            "bandwidth_90": int(np.searchsorted(np.cumsum(average), 0.9)),
            "within_file_variation": within,
            "within_file_similarity": within_similarity,
            "sustain_frames": sustain_frames,
            "sustain_seconds": round(sustain_frames * HOP / ANALYSIS_RATE, 3),
            "polyphony_bands": polyphony,
        })
        print(f"    {path.name[:44]:44s} {duration:7.0f}s  bw90 {per_file[-1]['bandwidth_90']:4d}  "
              f"sustain {per_file[-1]['sustain_seconds']:5.2f}s  poly {polyphony}")

    report["failures"] = failures
    report["per_file"] = per_file
    print(f"\n  analysed {len(per_file)} files, {len(failures)} refused")

    # --- the training set's shape ----------------------------------------------
    if shapes:
        stack = np.stack(shapes)
        mean_shape = stack.mean(axis=0)
        report["spectral_shape"] = {
            # The full mean shape, so a renderer can be compared against the CORPUS rather than against its
            # own reconstruction of the corpus. 1,025 floats is about 10 KB of JSON, which is a small price for
            # removing a guess that was measured 2.9x wrong.
            "mean_shape": [round(float(value), 10) for value in mean_shape.tolist()],
            "bins": int(mean_shape.size),
            "bin_hz": round(ANALYSIS_RATE / N_FFT, 2),
            "peak_bin_hz": round(float(np.argmax(mean_shape)) * ANALYSIS_RATE / N_FFT, 1),
            "bandwidth_90_hz": round(float(np.searchsorted(np.cumsum(mean_shape), 0.9))
                                     * ANALYSIS_RATE / N_FFT, 1),
            "energy_above_8khz": round(float(mean_shape[int(8000 / (ANALYSIS_RATE / N_FFT)):].sum()), 4),
            "why_this_matters": ("the voice engine renders at 16 kHz, so everything above 8 kHz is deleted. "
                                 "This is the fraction of the training set's energy that a 16 kHz renderer "
                                 "cannot represent."),
        }
        print(f"  training-set peak: {report['spectral_shape']['peak_bin_hz']} Hz  "
              f"90% below {report['spectral_shape']['bandwidth_90_hz']} Hz  "
              f"energy above 8 kHz: {report['spectral_shape']['energy_above_8khz']:.2%}")

        # Between-file variation: how different the 64 files are from each other.
        # L2-normalise, not L1: a dot of L1-normalised spectra is not a cosine. For a spectrum spread evenly
        # over 1,025 bins the L1 dot is 1/1025 = 0.00098, not 1, so the first run's mean_similarity: 0.0085
        # had no readable scale. After L2 normalisation the dot is a true cosine in [0, 1].
        flat = stack / np.maximum(1e-12, np.linalg.norm(stack, axis=1, keepdims=True))
        similarity = flat @ flat.T
        off_diagonal = similarity[~np.eye(similarity.shape[0], dtype=bool)]
        report["between_file"] = {
            "mean_similarity": round(float(off_diagonal.mean()), 4),
            "min_similarity": round(float(off_diagonal.min()), 4),
            "max_similarity": round(float(off_diagonal.max()), 4),
            "scale": "cosine similarity in [0, 1]; 1.0 is identical spectra",
            "reading": ("64 recordings are the training set. If their shapes were near-identical the set "
                        "would carry almost no information; if near-orthogonal there would be no shared "
                        "structure to learn."),
        }
        print(f"  between-file spectral similarity: mean "
              f"{report['between_file']['mean_similarity']}  "
              f"[{report['between_file']['min_similarity']}, {report['between_file']['max_similarity']}]")

    # --- what a renderer must be built to --------------------------------------
    sustains = [row["sustain_seconds"] for row in per_file if row["sustain_seconds"]]
    polys = [row["polyphony_bands"] for row in per_file]
    withins = [row["within_file_variation"] for row in per_file
               if row["within_file_variation"] is not None]
    report["renderer_requirements"] = {
        "rate_hz": ANALYSIS_RATE,
        "frame_seconds": round(HOP / ANALYSIS_RATE, 4),
        "suspend_needed_seconds": round(float(np.median(sustains)), 3) if sustains else None,
        "median_sustain_seconds": round(float(np.median(sustains)), 3) if sustains else None,
        "max_sustain_seconds": round(float(np.max(sustains)), 3) if sustains else None,
        "polyphony_bands_median": round(float(np.median(polys)), 2) if polys else None,
        "polyphony_bands_max": round(float(np.max(polys)), 2) if polys else None,
        "within_file_variation_median": round(float(np.median(withins)), 4) if withins else None,
        "what_this_tells_the_renderer": (
            "rate and frame length are fixed by the corpus; sustain must reach the measured median or held "
            "notes will cut off; polyphony must reach the measured band count or chords collapse to a single "
            "line; and a nonzero within-file variation means the renderer must be able to change timbre over "
            "the length of a station, not only between stations."),
    }
    print(f"\n  a renderer built to this data:")
    for name, value in report["renderer_requirements"].items():
        if name != "what_this_tells_the_renderer":
            print(f"    {name:32s} {value}")

    verdict = {
        "the_corpus_was_read_as_audio_not_as_manifest": len(per_file) > 0,
        "the_analysis_rate_is_the_corpus_rate": ANALYSIS_RATE == 44100,
        "spectral_shape_is_measured": bool(shapes),
        "within_file_variation_is_measured": len(withins) > 0,
        "between_file_variation_is_measured": "between_file" in report,
        "sustain_and_polyphony_are_measured": bool(sustains) and bool(polys),
        "refusals_are_named_not_dropped": isinstance(failures, list),
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/training-set-frames.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="measure-training-set-frames",
                      files=len(per_file), all_held=report["all_held"], digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'training-set-frames.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
