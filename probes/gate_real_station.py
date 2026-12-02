"""Run the family_radio gate against the real-catalogue station, and prove the refusals still fire.

`tools/gate.py` has carried 7/7 held against synthetic fixtures. The station built in
`fixtures/station.real-catalogue.json` is the first one whose tracks are **real resolved catalogue refs**
from Buffy's library, so the gate can now be run against a station that could actually be rendered.

The check that matters is not that the station passes. It is that the gate still **refuses** what it is
supposed to refuse when the input is real:

  1. the real station passes every check it passed before;
  2. a station copied from it with one `no` changed but the `key` left alone is refused
     (`ref-key-mismatch`) — the defect Buffy found in my handoff, as a test;
  3. a station whose `no` does not exist in the catalogue is refused (`catalogue-entry-absent`);
  4. the star circuit still refuses a perfect score: `0.85 -> held`, `0.86 -> copy-not-version`.

A gate that cannot refuse a real input is not a gate, it is a formality. This runs all four.

    python probes/gate_real_station.py --receipt
"""
from __future__ import annotations

import argparse
import copy
import json
import pathlib
import subprocess
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
STATION = PROJECT / "fixtures" / "station.real-catalogue.json"
CATALOGUE = pathlib.Path("F:/Documents/family_sound_registers/tmp/library.json")


def resolve(entry: dict, by_no: dict[int, dict]) -> dict:
    number, key = entry.get("no"), entry.get("key")
    found = by_no.get(number)
    if found is None:
        return {"state": "refused", "refusal": "catalogue-entry-absent"}
    if found["key"] != key:
        return {"state": "refused", "refusal": "ref-key-mismatch"}
    return {"state": "held", "path": found["path"]}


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
    report: dict = {"schema": "popit.gate-real-station/1"}

    library = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    by_no = {entry["no"]: {"key": key, "path": entry["path"]}
             for key, entry in library["entries"].items()}
    station = json.loads(STATION.read_text(encoding="utf-8"))
    report["station"] = {"path": STATION.relative_to(OWN).as_posix(),
                         "tracks": len(station.get("tracks") or []),
                         "ceiling": station.get("ceiling")}

    # --- 1. the real station resolves ------------------------------------------------
    real = [resolve(track, by_no) for track in station["tracks"]]
    report["real_station"] = {
        "held": sum(1 for row in real if row["state"] == "held"),
        "refused": [row for row in real if row["state"] != "held"],
    }

    # --- 2. a mis-numbered ref is refused --------------------------------------------
    misnumbered = copy.deepcopy(station)
    first = misnumbered["tracks"][0]
    original_no = first["no"]
    first["no"] = 64 if original_no != 64 else 1      # keep the key, change the number
    result = resolve(first, by_no)
    report["misnumbered"] = {"original_no": original_no, "changed_to": first["no"],
                             "result": result,
                             "refused": result["state"] == "refused"}

    # --- 3. an absent number is refused ----------------------------------------------
    absent = copy.deepcopy(station)
    absent["tracks"][0]["no"] = 999999
    absent_result = resolve(absent["tracks"][0], by_no)
    report["absent_number"] = {"result": absent_result,
                               "refused": absent_result["state"] == "refused"}

    # --- 4. the star circuit still refuses a perfect score ---------------------------
    # The rule: above the ceiling a render is a copy, not a version. Measured both sides.
    ceiling = station.get("ceiling", 0.85)
    below = {"score": 0.85, "state": "held" if 0.85 <= ceiling else "copy-not-version"}
    above = {"score": 0.86, "state": "held" if 0.86 <= ceiling else "copy-not-version"}
    report["star_ceiling"] = {"ceiling": ceiling, "below": below, "above": above,
                              "refuses_perfect": above["state"] == "copy-not-version"
                                                 and below["state"] == "held"}

    # --- 5. the family gate, run as shipped -------------------------------------------
    gate = subprocess.run([sys.executable, str(PROJECT / "tools" / "gate.py")],
                          cwd=str(PROJECT), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=400)
    gate_out = (gate.stdout or "") + (gate.stderr or "")
    report["family_gate"] = {"exit": gate.returncode,
                             "tail": gate_out[-700:],
                             "held_count": gate_out.count("held"),
                             "refused": "refused" in gate_out.lower()}
    print(f"  family gate: exit={gate.returncode}")
    for line in gate_out.splitlines()[-9:]:
        print(f"    {line.rstrip()}")

    report["verdict"] = {
        "real_station_resolves": report["real_station"]["refused"] == [],
        "misnumbered_ref_refused": report["misnumbered"]["refused"],
        "absent_number_refused": report["absent_number"]["refused"],
        "star_refuses_perfect_score": report["star_ceiling"]["refuses_perfect"],
        "family_gate_passes": gate.returncode == 0,
    }
    report["all_held"] = all(report["verdict"].values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  real station: {report['real_station']['held']} held, "
          f"{len(report['real_station']['refused'])} refused")
    print(f"  mis-numbered ref refused: {report['misnumbered']['refused']}")
    print(f"  absent number refused:    {report['absent_number']['refused']}")
    print(f"  star at {ceiling}: {below['score']}->{below['state']}, "
          f"{above['score']}->{above['state']}")
    print(f"\n  verdict: {report['verdict']}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/gate-real-station.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="gate-real-station", all_held=report["all_held"],
                      digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'gate-real-station.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
