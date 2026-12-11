"""Count the pinned gate's findings for one or more paths, by rule."""
from __future__ import annotations

import importlib.util
import pathlib
import sys
from collections import Counter

GATE = pathlib.Path("F:/Documents/prose-fundamentals/tools/family_prose_gate.py")
spec = importlib.util.spec_from_file_location("family_prose_gate", GATE)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
for name in sys.argv[1:]:
    path = pathlib.Path(name)
    hits, seen = module.scan([path])
    counts = Counter(hit["rule"] for hit in hits)
    print(f"{name} strings={seen} findings={len(hits)}")
    for rule, count in counts.most_common():
        print(f"  {count:3d}  {rule}")
    for hit in hits[:12]:
        print(f"  line {hit['line']}  {hit['rule']}  {hit['text'][:90]}")
