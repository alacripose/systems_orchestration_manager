"""Print every finding on the siphon audit, with the line text, for the rewrite."""
from __future__ import annotations

import importlib.util
import pathlib

GATE = pathlib.Path("F:/Documents/prose-fundamentals/tools/family_prose_gate.py")
DOC = pathlib.Path("F:/Documents/deadlock-classic/docs/probes/2026-12-11-siphon-bullets-audit.md")
spec = importlib.util.spec_from_file_location("family_prose_gate", GATE)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
lines = DOC.read_text(encoding="utf-8").splitlines()
hits, seen = module.scan([DOC])
print("seen", seen, "hits", len(hits))
for hit in hits:
    number = hit["line"]
    raw = lines[number - 1] if 0 < number <= len(lines) else ""
    print(f'{number}\t{hit["rule"]}\t{hit["text"]}\t{raw[:180]}')
