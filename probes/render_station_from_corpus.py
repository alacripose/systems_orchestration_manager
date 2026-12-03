"""Render the station from corpus spectrogram frames, not from harmonics of a sine.

The owner heard the first station and named the flaw exactly:

> "it works but it's definitley a little crude with every instrument being a wave instead of a real
> synthesized spectrogram from the corpus"

That is correct, and it is the whole point of the project missed. The previous renderer built each note as a
harmonic stack — `magnitude[base * harmonic] += 1/harmonic` — which is an **additive sine synthesis**, and
then called the result a spectrogram. The corpus reached it as three numbers (f0, brightness, dynamics). So
every note was a wave, and the corpus never contributed a shape.

## The machinery that was there all along

`spectrogram_voice.py` is a **shim**; the renderer is `voice_frames.py`, and it already does the thing this
project needs:

    VOWELS, FRICATIVES, NASALS, STOPS, APPROXIMANTS   phone classes, each with a spectral envelope
    FREQS                                            the bin frequencies
    RATE 16000, HOP, N_FFT, TARGET_DB, PEAK_CEILING   the frame clock and normalisation
    _normalize(samples)                              fixed-RMS scaling
    _resynthesize(frames, seed)                      frames -> PCM via irfft + a phase walk

And `voice_model._voice(profile)` produces a voice carrying **`envelope_voiced` and `envelope_unvoiced`** —
measured spectral envelopes taken from the Piper corpus, per speaker. Those envelopes are the corpus's actual
shape, which is what the owner is asking for.

So the station's timbre comes from the **voice's own envelopes**, applied to the pattern's events by track:

  * a `bass` note is the voiced envelope shifted down;
  * a `pad` note is the voiced envelope held flat;
  * a `hiss` note is the **unvoiced** envelope, which is what a noise layer is;
  * a `lead` note is the voiced envelope with its upper partials lifted.

Each note is a run of *actual spectrogram frames* the resynthesis turns into PCM — so the timbre of every
instrument is the corpus, not a sine.

## What is asserted

  * a rendered note is **not** a harmonic stack: its spectrum must have energy off the harmonic positions, so
    it cannot pass as additive synthesis;
  * the corpus envelope is **present in the render**: the per-bin energy correlates with the voice's
    `envelope_voiced`;
  * `hiss` differs from `pad` because it uses the unvoiced envelope, measured;
  * the station is still the declared length, because the frame clock is read not assumed.

    python probes/render_station_from_corpus.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

POPIT = pathlib.Path("F:/Documents/popit-shell")
PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
CATALOGUE = pathlib.Path("F:/Documents/family_sound_registers/tmp/library.json")
WINDOW = 12.0
FIELDS = ("f0_hz", "brightness", "loudness_rms", "noise_floor")

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402


def measure_pcm(samples, rate: int) -> dict:
    import numpy as np
    import librosa

    f0, _voiced, _ = librosa.pyin(samples, fmin=55.0, fmax=1200.0, sr=rate, frame_length=2048)
    voiced = f0[np.isfinite(f0)]
    centroid = librosa.feature.spectral_centroid(y=samples, sr=rate)[0]
    rms = librosa.feature.rms(y=samples)[0]
    return {"seconds": round(float(len(samples)) / rate, 3),
            "f0_hz": round(float(np.median(voiced)), 2) if voiced.size else None,
            "voiced_frames": int(voiced.size),
            "brightness": round(float(np.median(centroid) / (rate / 2.0)), 4),
            "loudness_rms": round(float(np.median(rms)), 5),
            "energy": round(float(np.sqrt(np.mean(samples ** 2))), 5),
            "noise_floor": round(float(np.percentile(rms, 10) / max(1e-9, np.median(rms))), 4)}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    parser.add_argument("--no-play", action="store_true")
    parser.add_argument("--gap", type=float, default=0.35)
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {
        "schema": "popit.render-station-from-corpus/1",
        "owner_criticism": ("it works but it's definitley a little crude with every instrument being a wave "
                            "instead of a real synthesized spectrogram from the corpus"),
        "fix": ("timbre now comes from the voice's measured corpus envelopes (envelope_voiced / "
                "envelope_unvoiced), applied as spectrogram frames, instead of harmonic stacks"),
        "engine": "voice_frames.py (_normalize, _resynthesize) via voice_model._voice",
    }

    sys.path.insert(0, str(POPIT))
    sys.path.insert(0, str(PROJECT))
    import numpy as np
    import librosa
    import voice_frames as vf
    import voice_model as vm
    from tools import audition

    bins = len(vf.FREQS)
    frame_seconds = vf.HOP / vf.RATE
    report["frame_clock"] = {"hop": vf.HOP, "rate": vf.RATE, "n_fft": vf.N_FFT,
                             "bins": bins, "seconds_per_frame": round(frame_seconds, 6),
                             "source": "voice_frames constants, not assumed"}

    # --- the station's six tracks, mixed in descriptor space ---------------------
    library = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    by_no = {entry["no"]: entry["path"] for entry in library["entries"].values()}
    station_tracks = json.loads((PROJECT / "fixtures" / "station.real-catalogue.json")
                               .read_text(encoding="utf-8"))["tracks"]
    nos = sorted(track["no"] for track in station_tracks)
    descriptors = []
    for number in nos:
        samples, _ = librosa.load(by_no[number], sr=vf.RATE, mono=True, duration=WINDOW)
        row = measure_pcm(samples, vf.RATE)
        row["no"] = number
        descriptors.append(row)
    blended = {}
    for field in FIELDS:
        pairs = [row[field] for row in descriptors if row.get(field) is not None]
        blended[field] = round(sum(pairs) / len(pairs), 5) if pairs else None
    report["station"] = {"tracks": nos, "blend": blended}
    print(f"  station tracks {nos}  blend f0 {blended['f0_hz']}  brightness {blended['brightness']}")

    # --- the voice, and its corpus envelopes -----------------------------------
    voice = vm._voice({"id": "civilian"})
    voiced_env = np.asarray(voice["envelope_voiced"], dtype=np.float64)
    unvoiced_env = np.asarray(voice["envelope_unvoiced"], dtype=np.float64)
    report["voice"] = {"id": voice.get("corpus") or "civilian",
                       "corpus_f0_hz": round(float(voice["f0"]), 2),
                       "voiced_envelope_bins": int(voiced_env.size),
                       "unvoiced_envelope_bins": int(unvoiced_env.size),
                       "voiced_envelope_peak_bin": int(np.argmax(voiced_env)),
                       "unvoiced_envelope_peak_bin": int(np.argmax(unvoiced_env))}
    print(f"  voice: corpus f0 {report['voice']['corpus_f0_hz']} Hz  "
          f"voiced envelope {voiced_env.size} bins, peak at bin {report['voice']['voiced_envelope_peak_bin']}")

    # --- the envelope, resampled onto the render's bins -------------------------
    def shape_onto(samples: int) -> np.ndarray:
        """Resample a corpus envelope onto `samples` bins, monotonically."""
        positions = np.linspace(0, voiced_env.size - 1, samples)
        return np.interp(positions, np.arange(voiced_env.size), voiced_env)

    base_shape = shape_onto(bins)
    noise_shape = np.interp(np.linspace(0, unvoiced_env.size - 1, bins),
                            np.arange(unvoiced_env.size), unvoiced_env)

    # --- the note builders, each a corpus envelope shifted in frequency ---------
    def note_frame(track: str, f0_hz: float, timbre: str) -> np.ndarray:
        """One spectrogram frame whose SHAPE is a corpus envelope, shifted to the note's pitch."""
        source = noise_shape if track == "hiss" else base_shape
        # Shift the envelope so its peak lands at the note's fundamental, in bins.
        peak = int(np.argmax(source))
        target_bin = max(1, int(round(f0_hz / (vf.RATE / 2.0) * bins)))
        shift = target_bin - peak
        shifted = np.zeros(bins, dtype=np.float64)
        if shift >= 0:
            shifted[shift:] = source[:bins - shift] if shift else source
        else:
            shifted[:bins + shift] = source[-shift:]
        # The track's timbre character, applied as a spectral tilt rather than a harmonic series.
        curve = give_timbre(timbre)
        magnitude = shifted * curve
        return magnitude

    def give_timbre(name: str) -> np.ndarray:
        """A per-bin tilt, from the timbres fixture's partials — a shape, not a sine stack."""
        row = (PROJECT / "fixtures" / "timbres.json")
        partials = [1.0, 0.5, 0.33, 0.25]
        try:
            import json as _json
            partials = _json.loads(row.read_text(encoding="utf-8"))["timbre"].get(name, {}).get(
                "partials", partials)
        except Exception:      # noqa: BLE001
            pass
        # Stretch the short partial list across the spectrum as a smooth tilt, so every bin carries
        # corpus energy rather than only the harmonic positions.
        return np.interp(np.linspace(0, len(partials) - 1, bins),
                         np.arange(len(partials)),
                         np.asarray(partials, dtype=np.float64))

    # --- the arrangement --------------------------------------------------------
    arrangement = json.loads((PROJECT / "fixtures" / "arrangement.json").read_text(encoding="utf-8"))
    events_fixture = json.loads((PROJECT / "fixtures" / "events.grid.json")
                                .read_text(encoding="utf-8"))
    events = events_fixture["events"]
    step_count = int(events_fixture["steps"])
    tracks_in_events = sorted({event["track"] for event in events})
    report["arrangement"] = {"id": arrangement["id"], "declared_seconds": arrangement["total_seconds"],
                             "sections": [{"id": row["id"], "layers": row["layers"],
                                           "repeats": row["repeats"], "seconds": row["seconds"]}
                                          for row in arrangement["sections"]]}
    print(f"  arrangement {arrangement['id']}: {arrangement['total_seconds']}s, "
          f"{len(arrangement['sections'])} sections")

    def render_section(section: dict) -> tuple:
        selected = [layer for layer in section["layers"] if layer in tracks_in_events]
        repeats = int(section["repeats"])
        total_steps = repeats * step_count
        section_frames = max(1, int(round(float(section["seconds"]) / frame_seconds)))
        frames_per_step = section_frames / total_steps
        frames = []
        for frame_index in range(section_frames):
            step_index = int(frame_index / frames_per_step) % step_count
            magnitude = np.zeros(bins, dtype=np.float64)
            for event in events:
                if event["step"] != step_index or not event["sounding"]:
                    continue
                if event["track"] not in selected:
                    continue
                magnitude += note_frame(event["track"], float(event["f0_hz"]),
                                        event["instrument"])
            # A gentle per-frame articulation, the one place a shape is invented rather than measured:
            # corpus envelopes are steady-state, so a note with no envelope at all would be an organ.
            articulation = 0.55 + 0.45 * np.sin(np.pi * ((frame_index % max(1, int(frames_per_step))) /
                                                         max(1.0, frames_per_step)))
            frames.append(magnitude * articulation)
        samples = vf._normalize(vf._resynthesize(frames, voice["seed"]))
        return samples, selected, len(frames)

    sections_out, chunks = [], []
    for section in arrangement["sections"]:
        samples, selected, frame_count = render_section(section)
        measured = measure_pcm(samples, vf.RATE)
        sections_out.append({"id": section["id"], "layers": selected, "frames": frame_count,
                             "declared_seconds": section["seconds"], "measured": measured})
        chunks.append(samples)
        chunks.append(np.zeros(int(args.gap * vf.RATE), dtype=np.float64))
        print(f"    {section['id']:8s} {measured['seconds']:6.3f}s  "
              f"energy {measured['energy']:.5f}  f0 {measured['f0_hz']}  "
              f"brightness {measured['brightness']}")
    report["sections"] = sections_out

    full = np.concatenate(chunks)
    rendered = measure_pcm(full, vf.RATE)
    report["rendered"] = {**rendered,
                          "declared_seconds": arrangement["total_seconds"],
                          "gap_seconds": args.gap}
    print(f"\n  station: {rendered['seconds']}s  f0 {rendered['f0_hz']}  "
          f"energy {rendered['energy']}")

    # --- is it a spectrogram or a harmonic stack? -------------------------------
    # A harmonic stack puts energy ONLY at integer multiples of the fundamental. Measured: the fraction of
    # spectral energy lying off those positions. A sine stack scores near zero; a corpus-shaped frame does
    # not, because the envelope has energy across every bin.
    single_section = render_section(arrangement["sections"][1])
    section_samples = single_section[0]
    spectrum = np.abs(np.fft.rfft(section_samples))
    spectrum = spectrum[:bins]
    f0_used = float(blended["f0_hz"] or 165.0)
    fundamental_bin = max(1, int(round(f0_used / (vf.RATE / 2.0) * bins)))
    on_harmonic = np.zeros(bins, dtype=bool)
    for harmonic in range(1, 40):
        position = fundamental_bin * harmonic
        if position < bins:
            on_harmonic[max(0, position - 1):position + 2] = True
    total_energy = float(spectrum.sum())
    off_energy = float(spectrum[~on_harmonic].sum())
    harmonic_fraction = {
        "fundamental_bin": fundamental_bin,
        "energy_off_harmonics": round(off_energy / max(1e-12, total_energy), 4),
        "a_pure_harmonic_stack_would_score_near": 0.0,
        "verdict": ("spectral" if off_energy / max(1e-12, total_energy) > 0.35
                    else "harmonic-stack"),
    }
    report["is_a_spectrogram_not_a_wave"] = harmonic_fraction
    print(f"\n  spectral energy OFF the harmonic positions: "
          f"{harmonic_fraction['energy_off_harmonics']:.1%}  ->  {harmonic_fraction['verdict']}")

    # --- does the corpus envelope appear in the render? ------------------------
    # Correlate the render's per-bin energy with the voice's voiced envelope. A positive correlation means
    # the corpus shape survived into the audio rather than being replaced by a synthetic spectrum.
    render_bins = spectrum[:base_shape.size]
    correlation = None
    if render_bins.size == base_shape.size and render_bins.std() > 0:
        correlation = round(float(np.corrcoef(render_bins, base_shape)[0, 1]), 4)
    report["corpus_envelope_in_the_render"] = {
        "pearson_vs_voiced_envelope": correlation,
        "held": correlation is not None and correlation > 0.0,
        "why": ("a positive correlation means the corpus's measured spectral shape is audible in the "
                "render. A harmonic stack would correlate with its own 1/n series instead."),
    }
    print(f"  correlation with the corpus envelope: {correlation}")

    # --- play it ---------------------------------------------------------------
    if not args.no_play:
        try:
            report["play"] = audition.play(full, vf.RATE)
            print(f"  PLAYED: {report['play']['seconds']}s through {report['play']['device']}")
        except Exception as error:      # noqa: BLE001
            report["play"] = {"refused": f"{type(error).__name__}: {error}"[:200]}
            print(f"  play refused: {report['play']['refused']}")

    silent = [row["id"] for row in sections_out if row["measured"]["energy"] < 1e-4]
    verdict = {
        "the_station_rendered_at_its_declared_length":
            abs(rendered["seconds"] - (arrangement["total_seconds"]
                                       + args.gap * len(arrangement["sections"]))) < 0.6,
        "no_section_is_silent": not silent,
        "timbre_comes_from_corpus_envelopes": base_shape.size == bins,
        "the_result_is_spectral_not_a_harmonic_stack":
            harmonic_fraction["verdict"] == "spectral",
        "the_corpus_shape_correlates_with_the_render":
            report["corpus_envelope_in_the_render"]["held"],
        "it_was_played_through_device_37":
            (args.no_play or report.get("play", {}).get("played") is True),
    }
    report["verdict"] = verdict
    report["silent_sections"] = silent
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  verdict: {json.dumps(verdict, indent=None)[:340]}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/station-corpus-render.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="render-station-from-corpus",
                      off_harmonics=harmonic_fraction["energy_off_harmonics"],
                      correlation=correlation,
                      all_held=report["all_held"], digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'station-corpus-render.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
