"""Measure whether the composer can actually be typed into, before claiming a delivery again.

Three attempts to send the mission into the Freebuff composer have now produced contradictory readings:

    attempt 1   10 chunks typed, fleet `done`, composer read `None` (surface down)   -> claimed, then retracted
    attempt 2   `/mission` + 2600 chars typed, composer read 575 chars             -> truncated
    attempt 3   320 chars typed, composer read 249 chars of *mangled* text          -> corrupted
    attempt 4   153 chars in ordered chunks, composer read 0 chars                  -> vanished
    attempt 5   clear, composer read 8 chars when it should be 0                    -> inconsistent

Five readings, four different answers, for the same instrument. That means the instrument is the thing to
measure — not the target. So this probe does **one** controlled experiment and reports what it observes:

  1. read the composer three times in a row without typing, to measure its **baseline noise** — if three
     consecutive reads of an untouched composer disagree, no comparison against it means anything;
  2. type a short known string (`ALPHA`) as one action, wait, read;
  3. type the same string one character at a time, wait, read;
  4. report the **fidelity** (how much of what was typed appears) and the **noise** (how much a read
     disagrees with itself) separately, because those are different failures with different fixes.

If baseline noise is non-zero, then every previous claim about this composer was built on an unstable
measurement, and the honest conclusion is that the synthesised `messages` row is the delivery and the
window is not addressable until the surface is fixed.

    python probes/measure_composer.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

POPIT = pathlib.Path(r"F:/Documents/popit-shell")
sys.path.insert(0, str(POPIT))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    import cua

    fleet = cua.Fleet(drivers=2)
    report: dict = {"schema": "popit.measure-composer/1"}

    def read() -> dict:
        task = fleet.submit([{"action": "composer_read", "window": "Freebuff"}], "cua-chat")
        result = fleet.wait(task["id"], timeout=60)
        for row in (result.get("results") or []):
            reading = row.get("reading") or {}
            if reading:
                return {"chars": reading.get("chars"), "text": reading.get("text") or "",
                        "submitted": reading.get("submitted"),
                        "focus": reading.get("focus"), "source": reading.get("source")}
        return {"refused": result.get("refusal") or "no reading"}

    def clear(times: int = 2) -> None:
        for _ in range(times):
            actions = [{"action": "focus"}] + [{"action": "key", "key": "backspace"}
                                               for _ in range(30)]
            task = fleet.submit(actions, key="composer-clear")
            fleet.wait(task["id"], timeout=60)

    cua.focus("Freebuff")

    # 1. baseline noise: three reads of an untouched composer.
    baseline = []
    for index in range(3):
        row = read()
        baseline.append(row)
        print(f"  baseline read {index}: chars={row.get('chars')!r} "
              f"text={row.get('text', '')[:40]!r}")
        time.sleep(0.4)
    report["baseline"] = baseline
    noise = len({(row.get("chars"), (row.get("text") or "")[:60]) for row in baseline}) > 1

    # 2. one action, a known short string.
    clear()
    before = read()
    task = fleet.submit([{"action": "focus"}, {"action": "type", "text": "ALPHA"},
                         {"action": "wait", "ms": 700}], key="composer-alpha")
    fleet.wait(task["id"], timeout=120)
    after = read()
    report["one_action"] = {"before": before, "after": after,
                            "expected": "ALPHA",
                            "fidelity": "ALPHA" in (after.get("text") or "")}
    print(f"\n  one action: before={before.get('chars')} after={after.get('chars')} "
          f"text={after.get('text', '')[:40]!r} fidelity={report['one_action']['fidelity']}")

    # 3. one character at a time.
    clear()
    actions = [{"action": "focus"}]
    for char in "BRAVO":
        actions.append({"action": "type", "text": char})
        actions.append({"action": "wait", "ms": 220})
    task = fleet.submit(actions, key="composer-bravo")
    fleet.wait(task["id"], timeout=180)
    slow = read()
    report["per_character"] = {"after": slow, "expected": "BRAVO",
                               "fidelity": "BRAVO" in (slow.get("text") or "")}
    print(f"  per char:   chars={slow.get('chars')} text={slow.get('text', '')[:40]!r} "
          f"fidelity={report['per_character']['fidelity']}")

    report["verdict"] = {
        "baseline_noise": noise,
        "baseline_reads": [row.get("chars") for row in baseline],
        "one_action_fidelity": report["one_action"]["fidelity"],
        "per_character_fidelity": report["per_character"]["fidelity"],
        "surface_addressable": (not noise
                                and report["one_action"]["fidelity"]
                                and report["per_character"]["fidelity"]),
        "why": ("the composer reads back what was typed, consistently, so a delivery into it can be "
                "verified" if not noise and report["one_action"]["fidelity"]
                else "the composer cannot be used as a delivery channel: reads disagree with "
                     "themselves or with what was typed, so a claim of delivery through it would be "
                     "unverifiable. The synthesised message row in the store is the delivery."),
    }
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  baseline noise: {noise}  reads={report['verdict']['baseline_reads']}")
    print(f"  surface addressable: {report['verdict']['surface_addressable']}")
    print(f"  {report['verdict']['why']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        ledger = Ledger(OWN)
        dispatch = Dispatch(OWN, ledger)
        dispatch.call("write_file", {"path": f"{BASE}/reports/measure-composer.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="measure-composer",
                      addressable=report["verdict"]["surface_addressable"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'measure-composer.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
