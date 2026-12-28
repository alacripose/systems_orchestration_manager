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
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
GATE_CANDIDATES = (
    pathlib.Path(os.environ["PROSE_FUNDAMENTALS_GATE"]) if os.environ.get("PROSE_FUNDAMENTALS_GATE") else None,
    ROOT.parent / "prose-fundamentals" / "tools" / "family_prose_gate.py",
    pathlib.Path("F:/Documents/prose-fundamentals/tools/family_prose_gate.py"),
)
GATE = next((p for p in GATE_CANDIDATES if p is not None and p.is_file()), GATE_CANDIDATES[1])
PIN = "3de8be73c521526792cc28bd4ebb726b8dbbe13e"
DIGEST = "9305cb71e64f326e9f2408c72051add028a699e8376060bdd98759ce85101921"


def fail(refusal: str, detail: str, code: int = 2, extra=None) -> int:
    body = {"held": False, "state": "refused", "refusal": refusal, "detail": detail}
    if extra:
        body.update(extra)
    print(json.dumps(body, indent=2))
    return code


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
    raw_findings = module.check_text(1, words, args.copy)
    findings = [{"line": line, "rule": rule, "detail": detail} for line, rule, detail in raw_findings]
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
    print(json.dumps({
        "held": False,
        "state": "refused",
        "refusal": "prose-refused",
        "words": words,
        "words_state": "refused",
        "findings": findings,
        "writer": writer_result,
        "gate": gate,
    }, indent=2))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
