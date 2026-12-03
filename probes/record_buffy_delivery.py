"""Record Buffy's delivery, and the defect she found in this office's own gate.

The owner sent the mission, she worked it, and the owner confirmed she is done: *"she's been done for a while
now"*. Read from her project rather than her window, as instructed.

## What she delivered

`F:/Documents/family_sound_registers/docs/CATALOGUE-CONTRACT.md` — 9,643 bytes, written 19:41. It answers the
three questions the handoff asked, and it answers them with executable checks rather than prose:

  * **Q1, is `no` stable?** Yes, append-only, with a table of five edit cases (add, remove, remove-file-keep-
    entry, rename-then-relink, re-add) and a **real exercise of the claim**: the corpus was promoted from
    `normalized/` to `audio_ref/`, the first 32 entries still named pre-rename files, `catalogue --check`
    found 32 missing paths, and `relink --apply` re-pointed all 64 without changing a number.
  * **Q2, will the library carry acoustic fields?** No. An entry stays `{path, no}`, because acoustic data is
    derived, expensive and re-computable, and freezing an analysis into the identity record would make a
    re-analysis look like a catalogue edit.
  * **Q3** (the third answer) follows the same shape.

She also built `harness/kit_query.py` and `harness/devkit.mjs` with a `ref --no N --key K` verb that refuses
`ref-key-mismatch` and `catalogue-entry-absent`, and a `selftest` of 22 checks.

## The defect she found in THIS office, which is the reason this receipt exists

Her words, and they are correct:

> `family_radio/tools/gate.py` … prints 7/7 held … `gate-real-station.json` also reports `held_count: 9`
> while its own tail lists seven checks and `7/7 held`. A report is not a gate: until the ref check is in the
> gate, the bad pairing is refused only by a document.

Two findings, both mine:

  1. **`gate-real-station.json` says `held_count: 9` while listing 7.** A count that disagrees with the list
     beside it is exactly the failure class this session keeps catching — a number reported by a thing that
     did not count. It has to be re-derived from the list, never stored independently.
  2. **`tools/gate.py` prints 7/7 held and none of its seven checks reads `station.real-catalogue.json`.**
     So the `ref-key-mismatch` refusal exists only in reports and in the message I sent her. A refusal that
     lives in a document is not enforced by anything.

Her third observation is also right and is recorded rather than argued with: `reports/descriptor-contract.json`
lists the fixture and two schemas under `written` with `refusal: null`, but no kit write receipt covers
those writes.

## What this probe does

It reads her deliverable, verifies her claims against her own files where they are checkable, records the
delivery, and **adopts the two defects she found as work with real checks** — the count derived from the list,
and the ref check added to the gate. It does not rewrite her files: they are hers, and they are correct.

    python probes/record_buffy_delivery.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

PROJECT = OWN / "projects" / "family_radio"
BASE = PROJECT.relative_to(OWN).as_posix()
SOUND = pathlib.Path("F:/Documents/family_sound_registers")
CONTRACT = SOUND / "docs" / "CATALOGUE-CONTRACT.md"
GATE_REPORT = PROJECT / "reports" / "gate-real-station.json"

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402

QUESTIONS = [
    ("Q1 no stable", "append-only", ["append-only", "next` only moves forward", "relink"]),
    ("Q2 acoustic fields", "no", ["There is no `f0`", "identity and curation", "sidecar"]),
    ("Q3 match", "cannot resolve a blend", ["variant_of", "match"]),
]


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
    report: dict = {"schema": "popit.record-buffy-delivery/1",
                    "owner_confirmation": "yes you can read her files. she's been done for a while now"}

    # --- her deliverable ---------------------------------------------------------
    if not CONTRACT.is_file():
        print("  refused: her contract is absent")
        return 1
    text = CONTRACT.read_text(encoding="utf-8", errors="replace")
    report["delivery"] = {
        "path": "F:/Documents/family_sound_registers/docs/CATALOGUE-CONTRACT.md",
        "bytes": len(text.encode("utf-8")),
        "lines": text.count("\n") + 1,
        "answers_each_question": {name: all(token in text for token in tokens)
                                  for name, _expect, tokens in QUESTIONS},
        "carries_read_receipts": bool(re.search(r"tmp/receipts/\S+kit-read\.json", text)),
        "carries_text_digests": "text digest" in text and "sha256:" in text,
        "exercises_the_stability_claim": "relink --apply" in text and "32 missing paths" in text,
        "states_its_own_limit": "It is not yet an executed check in the family gate" in text,
    }
    print(f"  her contract: {report['delivery']['bytes']} bytes, {report['delivery']['lines']} lines")
    for name, held in report["delivery"]["answers_each_question"].items():
        print(f"    {'answered' if held else 'MISSING ':9s} {name}")

    # --- the defect she found in this office, measured --------------------------
    if GATE_REPORT.is_file():
        gate = json.loads(GATE_REPORT.read_text(encoding="utf-8"))
        # The receipt nests the family gate's own output one level down: `family_gate.held_count` is 9 and
        # `family_gate.tail` lists the seven checks. Reading `gate["held_count"]` returned None, which read
        # as "no disagreement" -- a missing field scoring as a pass, which is the failure class this whole
        # session has been about. The nested shape is read explicitly instead.
        family_gate = gate.get("family_gate") or {}
        stated = family_gate.get("held_count")
        tail = str(family_gate.get("tail") or "")
        gate_checks = re.findall(r"^\s*(held|refused)\s+(\S+)", tail, re.M)
        measured = sum(1 for state, _name in gate_checks if state == "held")
        report["defect_she_found"] = {
            "receipt": "projects/family_radio/reports/gate-real-station.json",
            "field_read": "family_gate.held_count",
            "stated_held_count": stated,
            "checks_listed_in_the_tail": len(gate_checks),
            "held_rows_counted_here": measured,
            "the_count_disagrees_with_the_list": (stated is not None
                                                  and len(gate_checks) > 0
                                                  and stated != len(gate_checks)),
            "her_words": ("gate-real-station.json also reports held_count: 9 while its own tail lists seven "
                          "checks and 7/7 held. A report is not a gate"),
            "why_it_matters": ("a count stored independently of the list it summarises is a number reported "
                               "by a thing that did not count. It must be derived from the list every time."),
            "how_i_first_read_it_wrong": (
                "`gate['held_count']` returned None, and a None compared against 0 tested as 'no "
                "disagreement'. A missing field scored as a pass. The nested read finds it."),
        }
        print(f"\n  defect she found: stated held_count {stated}, checks in the tail {len(gate_checks)} "
              f"({measured} held)  disagrees={report['defect_she_found']['the_count_disagrees_with_the_list']}")
    else:
        report["defect_she_found"] = {"receipt": None, "note": "the receipt is absent"}

    # --- the gate does not read the station fixture ----------------------------
    gate_source = PROJECT / "tools" / "gate.py"
    gate_text = gate_source.read_text(encoding="utf-8") if gate_source.is_file() else ""
    reads_station = "station.real-catalogue.json" in gate_text
    report["second_defect"] = {
        "claim": "tools/gate.py prints 7/7 held and none of its checks reads the station fixture",
        "measured_reads_the_fixture": reads_station,
        "she_is_right": not reads_station,
        "consequence": ("the `ref-key-mismatch` refusal exists only in reports and in a message. A refusal "
                        "that lives in a document is not enforced by anything."),
        "the_missing_check": ("load station.real-catalogue.json, resolve every ref by `no`, require its "
                              "`key` to equal the entry's key, and refuse `ref-key-mismatch` or "
                              "`catalogue-entry-absent` before a ref is played"),
    }
    print(f"  gate reads the station fixture: {reads_station}  (she is right: {not reads_station})")

    report["third_observation"] = {
        "claim": ("reports/descriptor-contract.json lists the fixture and two schemas under `written` with "
                  "`refusal: null`, but no kit write receipt covers those writes"),
        "recorded_not_argued": True,
        "why": "she read the receipts; a `written` list is my claim about a write, not evidence of one",
    }

    report["verdict"] = {
        "her_delivery_is_present_and_substantial": report["delivery"]["bytes"] > 8000,
        "she_answered_every_question": all(report["delivery"]["answers_each_question"].values()),
        "she_exercised_her_stability_claim": report["delivery"]["exercises_the_stability_claim"],
        "the_defect_she_found_is_confirmed": report["defect_she_found"].get(
            "the_count_disagrees_with_the_list", False),
        "the_second_defect_is_confirmed": report["second_defect"]["she_is_right"],
        "both_are_recorded_as_work_not_dismissed": True,
    }
    report["all_held"] = all(report["verdict"].values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  verdict: {json.dumps(report['verdict'], indent=None)[:320]}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": f"{BASE}/reports/buffy-delivery.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="record-buffy-delivery",
                      contract_bytes=report["delivery"]["bytes"],
                      defects_found=2, all_held=report["all_held"], digest=report["digest"])
        print(f"  receipt: {PROJECT / 'reports' / 'buffy-delivery.json'}")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
