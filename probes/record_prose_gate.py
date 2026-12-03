"""Record the prose gate, and prove it refuses before any probe is allowed to write prose.

The owner chose the sequence: **gate new prose first, rewrite after**. This is the gate half.

## What was built

`probes/prose_gate.py` exposes `gate(texts, label)` and `require(texts, label)`. Both run the **real** family
scanner at `F:\\Documents\\prose-fundamentals\\tools\\family_prose_gate.py`. The strings are planted in a
temporary `ui/landing.py` and handed to `family_prose_gate.scan`, exactly as the pinned kit does. No rule is
re-implemented, because a second sentence counter is a second source of truth.

Two refusals beyond the scanner's own, because a gate that cannot fail is not a gate:

  * `prose-checker-absent` when the scanner cannot be loaded;
  * `prose-checker-empty` when the scanner reads no string.

## What it works around, and what it refuses to hide

The pinned `devkit/prose.py` resolves its scanner one directory level short in this office, so it always
reports `prose-checker-absent`. That module is pinned, and `family-devkits-do-not-drift` applies, so it is not
patched. The gate resolves the scanner from the family shell and **prints both paths** in every verdict, so the
divergence is visible rather than silently corrected.

## The proof this probe must produce

A gate that reports clean on clean text proves nothing. The proof is that it:

  1. holds clean text;
  2. refuses a planted semicolon, by name;
  3. refuses a 32-word sentence, by name;
  4. refuses when the scanner is absent, rather than reporting clean;
  5. reports the same verdict as the raw scanner on the same input.

Point five is the one that matters most. Two checkers agreeing on a sample is evidence they are one checker.

    python probes/record_prose_gate.py --receipt
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))
sys.path.insert(0, str(OWN / "probes"))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402
import prose_gate  # noqa: E402

CLEAN = "The station plays through the family speaker. Every note holds for one tenth of a second."

SEMICOLON = ("This sentence has a semicolon; and it joins two claims, which the family forbids because a "
             "reader loses the thread when two ideas share one breath.")

LONG = ("The gate must refuse a sentence that runs past the agreed budget so that a reader can follow one "
        "idea at a time rather than arriving at the full stop with no memory of where the sentence began "
        "before the middle of it and no clear idea of how it intends to finish its thought about the prose.")

FILLER = "We should actually just really basically make sure this basically is genuinely removed now."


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
    report: dict = {
        "schema": "popit.record-prose-gate/1",
        "owner_sequence": "Gate new prose first, rewrite after",
        "the_gate": {"module": "probes/prose_gate.py",
                     "calls": ["gate(texts, label)", "require(texts, label)"],
                     "scanner": str(prose_gate.GATE_PATH),
                     "no_rule_is_reimplemented": True},
    }

    # --- 1. clean text holds -------------------------------------------------
    clean = prose_gate.gate([CLEAN], "clean")
    report["clean_holds"] = {"held": clean["held"], "strings_seen": clean.get("strings_seen")}
    print(f"  clean text: held={clean['held']} seen={clean.get('strings_seen')}")

    # --- 2 and 3. planted violations are refused BY NAME --------------------
    planted = {}
    for name, text in (("semicolon", SEMICOLON), ("long", LONG), ("filler", FILLER)):
        verdict = prose_gate.gate([text], name)
        planted[name] = {"held": verdict["held"], "refusal": verdict.get("refusal"),
                         "by_rule": verdict.get("by_rule")}
        print(f"  {name:10s} held={verdict['held']} refusal={verdict.get('refusal')}")
        for rule, count in (verdict.get("by_rule") or {}).items():
            print(f"    {rule}")
    report["planted"] = planted

    # --- 4. an absent scanner refuses rather than reporting clean -----------
    original = prose_gate.GATE_PATH
    prose_gate._CACHE.clear()
    prose_gate.GATE_PATH = pathlib.Path("F:/documents/does-not-exist/family_prose_gate.py")
    try:
        absent = prose_gate.gate([CLEAN], "absent-scanner")
    finally:
        prose_gate.GATE_PATH = original
        prose_gate._CACHE.clear()
    report["absent_scanner"] = {"held": absent["held"], "refusal": absent.get("refusal")}
    print(f"  absent scanner: held={absent['held']} refusal={absent.get('refusal')}")

    # --- 5. the gate agrees with the raw scanner on the same input ---------
    module = prose_gate._scanner()
    raw_hits: list = []
    if module is not None:
        import tempfile

        with tempfile.TemporaryDirectory() as folder:
            planted_path = pathlib.Path(folder) / "ui"
            planted_path.mkdir(exist_ok=True)
            target = planted_path / "landing.py"
            target.write_text(f"hint(layout, {SEMICOLON!r})\n", encoding="utf-8")
            raw_hits, raw_seen = module.scan([target])
    gate_rules = set((planted["semicolon"].get("by_rule") or {}).keys())
    raw_rules = {str(hit.get("rule")) for hit in raw_hits}
    report["gate_agrees_with_the_raw_scanner"] = {
        "gate_rules": sorted(gate_rules),
        "raw_rules": sorted(raw_rules),
        "identical": gate_rules == raw_rules,
    }
    print(f"  gate rules == raw scanner rules: {gate_rules == raw_rules}")

    # --- the documents still to be rewritten, measured ---------------------
    pending = []
    for relative in ("projects/cua_clientside_control/docs/FRAMEWORK-REGISTER.md",
                     "projects/cua_clientside_control/docs/SHOKADO.md",
                     "projects/cua_clientside_control/docs/FAMILY-STACK.md",
                     "projects/cua_clientside_control/docs/HALO-CURSOR.md"):
        path = OWN / relative
        if not path.is_file():
            pending.append({"path": relative, "refusal": "file-absent"})
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        body = [block for block in prose_gate.paragraphs(text)
                if not block.lstrip().startswith(("#", "|", "```", "-", ">"))]
        verdict = prose_gate.gate(body, relative) if body else {"held": True, "hits": 0}
        pending.append({"path": relative, "hits": verdict.get("hits"),
                        "by_rule": verdict.get("by_rule")})
        print(f"\n  {relative}: {verdict.get('hits')} hits")
        for rule, count in sorted((verdict.get("by_rule") or {}).items(), key=lambda p: -p[1])[:4]:
            print(f"    {rule:22s} {count}")
    report["pending_rewrite"] = pending
    report["pending_total"] = sum(row.get("hits") or 0 for row in pending)

    verdict = {
        "clean_text_holds": report["clean_holds"]["held"],
        "a_planted_semicolon_is_refused": not planted["semicolon"]["held"],
        "a_long_sentence_is_refused": not planted["long"]["held"],
        "filler_is_refused": not planted["filler"]["held"],
        "an_absent_scanner_refuses_rather_than_passing": not report["absent_scanner"]["held"],
        "the_gate_agrees_with_the_raw_scanner": report["gate_agrees_with_the_raw_scanner"]["identical"],
        "the_rewrite_backlog_is_measured": report["pending_total"] > 0,
        "a_clean_paragraph_is_not_refused_for_length": report["clean_holds"]["held"],
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  rewrite backlog: {report['pending_total']} hits")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": "projects/cua_clientside_control/reports/prose-gate.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="record-prose-gate",
                      pending=report["pending_total"],
                      all_held=report["all_held"], digest=report["digest"])
        print("  receipt: projects/cua_clientside_control/reports/prose-gate.json")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
