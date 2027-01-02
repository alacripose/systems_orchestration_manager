"""Run the family prose writer and gate over a short draft.

The writer and gate are the pinned file at
`prose-fundamentals/tools/family_prose_gate.py`. The writer is its `rewrite`
function. The gate is its `check_text` function. The pin and digest match
`tools/prose_check.py`, so a different gate is a refusal, not a pass.

Call it from the office root:

    python tools/prose_draft.py --draft "Short draft here."
    python tools/prose_draft.py --copy --draft "Short label here."
    python tools/prose_draft.py --draft-file draft.txt
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
GATE_CANDIDATES = (
    pathlib.Path(os.environ["PROSE_FUNDAMENTALS_GATE"]) if os.environ.get("PROSE_FUNDAMENTALS_GATE") else None,
    ROOT.parent / "prose-fundamentals" / "tools" / "family_prose_gate.py",
    pathlib.Path("F:/Documents/prose-fundamentals/tools/family_prose_gate.py"),
)
GATE = next((p for p in GATE_CANDIDATES if p is not None and p.is_file()), GATE_CANDIDATES[1])
PIN = "b500fa4982ed1d92ece0b5e2b4bb5f018a5e0e9f"
DIGEST = "ed97630df47a51e52771b6c79921e6e88e7f05675b940933769becb7fca3b81e"


def fail(refusal: str, detail: str, code: int = 2, extra=None) -> int:
    body = {"held": False, "state": "refused", "refusal": refusal, "detail": detail}
    if extra:
        body.update(extra)
    print(json.dumps(body, indent=2))
    return code


def split_paragraphs(text: str) -> list[str]:
    parts = [part.strip() for part in re.split(r"\n\s*\n", text.strip()) if part.strip()]
    return parts or [text]


def check_draft(module, words: str, is_copy: bool) -> list[dict]:
    findings = []
    for number, paragraph in enumerate(split_paragraphs(words), 1):
        raw = module.check_text(number, paragraph, is_copy)
        sentences = [part.strip() for part in module.SENTENCE_SPLIT.split(paragraph) if part.strip()]
        long_sentences = [part for part in sentences if len(part.split()) > module.MAX_SENTENCE_WORDS]
        long_index = 0
        for line, rule, detail in raw:
            if rule.startswith("sentence-budget"):
                if long_index < len(long_sentences):
                    detail = long_sentences[long_index]
                    long_index += 1
            elif rule.startswith("paragraph-budget"):
                detail = paragraph
            findings.append({"line": line, "rule": rule, "detail": detail})
    return findings


def shorten_sentence(module, sentence: str) -> list[str]:
    max_words = module.MAX_SENTENCE_WORDS
    if len(sentence.split()) <= max_words:
        return [sentence]
    chunks = [part.strip() for part in re.split(r",\s*", sentence) if part.strip()]
    clauses = []
    for chunk in chunks:
        clauses.extend(part.strip() for part in re.split(
            r"\s+(?=(?:and|but|so|because|until|when|while|which|who)\b)", chunk
        ) if part.strip())
    pieces = []
    for clause in clauses:
        words = clause.split()
        while len(words) > max_words:
            pieces.append(" ".join(words[:max_words]))
            words = words[max_words:]
        if words:
            pieces.append(" ".join(words))
    out = []
    for piece in pieces:
        piece = piece.strip().rstrip(",;:").strip()
        if not piece:
            continue
        piece = piece[0].upper() + piece[1:]
        if piece[-1] not in ".!?":
            piece += "."
        out.append(piece)
    return out or [sentence]


def shorten_copy(module, words: str) -> str:
    max_words = module.MAX_UI_WORDS
    max_chars = module.MAX_UI_CHARS
    candidate = " ".join(words.split()[:max_words]).strip().rstrip(",;:").strip()
    if len(candidate) > max_chars:
        cut = candidate[:max_chars]
        if " " in cut and len(candidate) > max_chars and candidate[max_chars:max_chars + 1] not in ("", " "):
            cut = cut.rsplit(" ", 1)[0]
        candidate = cut.rstrip(",;:. ").strip()
    if candidate and not candidate.endswith((".", "!", "?")) and len(candidate) + 1 <= max_chars:
        candidate += "."
    return candidate


def build_suggestion(module, words: str, findings: list[dict], is_copy: bool):
    rules = [finding["rule"] for finding in findings]
    has_paragraph_budget = any(rule.startswith("paragraph-budget") for rule in rules)
    has_sentence_budget = any(rule.startswith("sentence-budget") for rule in rules)
    has_copy_budget = any(rule.startswith("ui-budget") for rule in rules)
    if not has_paragraph_budget and not has_sentence_budget and not has_copy_budget:
        return None
    paragraphs = []
    for paragraph in split_paragraphs(words):
        sentences = [part.strip() for part in module.SENTENCE_SPLIT.split(paragraph) if part.strip()]
        if has_sentence_budget:
            expanded = []
            for sentence in sentences:
                expanded.extend(shorten_sentence(module, sentence))
            sentences = expanded
        groups = [
            " ".join(sentences[index:index + module.MAX_PARAGRAPH_SENTENCES])
            for index in range(0, len(sentences), module.MAX_PARAGRAPH_SENTENCES)
        ]
        paragraphs.extend(groups)
    candidate = module.rewrite("\n\n".join(paragraphs))["after"]
    if has_copy_budget:
        candidate = shorten_copy(module, candidate)
    candidate_findings = check_draft(module, candidate, is_copy)
    return {
        "words": candidate,
        "findings": candidate_findings,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="run the family prose writer and gate on a short draft")
    parser.add_argument("--draft", default=None)
    parser.add_argument("--draft-file", default=None)
    parser.add_argument("--copy", action="store_true", help="apply the stricter UI copy budget")
    args = parser.parse_args(argv)

    if args.draft_file:
        try:
            draft = pathlib.Path(args.draft_file).read_text(encoding="utf-8")
        except OSError as exc:
            return fail("draft-unreadable", str(exc))
    elif args.draft is not None:
        draft = args.draft
    elif not sys.stdin.isatty():
        draft = sys.stdin.read()
    else:
        return fail("draft-absent", "pass a short draft with --draft or --draft-file")

    if not draft.strip():
        return fail("draft-absent", "the draft has no words")

    if not GATE.is_file():
        return fail("prose-checker-absent", "the pinned gate is not on disk")
    digest = hashlib.sha256(GATE.read_bytes()).hexdigest()
    if digest != DIGEST:
        return fail("prose-pin-mismatch", f"wanted {DIGEST}, got {digest}")

    spec = importlib.util.spec_from_file_location("family_prose_gate", GATE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    writer = module.rewrite(draft)
    words = writer["after"]
    findings = check_draft(module, words, args.copy)
    gate = {
        "source": str(GATE),
        "pin": PIN,
        "sha256": digest,
        "state": "pass" if not findings else "refused",
        "findings": len(findings),
    }
    writer_result = {
        "source": str(GATE),
        "function": "rewrite",
        "pin": PIN,
        "sha256": digest,
        "changed": writer["changed"],
    }
    if not findings:
        print(json.dumps({
            "held": True,
            "state": "pass",
            "words": words,
            "writer": writer_result,
            "gate": gate,
        }, indent=2))
        return 0
    suggestion = build_suggestion(module, words, findings, args.copy)
    body = {
        "held": False,
        "state": "refused",
        "refusal": "prose-refused",
        "words": words,
        "words_state": "refused",
        "findings": findings,
        "writer": writer_result,
        "gate": gate,
    }
    if suggestion:
        body["suggested_rewrite"] = suggestion["words"]
        body["suggested_state"] = "pass" if not suggestion["findings"] else "refused"
        body["suggested_findings"] = suggestion["findings"]
    else:
        body["suggestion"] = "Shorten or rephrase the flagged text, then run again."
    print(json.dumps(body, indent=2))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
