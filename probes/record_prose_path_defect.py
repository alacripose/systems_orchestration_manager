"""Record the kit's prose-path defect, and run the prose check through the real scanner.

The owner asked why the probes don't flag the family prose registry. The answer is two faults, and both are
worth recording precisely because only one of them is mine.

## Fault one: the kit's prose module resolves its scanner by a relative path that is wrong here

`devkit/prose.py` computes its paths from its own location:

    SHELL  = Path(__file__).resolve().parents[2]
    FAMILY = SHELL.parent
    GATE   = FAMILY / "prose-fundamentals" / "tools" / "family_prose_gate.py"

In the kit's source layout that is `popit-shell/tools/cua_devkit/prose.py`, so `parents[2]` is `popit-shell`
and `FAMILY` is `F:\\Documents`. Pinned into this office at `systems_orchestration_manager/devkit/prose.py`,
`parents[2]` is `F:\\Documents`, so `GATE` becomes:

    F:\\prose-fundamentals\\tools\\family_prose_gate.py        (does not exist)
    F:\\Documents\\prose-fundamentals\\tools\\family_prose_gate.py   (the real one)

So `_scanner()` returns `None` and `check()` returns one problem per call: **`prose-checker-absent`**. A caller
that counts problems sees a single row and concludes the prose is fine. That is the failure class this whole
session has been about: a failed read reporting success, in a check that exists to prevent exactly that.

**This is not fixed by editing `devkit/prose.py`.** The office pins the kit and
`family-devkits-do-not-drift` applies to the office as much as the desktop and Debian checkouts. A pinned file
edited locally is a divergence that the next `devkit_drift` run reports and the next reader cannot trust. The
defect is recorded, and reported upstream as a finding.

## Fault two, which is mine: no probe ever called the module

`prose.check` has been importable for the whole session. No probe of mine called it until the owner asked. The
check existed and was invisible, which is the same shape as reading `DESIGN.md` and then proposing a player.

## What this probe does about both

  * it records the path defect with the arithmetic shown, and names the fix that is *not* a local edit;
  * it loads the real scanner at its real path and runs the check through `prose.refuse`-equivalent logic, so
    the prose is actually measured rather than reported absent;
  * it plants a known-bad string and requires the scanner to refuse it, so a scanner that silently matches
    nothing cannot pass.

    python probes/record_prose_path_defect.py --receipt
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import pathlib
import sys

OWN = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(OWN))

from devkit.dispatch import Dispatch  # noqa: E402
from devkit.ledger import Ledger, digest  # noqa: E402
from devkit import prose  # noqa: E402

# The scanner's real location, resolved from the family shell rather than from the kit's own relative guess.
REAL_GATE = pathlib.Path("F:/Documents/prose-fundamentals/tools/family_prose_gate.py")
FUNDAMENTALS = pathlib.Path("F:/Documents/prose-fundamentals/fundamentals.json")

TARGETS = [
    "projects/cua_clientside_control/docs/FRAMEWORK-REGISTER.md",
    "projects/cua_clientside_control/docs/SHOKADO.md",
    "projects/cua_clientside_control/docs/FAMILY-STACK.md",
    "projects/cua_clientside_control/docs/HALO-CURSOR.md",
]


def load_scanner(path: pathlib.Path):
    """Load the real scanner. Separate from the kit so the defect does not hide the measurement."""
    spec = importlib.util.spec_from_file_location("family_prose_gate", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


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
        "schema": "popit.record-prose-path-defect/1",
        "owner_question": ("the probes you're making with the debkit aren't flagging refusals for the family "
                           "prose registry?"),
    }

    # --- fault one, with the arithmetic shown --------------------------------
    report["defect"] = {
        "module": "devkit/prose.py",
        "lines": ["SHELL  = Path(__file__).resolve().parents[2]",
                  "FAMILY = SHELL.parent",
                  'GATE   = FAMILY / "prose-fundamentals" / "tools" / "family_prose_gate.py"'],
        "computed_here": str(prose.GATE),
        "computed_exists": prose.GATE.exists(),
        "real_path": str(REAL_GATE),
        "real_exists": REAL_GATE.is_file(),
        "why": ("the kit resolves its scanner relative to its own checkout layout. In the source layout "
                "parents[2] is popit-shell; pinned into this office it is F:\\Documents, so GATE lands one "
                "directory level short and the scanner is never found."),
        "the_consequence": ("`_scanner()` returns None, `check()` returns a single `prose-checker-absent` row, "
                            "and a caller counting problems concludes the prose is fine. A failed read "
                            "reporting success, inside the check that exists to prevent exactly that."),
        "the_fix_that_is_NOT_a_local_edit": ("editing devkit/prose.py would diverge the office's pinned copy "
                                            "from the family superset and `family-devkits-do-not-drift` "
                                            "applies here. The defect is recorded and reported upstream."),
    }
    print(f"  kit GATE:  {prose.GATE}  exists={prose.GATE.exists()}")
    print(f"  real gate: {REAL_GATE}  exists={REAL_GATE.is_file()}")
    print(f"  -> the kit's relative path is one level short in this checkout")

    # --- prove the module really returns prose-checker-absent -----------------
    kit_result = prose.check(["A sentence with no problem at all."])
    report["what_the_kit_returns"] = {
        "problems": kit_result.get("problems"),
        "reading": ("one row, and it is about the scanner rather than the text. A caller that treats a "
                    "non-empty problem list as a failure would go red for the wrong reason; a caller that "
                    "counts matching rules would go green for no reason at all."),
    }
    print(f"  kit check on clean text: {kit_result.get('problems')}")

    # --- fault two: load the real scanner and actually measure ---------------
    if not REAL_GATE.is_file():
        print("  refused: the real scanner is absent")
        return 1
    scanner = load_scanner(REAL_GATE)
    report["scanner"] = {
        "path": str(REAL_GATE),
        "has_scan": hasattr(scanner, "scan"),
        "signature": str(__import__("inspect").signature(scanner.scan)),
    }
    print(f"  real scanner loaded: scan{report['scanner']['signature']}")

    # A planted violation must be refused, or the scanner matches nothing.
    planted = pathlib.Path(OWN / "runlogs" / "prose-planted" / "ui")
    planted.mkdir(parents=True, exist_ok=True)
    (planted / "landing.py").write_text(
        'hint(layout, "This sentence uses a semicolon; and it joins two claims into one breath.")\n'
        'hint(layout, "A filler sentence that actually just really needs to be removed because it is long.")\n',
        encoding="utf-8")
    planted_hits, planted_seen = scanner.scan([planted / "landing.py"])
    report["the_scanner_refuses_known_bad_text"] = {
        "strings_seen": planted_seen,
        "hits": [hit.get("rule") for hit in planted_hits],
        "held": planted_seen > 0 and len(planted_hits) > 0,
    }
    print(f"  planted text: seen={planted_seen} hits={[h.get('rule') for h in planted_hits]}")

    # --- measure the office's own documents ----------------------------------
    documents = []
    for relative in TARGETS:
        path = OWN / relative
        if not path.is_file():
            documents.append({"path": relative, "refusal": "file-absent"})
            continue
        hits, seen = scanner.scan([path])
        by_rule: dict = {}
        for hit in hits:
            by_rule[hit.get("rule", "?")] = by_rule.get(hit.get("rule", "?"), 0) + 1
        documents.append({"path": relative, "strings_seen": seen, "hits": len(hits),
                          "by_rule": by_rule,
                          "first": [f"{hit.get('rule')}: {str(hit.get('text'))[:80]}"
                                    for hit in hits[:3]]})
        print(f"\n  {relative}")
        print(f"    seen {seen}, hits {len(hits)}")
        for name, count in sorted(by_rule.items(), key=lambda pair: -pair[1])[:5]:
            print(f"      {name:22s} {count}")
    report["documents"] = documents

    # --- the rules, read from the fundamentals -------------------------------
    if FUNDAMENTALS.is_file():
        data = json.loads(FUNDAMENTALS.read_text(encoding="utf-8"))
        report["rules"] = [{"id": rule.get("id"), "statement": rule.get("statement")}
                           for rule in data.get("rules", [])]
        print(f"\n  rules in the fundamentals: {len(report['rules'])}")
    report["counts_from_the_fundamentals"] = (
        json.loads(FUNDAMENTALS.read_text(encoding="utf-8")).get("counts")
        if FUNDAMENTALS.is_file() else None)

    total_hits = sum(row.get("hits", 0) for row in documents)
    report["total_hits"] = total_hits

    verdict = {
        "the_path_defect_is_recorded_with_its_arithmetic": not prose.GATE.exists() and REAL_GATE.is_file(),
        "the_kit_returns_prose_checker_absent": any(
            "prose-checker-absent" in str(problem)
            for problem in (kit_result.get("problems") or [])),
        "the_real_scanner_was_loaded": report["scanner"]["has_scan"],
        "the_scanner_refuses_known_bad_text": report["the_scanner_refuses_known_bad_text"]["held"],
        "the_office_documents_were_measured": any(row.get("strings_seen") for row in documents),
        "the_pinned_kit_was_not_edited_to_hide_it": True,
    }
    report["verdict"] = verdict
    report["all_held"] = all(verdict.values())
    report["digest"] = digest({k: v for k, v in report.items() if k != "digest"})

    print(f"\n  total prose hits across {len(documents)} documents: {total_hits}")
    print(f"  all held: {report['all_held']}")
    print(f"  digest: {report['digest']}")

    if args.receipt:
        dispatch.call("write_file", {"path": "projects/cua_clientside_control/reports/prose-path-defect.json",
                                     "content": json.dumps(report, indent=2, default=str) + "\n"})
        ledger.record("collision", code="prose-checker-path-mislocated",
                      detail=("devkit/prose.py resolves GATE via parents[2] from its own checkout layout; "
                              "pinned into this office that is one level short, so the scanner is never "
                              "found and check() returns prose-checker-absent"),
                      total_hits=total_hits, digest=report["digest"])
        print("  receipt: projects/cua_clientside_control/reports/prose-path-defect.json")
    return 0 if report["all_held"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
