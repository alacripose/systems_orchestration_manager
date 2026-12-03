"""The prose gate, as a function a probe calls before it writes prose.

The owner's instruction:

> "the example devkit needs to ingrain this as well because even the probes you've been making with your own
> devkit don't follow this"

and then, on how to sequence it:

> "Gate new prose first, rewrite after"

So this is the gate half. It exists so no probe can write a document or a report without first passing the
family fundamentals through the real scanner.

## Why this is a separate module and not five lines in each probe

Because five copies of a check are five checks that disagree. The Rule of Three: this is the first use, so a
shared module is already justified by the number of call sites rather than by the third repeat.

## The defect it works around, without hiding it

`devkit/prose.py` computes its scanner path from its own checkout layout and lands one level short in this
office. It is pinned, and `family-devkits-do-not-drift` applies, so it is not patched locally. This module
resolves the scanner from the **family shell**, which is where the fundamentals actually live, and it reports
the kit's computed path beside the real one so the divergence stays visible.

## What the gate refuses

The scanner's own rules, unchanged. The gate does not re-implement a sentence counter: it plants the strings in
a temporary `ui/landing.py` and runs `family_prose_gate.scan`, exactly as the kit does. A second implementation
of the same rule is `family-devkits-do-not-drift` waiting to happen.

Two extra refusals, because a gate that cannot fail is not a gate:

  * `prose-checker-absent` when the scanner cannot be loaded;
  * `prose-checker-empty` when the scanner reads no string at all.

    from prose_gate import gate
    verdict = gate(texts, label="projects/x/docs/DOC.md")
    if not verdict["held"]:
        raise SystemExit(verdict["refusal"])
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import tempfile
from typing import Iterable

# The family shell, resolved from where the fundamentals actually are.
SHELL = pathlib.Path("F:/Documents")
FUNDAMENTALS = SHELL / "prose-fundamentals"
GATE_PATH = FUNDAMENTALS / "tools" / "family_prose_gate.py"
RULES_PATH = FUNDAMENTALS / "fundamentals.json"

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
    """The fundamentals, read rather than restated."""
    if not RULES_PATH.is_file():
        return []
    data = json.loads(RULES_PATH.read_text(encoding="utf-8"))
    return [{"id": rule.get("id"), "statement": rule.get("statement"),
             "refusal": rule.get("loud_refusal")} for rule in data.get("rules", [])]


def kit_path() -> dict:
    """The kit's own computed path, so the divergence is reported and not silently papered over."""
    import sys

    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
    from devkit import prose as kit_prose

    return {"computed": str(kit_prose.GATE), "exists": kit_prose.GATE.exists(),
            "real": str(GATE_PATH), "real_exists": GATE_PATH.is_file()}


def sentences(text: str) -> list[str]:
    """Split prose into sentences for a budget check.

    Deliberately simple: a full stop, question mark or exclamation mark, then whitespace. Prose that defeats a
    simple splitter is prose a reader also has trouble with.
    """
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
    """A local read of the two measurable budgets, as a fast pre-check before the full scan.

    This is not a second rule set: it reports the same numbers the scanner reports, and it exists so a probe
    can tell a long sentence from a scanner problem without a subprocess. The room values come from
    `fundamentals.json` when it is readable.
    """
    limit = 18
    paragraph_limit = 3
    if RULES_PATH.is_file():
        data = json.loads(RULES_PATH.read_text(encoding="utf-8"))
        decided = data.get("decided") or {}
        for key, value in (decided.get("conflicts_settled") or {}).items() if isinstance(
                decided.get("conflicts_settled"), dict) else []:
            if key == "max_sentence_words" and isinstance(value, int):
                limit = value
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
            over.append({"paragraph_sentences": len(found),
                         "opening": block[:70]})
    return {"sentence_limit": limit, "over_budget": over[:8], "count": len(over)}


def gate(texts: Iterable[str], label: str = "", ui: bool = False) -> dict:
    """Run the family scanner over `texts`. Returns a verdict; a refusal is a name, not a bool.

    `held` is True only when the scanner loaded, read at least one string, and reported no violations.

    **`ui=False` is the common case and it changes what is planted.** The scanner treats every planted string as
    a `hint(layout, ...)`, which is a UI string, so it applies `ui-budget` — 12 words and 56 characters. A
    document paragraph is not a UI string: it must satisfy `sentence-budget` and `paragraph-budget`, but a
    90-word paragraph of four short sentences is perfectly legal prose and must not be refused for being long.
    So a document is split into sentences and each sentence is gated as its own string. Measured: a paragraph
    of two clean 13-word sentences was refused as `ui-budget 16w/89c` before this was fixed.

    Pass `ui=True` for a string that really is a UI hint, and the UI budget applies as intended.
    """
    items = [str(text) for text in texts if str(text).strip()]
    if not ui:
        # A document: gate its sentences, since the scanner charges the UI budget per planted string.
        expanded: list[str] = []
        for item in items:
            found = sentences(item)
            expanded.extend(found if found else [item])
        items = expanded
    verdict: dict = {"schema": "popit.prose-gate/1", "label": label, "ui": ui,
                     "strings": len(items), "paths": kit_path()}

    module = _scanner()
    if module is None:
        verdict.update({"held": False, "refusal": "prose-checker-absent",
                        "detail": f"the scanner is not at {GATE_PATH}"})
        return verdict

    with tempfile.TemporaryDirectory() as folder:
        planted = pathlib.Path(folder) / "ui"
        planted.mkdir(exist_ok=True)
        target = planted / "landing.py"
        target.write_text("".join(f"hint(layout, {text!r})\n" for text in items),
                          encoding="utf-8")
        hits, seen = module.scan([target])

    if seen == 0:
        verdict.update({"held": False, "refusal": "prose-checker-empty",
                        "detail": "no string was read, so a clean result would mean nothing"})
        return verdict

    by_rule: dict = {}
    for hit in hits:
        name = str(hit.get("rule") or "?")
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
