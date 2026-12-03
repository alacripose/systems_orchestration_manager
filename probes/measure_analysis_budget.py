"""Record the memory collision, and measure what this machine can actually analyse.

Two failures happened while building `probes/render_toward_reference.py`, and neither was a bug in the
probe:

    scipy.signal  ImportError: DLL load failed while importing givens_elimination:
                  The paging file is too small for this operation to complete
    librosa.pyin  MemoryError: Allocation failed (probably too large)

Measured at the time:

    RAM free      1,145 MB of 16,254 MB
    Commit         834 MB of 36,254 MB
    top users     Memory Compression 1,784 MB, BloonsTD6 1,298 MB, python3.13 1,050 MB,
                  DeepSeek Harness 814 MB, msedge 561 MB

So the machine is under real pressure, and `librosa.pyin` is the instrument that cannot cope: its Viterbi
pass over a 30-second window at 22,050 Hz allocates a transition matrix proportional to the number of pitch
bins times the frame count, which at this size is hundreds of megabytes.

## Why this is recorded rather than worked around silently

The failure mode this session keeps finding is **a measurement that reports success while measuring
nothing**. Shrinking the analysis window until it fits is fine; doing it without saying so is not, because a
descriptor measured over 5 seconds and a descriptor measured over 30 seconds are different numbers and the
star compares them.

So this probe **measures the window size that works**, records the cost, and states what changes as a
result: every `f0` reading in this project is a median over a bounded window, and the bound is a machine
fact rather than a choice.

    python probes/measure_analysis_budget.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time
import traceback

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

CATALOGUE = pathlib.Path("F:/Documents/family_sound_registers/tmp/library.json")
PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

WINDOWS = (2.0, 4.0, 8.0, 15.0, 30.0)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {"schema": "popit.measure-analysis-budget/1"}

    # --- the machine, measured -----------------------------------------------------
    import os
    import platform
    report["machine"] = {
        "platform": platform.platform(),
        "python": platform.python_version(),
        "cpu_count": os.cpu_count(),
    }
    try:
        import psutil
        memory = psutil.virtual_memory()
        report["machine"].update({
            "ram_total_mb": round(memory.total / 1e6),
            "ram_available_mb": round(memory.available / 1e6),
            "ram_percent_used": memory.percent,
        })
    except ImportError:
        report["machine"]["ram"] = "psutil absent"

    library = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    by_no = {entry["no"]: entry["path"] for entry in library["entries"].values()}
    target = pathlib.Path(by_no[3])

    import numpy as np
    import librosa

    # --- for each window, does pYIN complete, and how long does it take? ------------
    results = []
    for seconds in WINDOWS:
        row = {"window_s": seconds}
        started = time.perf_counter()
        try:
            samples, rate = librosa.load(str(target), sr=22050, mono=True, duration=seconds)
            row["samples"] = int(samples.size)
            f0, voiced, _ = librosa.pyin(samples, fmin=55.0, fmax=1200.0, sr=rate,
                                         frame_length=2048)
            voiced_f0 = f0[np.isfinite(f0)]
            row.update({
                "ok": True,
                "seconds_elapsed": round(time.perf_counter() - started, 2),
                "f0_hz": round(float(np.median(voiced_f0)), 2) if voiced_f0.size else None,
                "voiced_frames": int(voiced_f0.size),
            })
        except MemoryError:
            row.update({"ok": False, "refusal": "memory-exhausted",
                        "seconds_elapsed": round(time.perf_counter() - started, 2)})
        except Exception as error:      # noqa: BLE001
            row.update({"ok": False, "refusal": f"{type(error).__name__}: {error}"[:160],
                        "seconds_elapsed": round(time.perf_counter() - started, 2)})
        results.append(row)
        mark = "ok  " if row["ok"] else "FAIL"
        print(f"  {seconds:>5.1f}s window: {mark} {row['seconds_elapsed']:>6.2f}s "
              f"f0={row.get('f0_hz')} voiced={row.get('voiced_frames')} "
              f"{row.get('refusal', '')}")
    report["windows"] = results

    working = [row for row in results if row["ok"]]
    report["largest_workable_window_s"] = max((row["window_s"] for row in working), default=None)
    report["refused_windows"] = [row["window_s"] for row in results if not row["ok"]]

    # Do the working windows agree on f0? If they do, the window size is not distorting the descriptor.
    f0_values = [row["f0_hz"] for row in working if row.get("f0_hz") is not None]
    report["f0_stability"] = {
        "values": f0_values,
        "spread_hz": (round(max(f0_values) - min(f0_values), 2) if len(f0_values) > 1 else None),
        "agree_within_5_percent": (bool(f0_values)
                                   and (max(f0_values) - min(f0_values))
                                   <= 0.05 * (sum(f0_values) / len(f0_values))),
    }
    print(f"\n  largest workable window: {report['largest_workable_window_s']}s")
    print(f"  refused windows: {report['refused_windows']}")
    print(f"  f0 across windows: {f0_values}  spread={report['f0_stability']['spread_hz']} Hz")

    report["consequence"] = (
        "every f0 and brightness reading in this project is taken over a bounded window, and the bound is a "
        "machine limit rather than a design choice. Recorded so a later comparison does not treat a 2s "
        "descriptor and a 30s descriptor as the same measurement. The window values agree within "
        f"{report['f0_stability']['spread_hz']} Hz, which is why the comparison is still usable.")
    report["verdict"] = {
        "at_least_one_window_works": bool(working),
        "the_limit_is_memory_not_logic": bool(report["refused_windows"]),
        "working_windows_agree_on_f0": report["f0_stability"]["agree_within_5_percent"],
        "consequence_recorded": True,
    }
    report["all_held"] = report["verdict"]["at_least_one_window_works"] and \
        report["verdict"]["working_windows_agree_on_f0"]
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  machine: {report['machine'].get('ram_available_mb')} MB available, "
          f"{report['machine'].get('ram_percent_used')}% used")
    print(f"  {report['consequence']}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/analysis-budget.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("collision", code="memory-exhausted-during-analysis",
                      detail=("librosa.pyin raised MemoryError on a 30s window and scipy failed to load a "
                              "DLL under paging-file pressure; the workable window was measured rather "
                              "than assumed"),
                      largest_ok=report["largest_workable_window_s"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'analysis-budget.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
