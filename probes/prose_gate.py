"""The prose gate, as a function a probe calls before it writes prose.

The rule set is the gate of record at `F:/Documents/prose-fundamentals`. This module adds no
rule. It plants the text on the surface it is: a document is a `.md`, a UI label is a `.html`.
The old plant was a `.py`, and the gate does not read a `.py` as prose, so the check read 0
strings and refused every clean sentence with `prose-checker-empty`.

    from prose_gate import gate
    verdict = gate(texts, label="projects/x/docs/DOC.md")
    if not verdict["held"]:
        raise SystemExit(verdict["refusal"])
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import shutil
from typing import Iterable

HERE = pathlib.Path(__file__).resolve()
OFFICE = HERE.parents[1]
CANDIDATES = (
    pathlib.Path("F:/Documents/prose-fundamentals/tools/family_prose_gate.py"),
    OFFICE.parent / "prose-fundamentals" / "tools" / "family_prose_gate.py",
    pathlib.Path("F:/prose-fundamentals/tools/family_prose_gate.py"),
)
GATE_PATH = next((path for path in CANDIDATES if path.is_file()), CANDIDATES[0])
RULES_PATH = GATE_PATH.parents[1] / "fundamentals.json"
WORK = OFFICE / "probes" / ".prose-gate"

_CACHE: dict = {}


def _scanner():
    """Load the real family scanner once."""
    if "module" in _CACHE:
        return _CACHE["module"]
    if not GATE_PATH.is_file():
        _CACHE["module"] = None
        return None
    spec = importlib.util.spec_from_file_location("family_prose_gate", GATE_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    _CACHE["module"] = module
    return module


def rules() -> list[dict]:
    """The fundamentals, read rather than restated. An absent file is an empty list."""
    if not RULES_PATH.is_file():
        return []
    data = json.loads(RULES_PATH.read_text(encoding="utf-8"))
    return [{"id": rule.get("id"), "statement": rule.get("statement"),
             "refusal": rule.get("loud_refusal")} for rule in data.get("rules", [])]


def kit_path() -> dict:
    """The kit's own computed path, so the divergence is reported and not papered over."""
    return {"computed": str(CANDIDATES[2]), "exists": CANDIDATES[2].is_file(),
            "real": str(GATE_PATH), "real_exists": GATE_PATH.is_file(),
            "rules": str(RULES_PATH), "rules_exists": RULES_PATH.is_file()}


def sentences(text: str) -> list[str]:
    """Split prose into sentences for a budget check."""
    buffer, out = [], []
    for char in text:
        buffer.append(char)
        if char in ".!?":
            candidate = "".join(buffer).strip()
            if candidate:
                out.append(candidate)
            buffer = []
    tail = "".join(buffer).strip()
    if tail:
        out.append(tail)
    return out


def paragraphs(text: str) -> list[str]:
    return [block.strip() for block in text.split("\n\n") if block.strip()]


def budget(text: str) -> dict:
    """The two measurable budgets, read from the registry when it is there."""
    limit, paragraph_limit = 18, 3
    if RULES_PATH.is_file():
        data = json.loads(RULES_PATH.read_text(encoding="utf-8"))
        decided = data.get("decided") or {}
        if isinstance(decided.get("max_sentence_words"), int):
            limit = decided["max_sentence_words"]
        if isinstance(decided.get("max_paragraph_sentences"), int):
            paragraph_limit = decided["max_paragraph_sentences"]
    body = [block for block in paragraphs(text)
            if not block.lstrip().startswith(("#", "|", "```", "-", ">", "    "))]
    over = []
    for block in body:
        found = sentences(block)
        for sentence in found:
            count = len(sentence.split())
            if count > limit:
                over.append({"words": count, "sentence": sentence[:90]})
        if len(found) > paragraph_limit:
            over.append({"paragraph_sentences": len(found), "opening": block[:70]})
    return {"sentence_limit": limit, "over_budget": over[:8], "count": len(over)}


def gate(texts: Iterable[str], label: str = "", ui: bool = False) -> dict:
    """Run the family scanner over `texts`. `held` is true only on a clean, non-empty read."""
    if isinstance(texts, str):
        texts = [texts]
    items = [str(text) for text in texts if str(text).strip()]
    verdict: dict = {"schema": "popit.prose-gate/2", "label": label, "ui": ui,
                     "strings": len(items), "paths": kit_path()}
    module = _scanner()
    if module is None:
        verdict.update({"held": False, "refusal": "prose-checker-absent",
                        "detail": f"the scanner is not at {GATE_PATH}"})
        return verdict

    WORK.mkdir(parents=True, exist_ok=True)
    try:
        if ui:
            target = WORK / "landing.html"
            target.write_text("<!doctype html>\n"
                              + "".join(f"<p>{text}</p>\n" for text in items),
                              encoding="utf-8")
        else:
            target = WORK / "landing.md"
            target.write_text("\n\n".join(items) + "\n", encoding="utf-8")
        hits, seen = module.scan([target])
    finally:
        shutil.rmtree(WORK, ignore_errors=True)

    if seen == 0:
        verdict.update({"held": False, "refusal": "prose-checker-empty",
                        "detail": "no string was read, so a clean result would mean nothing"})
        return verdict

    by_rule: dict = {}
    for hit in hits:
        name = str(hit.get("rule") or "?").split(" ")[0]
        by_rule[name] = by_rule.get(name, 0) + 1
    verdict.update({"held": not hits, "strings_seen": seen, "hits": len(hits),
                    "by_rule": by_rule,
                    "first": [f"{hit.get('rule')}: {str(hit.get('text'))[:90]}" for hit in hits[:6]]})
    if hits:
        verdict["refusal"] = f"prose-refused: {len(hits)} hit(s), first rule {hits[0].get('rule')}"
    return verdict


def require(texts: Iterable[str], label: str = "") -> None:
    """Raise on a refusal, for a probe that must not write dirty prose."""
    verdict = gate(texts, label)
    if not verdict["held"]:
        raise SystemExit(json.dumps({"refusal": verdict.get("refusal"),
                                     "by_rule": verdict.get("by_rule"),
                                     "first": verdict.get("first")}, indent=2))


if __name__ == "__main__":
    import sys

    print(json.dumps(kit_path(), indent=2))
    print(f"rules: {len(rules())}")
    sample = " ".join(sys.argv[1:]) or "A clean sentence sits here."
    print(json.dumps(gate([sample], "argv"), indent=2))
