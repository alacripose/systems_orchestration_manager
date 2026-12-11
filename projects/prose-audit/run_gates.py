"""Audit harness: run every family prose gate against the siphon audit and planted bad prose.

This is not a family probe and it adds no rule. It imports each gate that already exists and
prints what that gate says, so a pass or a refusal is the gate's own answer, not a summary.

    python projects/prose-audit/run_gates.py
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve()
OFFICE = HERE.parents[2]
WORK = HERE.parent / "work"
WORK.mkdir(parents=True, exist_ok=True)

FUNDAMENTALS = pathlib.Path("F:/Documents/prose-fundamentals/tools/family_prose_gate.py")
VENDORED = pathlib.Path("F:/Documents/deadlock-classic/tools/cua_devkit/family_prose_gate.py")
SIPHON = pathlib.Path("F:/Documents/deadlock-classic/docs/probes/2026-12-11-siphon-bullets-audit.md")
CLASSIC = pathlib.Path("F:/Documents/deadlock-classic")


def load(path: pathlib.Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def plant(name: str, text: str, suffix: str = ".md") -> pathlib.Path:
    path = WORK / f"{name}{suffix}"
    path.write_text(text + "\n", encoding="utf-8")
    return path


def scan_file(module, path: pathlib.Path) -> tuple[list[dict], int]:
    found, _, read = module.scan_file(path)
    return [{"line": number, "rule": code, "detail": detail} for number, code, detail in found], read


def rule_names(found: list[dict]) -> list[str]:
    return [hit["rule"] for hit in found]


def longest_sentences(text: str, limit: int = 8) -> list[dict]:
    """The 18-word budget measured on the whole document, not on its hard-wrapped lines."""
    body = re.sub(r"(?s)```.*?```", " ", text)
    body = re.sub(r"`[^`]*`", "code", body)
    body = re.sub(r"(?m)^\s*\|.*$", " ", body)
    body = re.sub(r"(?m)^#{1,6}\s*", "", body)
    body = body.replace("**", "").replace("__", "")
    rows = []
    for sentence in re.split(r"(?<=[.!?])\s+", body):
        clean = " ".join(sentence.split())
        if len(clean) < 2:
            continue
        rows.append({"words": len(clean.split()), "sentence": clean[:120]})
    rows.sort(key=lambda row: -row["words"])
    return rows[:limit]


def main() -> int:
    gate = load(FUNDAMENTALS, "family_prose_gate")
    vendor = load(VENDORED, "vendored_family_prose_gate")
    classic_gate = load(CLASSIC / "tools" / "prose_gate.py", "classic_prose_gate")
    classic_check = load(CLASSIC / "tools" / "prose_check.py", "classic_prose_check")

    report: dict = {
        "schema": "prose-audit/1",
        "files": {
            "fundamentals_gate": str(FUNDAMENTALS),
            "vendored_gate": str(VENDORED),
            "siphon_audit": str(SIPHON),
        },
        "gate_identity": {
            "fundamentals_sentence_limit": gate.MAX_SENTENCE_WORDS,
            "fundamentals_paragraph_limit": gate.MAX_PARAGRAPH_SENTENCES,
            "fundamentals_ui_words": gate.MAX_UI_WORDS,
            "fundamentals_ui_chars": gate.MAX_UI_CHARS,
            "classic_gate_has_paragraph_limit": hasattr(classic_gate, "MAX_PARAGRAPH_SENTENCES"),
            "classic_gate_has_ui_budget": "ui-budget" in (CLASSIC / "tools" / "prose_gate.py").read_text(encoding="utf-8"),
            "classic_check_has_ui_budget": "ui-budget" in (CLASSIC / "tools" / "prose_check.py").read_text(encoding="utf-8"),
            "fundamentals_banned_count": len(gate.BANNED_WORDS),
            "classic_gate_banned_count": len(classic_gate.BANNED),
            "classic_check_banned_count": len(classic_check.BANNED_WORDS),
            "harness_banned_in_fundamentals": "harness" in gate.BANNED_WORDS,
            "harness_banned_in_classic_gate": "harness" in classic_gate.BANNED,
            "harness_banned_in_classic_check": "harness" in classic_check.BANNED_WORDS,
            "no_meta_rule_in_code": "no-meta" in (FUNDAMENTALS).read_text(encoding="utf-8"),
            "passive_rule_in_code": bool(re.search(r"passive", (FUNDAMENTALS).read_text(encoding="utf-8"), re.I)),
            "evidence_rule_in_code": bool(re.search(r"evidence|cite|citation", (FUNDAMENTALS).read_text(encoding="utf-8"), re.I)),
            "term_rule_in_code": bool(re.search(r"term-defin|defined term|definition", (FUNDAMENTALS).read_text(encoding="utf-8"), re.I)),
        },
    }

    # 1. The real gate on the real document.
    siphon_hits, siphon_read = scan_file(gate, SIPHON)
    by_rule: dict = {}
    for hit in siphon_hits:
        name = hit["rule"].split(" ")[0]
        by_rule[name] = by_rule.get(name, 0) + 1
    report["siphon_under_fundamentals_gate"] = {
        "strings_read": siphon_read,
        "findings": len(siphon_hits),
        "by_rule": by_rule,
        "sample": siphon_hits[:40],
    }
    report["siphon_naive_longest_sentences"] = longest_sentences(SIPHON.read_text(encoding="utf-8"))

    # 2. Each per-project gate asked directly about the same file.
    classic_gate_hits = classic_gate.findings(SIPHON)
    classic_check_hits = classic_check.findings(SIPHON)
    report["siphon_under_project_gates"] = {
        "classic_tools_prose_gate": {
            "findings": len(classic_gate_hits),
            "sample": [{"line": line, "rule": rule, "text": text}
                       for line, rule, text in classic_gate_hits[:40]],
        },
        "classic_tools_prose_check": {
            "findings": len(classic_check_hits),
            "sample": [{"line": line, "rule": rule, "text": text}
                       for line, rule, text in classic_check_hits[:40]],
        },
        "classic_tools_prose_check_declared_targets": [
            str(path.relative_to(CLASSIC)).replace("\\", "/") for path in classic_check.targets()],
        "classic_tools_prose_gate_declared_targets": [
            str(path.relative_to(CLASSIC)).replace("\\", "/") for path in classic_gate.targets()],
        "siphon_in_prose_check_targets": SIPHON.resolve() in [path.resolve() for path in classic_check.targets()],
        "siphon_in_prose_gate_targets": SIPHON.resolve() in [path.resolve() for path in classic_gate.targets()],
    }

    # 3. Planted bad documents. Each is one rule, so a clean pass names a dead rule.
    plants = {
        "long_sentence": ("The plugin moves a large amount of maximum health from the victim "
                          "to the attacker every time a bullet lands and it never reads the "
                          "damage amount at all.", ".md"),
        "passive_voice": ("The file was truncated by the paste. The health is moved by the "
                          "server. The stack is cleared by the timer.", ".md"),
        "unexplained_term": ("The frobnicator moves health. A zorbax holds the link.", ".md"),
        "claim_no_evidence": ("The plugin steals 40 health on every hit and the server owns it.", ".md"),
        "invented_number": ("It steals 4017 health and returns it after 93 seconds.", ".md"),
        "semicolon": ("The server owns the event; the client owns nothing.", ".md"),
        "em_dash": ("The server owns the event \u2014 the client owns nothing.", ".md"),
        "banned_word": ("This is a seamless and robust plugin.", ".md"),
        "four_sentence_paragraph": ("One. Two. Three. Four.", ".md"),
        "interpolation": ("The value ${health} is written to the schema.", ".md"),
        "term_definition_absent": ("Siphon means the transfer of maximum health.", ".md"),
        "meta_scaffolding": ("This document has three parts. This section explains how to read "
                             "it. Part B is the table of evidence rows.", ".md"),
        "ui_long_label": ("This label carries fourteen words which is over the twelve word "
                          "budget for a drawn surface", ".html"),
        "ui_token": ("CSDK13 opens the panel.", ".html"),
        "repeated_word": ("The the plugin moves health.", ".md"),
        "unbalanced_bracket": ("The plugin (moves health.", ".md"),
        "wrapped_long_sentence": ("- The plugin moves forty maximum health from the victim to "
                                  "the attacker on every bullet\n  and it never reads the damage "
                                  "amount at all, which is a long sentence.", ".md"),
        "bad_table_row": ("| E9 | observed evidence | The plugin moves forty maximum health from the "
                          "victim to the attacker on every bullet and it never reads the amount; "
                          "which is a long claim |", ".md"),
        "bad_blockquote": ("> This quoted line carries a semicolon; and it says the plugin is "
                           "seamless and robust.", ".md"),
        "bad_fixture_block": ("**family-permanent-fixture:begin**\n\nThis line carries a semicolon; "
                              "and it says the plugin is seamless and robust and very powerful.\n\n"
                              "**family-permanent-fixture:end**", ".md"),
    }
    report["planted"] = {}
    for name, (text, suffix) in plants.items():
        path = plant(name, text, suffix)
        found, read = scan_file(gate, path)
        ui = name.startswith("ui_")
        direct = gate.check_text(1, text, ui)
        report["planted"][name] = {
            "text": text,
            "strings_read": read,
            "fundamentals_scan_file": rule_names(found),
            "fundamentals_check_text": [rule for _, rule, _ in direct],
            "classic_prose_gate": [rule for _, rule, _ in classic_gate.findings(path)],
            "classic_prose_check": [rule for _, rule, _ in classic_check.findings(path)],
        }

    # 4. The devkit seam: does it read the string it plants?
    sys.path.insert(0, str(OFFICE))
    try:
        from devkit import prose as kit_prose
        report["devkit_seam"] = {
            "computed_gate": str(kit_prose.GATE),
            "computed_exists": kit_prose.GATE.exists(),
            "planted_suffix": ".py",
            "check_clean_sentence": kit_prose.check(["A clean sentence sits here."]),
            "check_planted_semicolon": kit_prose.check(
                ["The server owns the event; the client owns nothing."]),
        }
    except Exception as error:  # the seam itself is under test
        report["devkit_seam"] = {"error": f"{type(error).__name__}: {error}"}

    impl = load(OFFICE / "probes" / "prose_gate.py", "office_prose_gate")
    report["office_prose_gate_module"] = {
        "scanner": str(impl.GATE_PATH),
        "rules_file": str(impl.RULES_PATH),
        "rules_file_exists": impl.RULES_PATH.is_file(),
        "rules_read": len(impl.rules()),
        "gate_clean": impl.gate(["A clean sentence sits here."], "clean"),
        "gate_long": impl.gate([plants["long_sentence"][0]], "long"),
    }

    print(json.dumps(report, indent=2))
    (HERE.parent / "run-gates.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
