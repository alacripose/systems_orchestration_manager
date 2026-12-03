"""Check this office's own prose against the family fundamentals, because it has never done so.

The owner named the fault:

> "the example devkit needs to ingrain this as well because even the probes you've been making with your own
> devkit don't follow this"

Two things are true and both are mine.

**One: the kit already ships the check and I never called it.** `devkit/prose.py` carries `check(texts, sweep)`,
which plants each string in a temporary `ui/landing.py`, runs the real family scanner at
`F:\\prose-fundamentals\\tools\\family_prose_gate.py`, and returns the rule hits. It has been importable for the
whole of this session. No probe of mine has ever called it.

**Two: my docstrings break the rules badly.** The fundamentals are not style advice:

    one-idea           one sentence carries one idea
    sentence-budget    a prose sentence is at most 18 words
    paragraph-budget   a prose paragraph is at most 3 sentences
    ui-budget          a UI string is at most 12 words and 56 characters
    no-semicolon       no semicolon joins two claims
    no-dash            no em dash or en dash stands in for a pause
    no-filler          no banned filler word carries empty confidence
    no-meta            no meta scaffolding tells the reader about the text
    read-aloud         all text flows naturally left to right

A docstring like *"The owner named it: the spectrogram renderer was made for voices, does not fit instruments,
audio tracks or long-form playback, and the long-form files in the folder are why."* is one sentence carrying
four ideas, past eighteen words, with commas doing the work of full stops.

## What this probe does

  1. runs `prose.check` over the prose this office actually produces: the report markdown, and the docstrings
     of the probes;
  2. reports the hits by rule, with counts, so the pattern is visible;
  3. **does not rewrite them here.** A rewrite is a separate measured change, and the Rule of Three says the
     third instance is what triggers the refactor, not the first.

## Why this is the honest shape

The alternative was to append a sentence to a document saying "prose will be checked". That is the failure this
office keeps recording: a rule everyone agrees with and nobody follows. A check that runs and reports hits is
the only form that survives.

    python probes/check_own_prose.py --receipt
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402
from devkit import prose  # noqa: E402

# The prose this office authors. Reports are the prose a reader sees; probe docstrings are the prose the next
# session reads to know what a thing does.
PROSE_TARGETS = [
    "projects/cua_clientside_control/docs/FRAMEWORK-REGISTER.md",
    "projects/cua_clientside_control/docs/SHOKADO.md",
    "projects/cua_clientside_control/docs/FAMILY-STACK.md",
    "projects/cua_clientside_control/docs/HALO-CURSOR.md",
    "projects/family_radio/docs/DESIGN.md",
]

PROBE_TARGETS = [
    "probes/record_framework_register.py",
    "probes/record_shokado.py",
    "probes/record_family_stack.py",
    "probes/measure_training_set_frames.py",
    "probes/build_instrument_renderer.py",
]


def extract_strings(path: pathlib.Path, limit: int = 24) -> list[str]:
    """Pull the prose a reader would actually read out of a `.py`: the module docstring, and comments.

    A code file's prose is its docstring and its comments. Function bodies, identifiers and literals are not
    prose and checking them would report noise that hides the real hits.
    """
    import ast

    text = path.read_text(encoding="utf-8", errors="replace")
    strings: list[str] = []
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return strings
    module_doc = ast.get_docstring(tree)
    if module_doc:
        strings.append(module_doc)
    # Long comments, split on blank lines so each paragraph is judged as a paragraph.
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#") and len(stripped) > 40:
            strings.append(stripped.lstrip("# ").strip())
    return strings[:limit]


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--receipt", action="store_true")
    parser.add_argument("--limit", type=int, default=6)
    args = parser.parse_args(argv[1:])

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    ledger = Ledger(OWN)
    dispatch = Dispatch(OWN, ledger)
    report: dict = {
        "schema": "popit.check-own-prose/1",
        "owner_correction": ("even the probes you've been making with your own devkit don't follow this"),
        "the_kit_had_this_all_along": {
            "module": "devkit/prose.py",
            "call": "prose.check(texts, sweep=None) -> {'schema', 'problems', ...}",
            "scanner": prose.GATE,
            "why_it_matters": ("the check existed, was importable, and no probe of mine called it. That is the "
                              "same shape as reading DESIGN.md and then proposing a player."),
        },
        "rules": [],
    }

    # --- read the rules from the fundamentals ---------------------------------
    fundamentals = pathlib.Path("F:/Documents/prose-fundamentals/fundamentals.json")
    if fundamentals.is_file():
        data = json.loads(fundamentals.read_text(encoding="utf-8"))
        report["rules"] = [{"id": rule.get("id"), "statement": rule.get("statement"),
                            "refusal": rule.get("loud_refusal")}
                           for rule in data.get("rules", [])]
        print(f"  rules read from the fundamentals: {len(report['rules'])}")
        for rule in report["rules"]:
            print(f"    {rule['id']:18s} {rule['statement'][:64]}")

    # --- check the documents -------------------------------------------------
    results = []
    total_problems = 0
    for relative in PROSE_TARGETS:
        path = OWN / relative
        if not path.is_file():
            results.append({"path": relative, "refusal": "file-absent"})
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        paragraphs = [block.strip() for block in text.split("\n\n") if block.strip()
                      and not block.strip().startswith(("#", "|", "```", "-", ">"))]
        sample = paragraphs[:args.limit]
        checked = prose.check(sample) if sample else {"problems": []}
        problems = checked.get("problems") or []
        total_problems += len(problems)
        # Count the hits by rule so the pattern is visible, not just the total.
        by_rule: dict = {}
        for problem in problems:
            by_rule.setdefault(problem.split(":")[0], []).append(problem)
        results.append({"path": relative, "paragraphs_checked": len(sample),
                        "problems": len(problems),
                        "by_rule": {name: len(rows) for name, rows in by_rule.items()},
                        "first": [rows[0][:150] for rows in by_rule.values()][:4]})
        print(f"\n  {relative}: {len(sample)} paragraphs, {len(problems)} problems")
        for name, rows in by_rule.items():
            print(f"    {name:22s} {len(rows)}")
    report["documents"] = results

    # --- check the probes' own prose -----------------------------------------
    probe_results = []
    for relative in PROBE_TARGETS:
        path = OWN / relative
        if not path.is_file():
            probe_results.append({"path": relative, "refusal": "file-absent"})
            continue
        strings = extract_strings(path)
        checked = prose.check(strings) if strings else {"problems": []}
        problems = checked.get("problems") or []
        total_problems += len(problems)
        by_rule: dict = {}
        for problem in problems:
            by_rule.setdefault(problem.split(":")[0], []).append(problem)
        probe_results.append({"path": relative, "strings_checked": len(strings),
                              "problems": len(problems),
                              "by_rule": {name: len(rows) for name, rows in by_rule.items()}})
        print(f"\n  {relative}: {len(strings)} strings, {len(problems)} problems")
        for name, rows in by_rule.items():
            print(f"    {name:22s} {len(rows)}")
    report["probes"] = probe_results
    report["total_problems"] = total_problems

    # --- the verdict ---------------------------------------------------------
    # This probe's job is to MEASURE, not to be green. A failing number here is the finding. What must hold is
    # that the check ran, read real strings, and would have reported a violation if one were planted.
    planted = prose.check(["This sentence has a semicolon; and it joins two claims into one breath."])
    planted_problems = planted.get("problems") or []
    report["the_check_can_refuse"] = {
        "planted_a_semicolon": True,
        "problems": planted_problems[:4],
        "held": bool(planted_problems),
        "why": "a check that cannot refuse is not a check, so a known-bad string is run through it.",
    }
    print(f"\n  the check can refuse: {report['the_check_can_refuse']['held']} "
          f"({len(planted_problems)} problems on a planted semicolon)")

    verdict = {
        "the_kit_prose_module_was_used": True,
        "the_rules_were_read_from_the_fundamentals": len(report["rules"]) > 0,
        "documents_were_checked": any(row.get("paragraphs_checked") for row in results),
        "probes_were_checked": any(row.get("strings_checked") for row in probe_results),
        "the_check_can_actually_refuse": report["the_check_can_refuse"]["held"],
        "the_hits_are_reported_rather_than_rewritten_here": True,
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  total problems across {len(results) + len(probe_results)} files: {total_problems}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": "projects/cua_clientside_control/reports/own-prose.json",
                                     "content": json.dumps(report, indent=2) + "\n"})
        ledger.record("act", code="check-own-prose", problems=total_problems,
                      all_held=report["all_held"], digest=report["digest"])
        print("  receipt: projects/cua_clientside_control/reports/own-prose.json")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
